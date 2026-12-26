# UAS_DevSecOps — NuTech Digital Platform

Repositori publik untuk proyek akhir mata kuliah **DevOpsSec** (**KBT1210102**).
Proyek ini mengimplementasikan pipeline **DevSecOps** secara terintegrasi dari pengelolaan kode sumber, CI/CD, keamanan kode, kontainerisasi, manajemen konfigurasi, monitoring infrastruktur, hingga manajemen log terpusat.

## Arsitektur Sistem

- **Frontend (`app/frontend`)**: React + Vite (disajikan melalui Nginx sebagai reverse proxy)
- **Backend (`app/backend`)**: FastAPI + JWT Auth + endpoint `/health` dan `/metrics`
- **Database**: PostgreSQL
- **Kontainerisasi & Orkestrasi**: Docker (multi-stage build) & Docker Compose
- **CI/CD & IaC**: Jenkins (`Jenkinsfile`), SonarQube Quality Gate, Ansible (`provision.yml`, `deploy.yml`, Ansible Vault)
- **Monitoring**: Prometheus, Alertmanager, Grafana (provisioning YAML)
- **Logging**: ELK Stack (Elasticsearch, Logstash, Kibana) & Filebeat

Dokumentasi teknis & diagram arsitektur lengkap tersedia di `docs/architecture.md` dan `docs/adr-001-tech-stack.md`.

## Struktur Folder

```text
UAS_DevSecOps/
├── .github/workflows/       # GitHub Actions CI skeleton
├── app/
│   ├── backend/             # Source code FastAPI + unit test (pytest)
│   └── frontend/            # Source code React + Vite
├── docs/                    # Dokumentasi teknis, ADR, dan diagram arsitektur
├── infra/
│   ├── ansible/             # Playbooks (provision.yml, deploy.yml) & Vault
│   ├── docker/              # Konfigurasi Nginx & Docker Compose
│   └── k8s/                 # Manifest Kubernetes (opsional/ekstensi)
├── .gitignore
├── .pre-commit-config.yaml
├── Jenkinsfile              # Pipeline CI/CD & Rollback (staging -> prod)
└── README.md
```

## Branching Strategy (GitFlow)

- `main` — Production-ready (dilindungi branch protection)
- `develop` — Integrasi pengembangan harian
- `feature/*` — Pengembangan fitur atau konfigurasi baru
- `hotfix/*` — Perbaikan darurat langsung untuk rilis

**Aturan kontribusi:**
- Dilarang melakukan *direct push* ke `main` dan `develop`.
- Semua perubahan wajib melalui **Pull Request** dengan CI hijau.

## Cara Menjalankan Proyek Lokal

### 1. Backend MVP (FastAPI)

```bash
cd app/backend
python -m venv .venv
source .venv/Scripts/activate   # Windows Git Bash
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Endpoint utama:
- Health check: `http://localhost:8000/health`
- Metrics (Prometheus): `http://localhost:8000/metrics`
- Dokumentasi API (Swagger): `http://localhost:8000/docs`

### 2. Menjalankan Unit Test & Coverage

```bash
cd app/backend
pytest --cov=app --cov-report=term-missing
```

*(Target code coverage: ≥ 70%)*

### 3. Menjalankan Full Stack dengan Docker Compose

*(Akan aktif setelah file `docker-compose.yml` selesai ditambahkan)*

```bash
docker compose up -d --build
docker compose ps
```

## Cara Men-trigger Pipeline CI/CD

- **GitHub Actions (CI Skeleton)**: Otomatis berjalan saat ada `push` atau `pull_request` ke branch `develop` maupun `main`.
- **Jenkins Pipeline**: Otomatis ter-trigger melalui GitHub webhook saat ada `push` ke `develop` atau Pull Request ke `main`, mencakup tahap Checkout, Build, Unit Test (coverage ≥ 70%), SAST SonarQube, Archive Artifact, Deploy Staging + Health Check, Manual Approval, Deploy Production, dan Rollback otomatis jika gagal.