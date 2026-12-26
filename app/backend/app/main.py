import os
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel
from prometheus_fastapi_instrumentator import Instrumentator

SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-only-change-in-prod")
ALGORITHM = "HS256"

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

app = FastAPI(title="NuTech Backend MVP", version="0.1.0")
Instrumentator().instrument(app).expose(app, endpoint="/metrics")

USERS_DB: dict[str, str] = {}
ITEMS_DB: dict[int, dict] = {}
NEXT_ID = 1


class AuthIn(BaseModel):
    username: str
    password: str


class ItemIn(BaseModel):
    name: str
    price: int


def get_current_user(token: str = Depends(oauth2_scheme)) -> str:
    try:
        sub = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM]).get("sub")
        if not sub:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
        return sub
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/auth/register", status_code=201)
def register(payload: AuthIn):
    if payload.username in USERS_DB:
        raise HTTPException(status_code=400, detail="User exists")
    USERS_DB[payload.username] = pwd_context.hash(payload.password)
    return {"username": payload.username}


@app.post("/api/auth/login")
def login(form: OAuth2PasswordRequestForm = Depends()):
    hashed = USERS_DB.get(form.username)
    if not hashed or not pwd_context.verify(form.password, hashed):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = jwt.encode({"sub": form.username}, SECRET_KEY, algorithm=ALGORITHM)
    return {"access_token": token, "token_type": "bearer"}


@app.get("/api/items")
def get_items(_: str = Depends(get_current_user)):
    return list(ITEMS_DB.values())


@app.post("/api/items", status_code=201)
def add_item(payload: ItemIn, _: str = Depends(get_current_user)):
    global NEXT_ID
    item = {"id": NEXT_ID, "name": payload.name, "price": payload.price}
    ITEMS_DB[NEXT_ID] = item
    NEXT_ID += 1
    return item
