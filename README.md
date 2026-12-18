# The AfyaPlus Service Platform (API + Container + MCP Agent)

A production-structured AI service platform consolidating Week 6: a secured FastAPI triage service with JWT authentication, a Docker container recipe with Compose and a read-only Kubernetes manifest (`deployment.yaml`), a logistics MCP server (3 tools + 1 resource), and an authenticated LangChain ReAct agent consuming the MCP server — all linked by `trace_id` observability logs.

## Deliverables & Files

| Deliverable | Requirement | Files / Evidence |
|---|---|---|
| **1. Secure FastAPI Service (25 marks)** | Typed Pydantic models with field constraints, JWT `/token` login, protected `/triage` (`401`/`403`/`422`/`200`), unprotected `/health`, curl evidence | `triage_api.py`, `triage_model.py`, `auth.py`, `rate_limit.py`, `curl_evidence.md` |
| **2. Containerisation (15 marks)** | Slim base (`python:3.12-slim`), cached layer order, `.dockerignore`, runtime `--env-file` secrets, image tag matching git tag `v1.0.0` | `Dockerfile`, `.dockerignore`, `docker-compose.yml`, `deployment.yaml`, `container_evidence.md` |
| **3. MCP Server (25 marks)** | 3 tools (`check_stock`, `plan_delivery_route`, `get_delivery_eta`) + 1 resource (`clinics://list`) via Python MCP SDK, input validation, errors as data, one log line per call, tested invalid calls | `logistics_mcp.py`, `clinics.json`, `test_mcp_tools.py`, `mcp_test_evidence.txt` |
| **4. Agent Integration (20 marks)** | LangChain ReAct agent consuming MCP tools behind JWT auth (`/ask-logistics`), `recursion_limit=8`, multi-tool answer + honest failure transcript | `agent_api.py`, `agent_transcript.md` |
| **5. Engineering Report (15 marks)** | Meaningful commit history + resolved merge conflict log, `CONTRIBUTING.md`, API+tool trace rebuild, one-page stakeholder memo | `CONTRIBUTING.md`, `merge_conflict_log.md`, `observability_trace.md`, `memo.md` |

## Setup

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env    # Add TOKENHARBOR_API_KEY, OPENROUTER_API_KEY, JWT_SECRET
```

## Run

```bash
# Terminal 1 — Triage API (port 8000)
uvicorn triage_api:app --port 8000

# Terminal 2 — Logistics Agent API (port 8001)
uvicorn agent_api:app --port 8001

# Container stack (with Docker Desktop running)
docker compose up --build
```

## Verification & Captured Evidence

- **FastAPI 200 / 401 / 403 / 422 checks:** Verified live against `triage_api.py` (see `curl_evidence.md`).
- **MCP unit & invalid-call tests:** `python test_mcp_tools.py` -> **7/7 tests passed** (see `mcp_test_evidence.txt`).
- **Agent multi-tool & honest-failure transcripts:** Verified live against `agent_api.py` + `logistics_mcp.py` (see `agent_transcript.md` and `observability_trace.md`).

## Model & Provider Configuration

- **Triage & Agent LLM:** **DeepSeek V4.1 Flash** (`deepseek-v4.1-flash:free`) via Token Harbor with **NVIDIA Nemotron** (`nvidia/nemotron-3-ultra-550b-a55b:free`) via OpenRouter as fallback (`triage_model.py` also includes a safe deterministic offline fallback if cloud keys are unavailable).
- **MCP Tools:** Deterministic against `clinics.json` (zero API token cost).
- **Agent Safeguard:** `recursion_limit = 8` enforced on every invocation.

## Version & Container Verification

- **Semantic Version:** `1.0.0` (`VERSION`), Git Tag `v1.0.0`, Docker Tags `afyaplus-service-platform:1.0.0` & `afyaplus-service-platform:v1.0.0` (Image ID `41d5baf9040f`).
- **Measured Image Size:** `390 MB` disk usage (`84.2 MB` compressed content size), built on `python:3.12-slim` with BuildKit pip caching.
- **Runtime Secrets Check:** Verified `.env` is absent from `/app` inside the container and `/health` returns `{"service":"afyaplus-triage-api","version":"1.0.0","status":"ok"}` when started with `--env-file .env` (see `container_evidence.md`).
- **Kubernetes Note:** `deployment.yaml` is a read-only reference manifest (no live cluster required per rubric).
