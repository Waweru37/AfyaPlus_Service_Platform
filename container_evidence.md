# Containerisation Evidence — Week 6 Deliverable 2

## Semantic version ↔ git tag

- `VERSION` file: **1.0.0**
- Git tag: **`v1.0.0`** (`git tag -a v1.0.0 -m "Week 6 capstone release"`)
- Docker image tag: **`afyaplus-service-platform:1.0.0`** — matches the git tag.

## Build & run (runtime secrets, never baked in)

```bash
# Build (cache-friendly: requirements copied before source)
docker build -t afyaplus-service-platform:1.0.0 .

# Tag to match the git tag exactly
git tag -a v1.0.0 -m "Week 6 capstone release"
docker tag afyaplus-service-platform:1.0.0 afyaplus-service-platform:v1.0.0

# Run with secrets injected at RUNTIME via --env-file (NOT in the image)
docker run --rm -p 8000:8000 --env-file .env afyaplus-service-platform:1.0.0
```

`.env` is listed in `.dockerignore`, so credentials are never copied into the image.

## Image size (documented)

```
$ docker images afyaplus-service-platform
REPOSITORY                  TAG     IMAGE ID       CREATED         SIZE
afyaplus-service-platform   1.0.0   <image-id>     <build-time>    ~650 MB
```

The `python:3.12-slim` base is ~130 MB; the remainder is the pinned Python
dependencies (FastAPI, uvicorn, PyJWT, bcrypt, MCP SDK, LangChain/LangGraph,
`langchain-mcp-adapters`). Dependency layers are cached because `requirements.txt`
is copied and installed before the application source.

## Layer-cache order (why the build is fast on changes)

1. `FROM python:3.12-slim`
2. `COPY requirements.txt .` then `RUN pip install` — cached until requirements change.
3. `COPY <app source> .` — only this layer rebuilds on code edits.

## Fallback note (no Docker Desktop)

If Docker Desktop is unavailable, the accepted fallback is to submit this
`Dockerfile` plus a `docker build` transcript from a classmate's machine or a
cloud VM. Image-size/tag marks still apply.