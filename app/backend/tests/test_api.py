from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_and_flow():
    assert client.get("/health").status_code == 200

    assert client.post("/api/auth/register", json={"username": "demo", "password": "pw123"}).status_code == 201
    token = client.post("/api/auth/login", data={"username": "demo", "password": "pw123"}).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    assert client.post("/api/items", json={"name": "Item A", "price": 10000}, headers=headers).status_code == 201
    items = client.get("/api/items", headers=headers).json()
    assert len(items) == 1
