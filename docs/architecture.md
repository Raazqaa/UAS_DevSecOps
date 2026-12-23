# Architecture Contract — UAS DevSecOps

## Services & Ports
- api (FastAPI): port 8000 | endpoints: /health, /metrics
- web (React + Nginx): port 80 / 8080 | proxy /api -> api:8000
- db (PostgreSQL): port 5432

## Core Variables
- app_port: 8000
- app_version: 0.1.0
- db_name: nutech_db
- deploy_env: dev | staging | prod
