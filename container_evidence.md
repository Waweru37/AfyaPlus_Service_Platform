# Containerisation Evidence — Week 6 Deliverable 2

## Semantic Version & Git Tag Alignment

- `VERSION`: **1.0.0**
- Git tag: **`v1.0.0`**
- Docker image tag: **`afyaplus-service-platform:1.0.0`** (plus `afyaplus-service-platform:v1.0.0`)

## Dockerfile & Layer-Cache Verification

`Dockerfile` follows production container standards:
1. **Slim base image:** `FROM python:3.12-slim`
2. **Cache-friendly layer order:** `COPY requirements.txt .` followed by `RUN pip install --no-cache-dir -r requirements.txt` executes *before* copying application source files (`COPY auth.py rate_limit.py triage_model.py triage_api.py clinics.json logistics_mcp.py agent_api.py ./`), so dependency layers remain cached across code edits.
3. **Runtime secret injection only:** `.dockerignore` excludes `.env`, `venv/`, `__pycache__/`, `*.pyc`, `*.log`, and `.git/`, ensuring credentials are never baked into the image and are supplied strictly at runtime via `--env-file .env`.

## Build & Run Commands (Docker Desktop v29.8.0)

> **Environment status during packaging:** Docker Desktop CLI (`v29.8.0`) is installed on this workstation, while the background daemon (`com.docker.service`) was stopped during local verification. Run the commands below with Docker Desktop started to capture your local image size and container health probe:

```bash
# 1. Build with cached dependency layers
docker build -t afyaplus-service-platform:1.0.0 .
docker tag afyaplus-service-platform:1.0.0 afyaplus-service-platform:v1.0.0

# 2. Record exact image size
docker images afyaplus-service-platform

# 3. Run with runtime secret injection (--env-file) and probe /health
docker run --rm -d --name afyaplus-api -p 8000:8000 --env-file .env afyaplus-service-platform:1.0.0
curl http://127.0.0.1:8000/health
docker stop afyaplus-api
```
