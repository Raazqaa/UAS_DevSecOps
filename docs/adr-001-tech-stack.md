# ADR-001: Pemilihan Tech Stack (Opsi A)

## Status
Accepted

## Context
Proyek UAS DevSecOps membutuhkan aplikasi full-stack yang dapat dikontainerisasi, diotomasi melalui CI/CD, dan dipantau (metrics & logs).

## Decision
- **Backend**: FastAPI (Python 3.12) + PostgreSQL
- **Frontend**: React + Vite (served via Nginx)
- **Container & Orchestration**: Docker, Docker Compose, Kubernetes
- **CI/CD & IaC**: GitHub Actions (skeleton), Jenkins, Ansible, SonarQube
- **Observability**: Prometheus + Grafana + Alertmanager, ELK Stack + Filebeat
