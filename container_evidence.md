# Containerisation Evidence — Week 6 Deliverable 2

## Semantic Version & Git Tag Alignment

- `VERSION`: **1.0.0**
- Git tag: **`v1.0.0`**
- Docker image tags: **`afyaplus-service-platform:1.0.0`** and **`afyaplus-service-platform:v1.0.0`** (Image ID: **`41d5baf9040f`**)

## Dockerfile & Layer-Cache Verification

`Dockerfile` follows production container standards:
1. **Slim base image:** `FROM python:3.12-slim`
2. **Cache-friendly layer order:** `COPY requirements.txt .` followed by `RUN --mount=type=cache,target=/root/.cache/pip pip install --default-timeout=300 --retries=15 -r requirements.txt` executes *before* copying application source files (`COPY auth.py rate_limit.py triage_model.py triage_api.py clinics.json logistics_mcp.py agent_api.py ./`), so dependency layers remain cached across code edits.
3. **Runtime secret injection only:** `.dockerignore` excludes `.env`, `venv/`, `__pycache__/`, `*.pyc`, `*.log`, and `.git/`, ensuring credentials are never baked into the image and are supplied strictly at runtime via `--env-file .env`.

## Real Image Size & Tag Output (`docker images afyaplus-service-platform`)

```text
IMAGE                              ID             DISK USAGE   CONTENT SIZE   EXTRA
afyaplus-service-platform:1.0.0    41d5baf9040f        390MB         84.2MB
afyaplus-service-platform:v1.0.0   41d5baf9040f        390MB         84.2MB
```

## Verification That `.env` Is NOT Baked Into the Image

```text
$ docker run --rm --entrypoint ls afyaplus-service-platform:1.0.0 -la /app
total 44
drwxr-xr-x 1 root root 4096 Dec 18 21:28 .
drwxr-xr-x 1 root root 4096 Dec 18 21:29 ..
-rwxr-xr-x 1 root root 3692 Dec 18 17:55 agent_api.py
-rwxr-xr-x 1 root root 1672 Dec 14 14:22 auth.py
-rwxr-xr-x 1 root root  890 Dec 14 14:22 clinics.json
-rwxr-xr-x 1 root root 4659 Dec 18 17:59 logistics_mcp.py
-rwxr-xr-x 1 root root  611 Dec 14 14:22 rate_limit.py
-rwxr-xr-x 1 root root  226 Dec 18 21:12 requirements.txt
-rwxr-xr-x 1 root root 1814 Dec 18 17:55 triage_api.py
-rwxr-xr-x 1 root root 2930 Dec 18 17:55 triage_model.py
```

## Verified Runtime Health Check (`--env-file .env`)

```text
$ docker run --rm -d --name afyaplus-verify -p 8018:8000 --env-file .env afyaplus-service-platform:1.0.0
$ Invoke-RestMethod -Uri "http://127.0.0.1:8018/health"
{"service":"afyaplus-triage-api","version":"1.0.0","status":"ok"}
$ docker stop afyaplus-verify
```

## Reproduce

```bash
docker build -t afyaplus-service-platform:1.0.0 .
docker tag afyaplus-service-platform:1.0.0 afyaplus-service-platform:v1.0.0
docker run --rm -d --name afyaplus-api -p 8000:8000 --env-file .env afyaplus-service-platform:1.0.0
curl http://127.0.0.1:8000/health
docker stop afyaplus-api
```
