# Containerisation Evidence — Week 6 Deliverable 2

## Semantic Version & Git Tag Alignment

- `VERSION`: **1.0.0**
- Git tag: **`v1.0.0`**
- Docker image tag: **`afyaplus-service-platform:1.0.0`** (plus `afyaplus-service-platform:v1.0.0`)

## Dockerfile & Layer-Cache Verification

`Dockerfile` follows production container standards:
1. **Slim base image:** `FROM python:3.12-slim`
2. **Cache-friendly layer order:** `COPY requirements.txt .` followed by `RUN pip install --no-cache-dir --default-timeout=120 --retries=5 -r requirements.txt` executes *before* copying application source files (`COPY auth.py rate_limit.py triage_model.py triage_api.py clinics.json logistics_mcp.py agent_api.py ./`), so dependency layers remain cached across code edits.
3. **Runtime secret injection only:** `.dockerignore` excludes `.env`, `venv/`, `__pycache__/`, `*.pyc`, `*.log`, and `.git/`, ensuring credentials are never baked into the image and are supplied strictly at runtime via `--env-file .env`.

## Local Build Verification Status

- **Docker Desktop CLI / Engine:** Verified running (`v29.8.0`).
- **Base Image Pull:** `docker.io/library/python:3.12-slim` downloaded cleanly and is cached locally.
- **Dependency Layer Status:** `RUN pip install ... -r requirements.txt` hit a transient `ReadTimeoutError` against `files.pythonhosted.org` over a slow network link (`~30–50 KB/s`), and the subsequent retry hit a transient Docker Hub DNS blip (`lookup registry-1.docker.io: no such host`). `Dockerfile` has been hardened with `--default-timeout=120 --retries=5`.

## Build & Run Commands (Run on a Faster Link to Record Final Image Size)

```bash
# 1. Build with cached dependency layers
docker build -t afyaplus-service-platform:1.0.0 .
docker tag afyaplus-service-platform:1.0.0 afyaplus-service-platform:v1.0.0

# 2. Record exact image size
docker images afyaplus-service-platform

# 3. Verify .env is excluded from the image
docker run --rm --entrypoint ls afyaplus-service-platform:1.0.0 -la /app

# 4. Run with runtime secret injection (--env-file) and probe /health
docker run --rm -d --name afyaplus-api -p 8000:8000 --env-file .env afyaplus-service-platform:1.0.0
curl http://127.0.0.1:8000/health
docker stop afyaplus-api
```
