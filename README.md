## The AfyaPlus Service Platform (API + Container + MCP Agent)

A self-contained capstone consolidating Week 6: a secured FastAPI triage service
with JWT authentication, a Docker container with Compose and a Kubernetes
manifest, a logistics MCP server (3 tools + 1 resource), and an agent behind its
own authenticated API — all linked by trace ids.

### What's inside

| File | Purpose |
|------|---------|
| `auth.py` | bcrypt hashing + JWT + `current_user` dependency |
| `rate_limit.py` | Per-user rate limiter (5 requests / minute) |
| `triage_model.py` | Triage model (swappable for the Week 4 fine-tuned adapter) |
| `triage_api.py` | `/health`, `/token`, `/triage` (validated, secured, limited) |
| `clinics.json` | Five clinics across four counties |
| `logistics_mcp.py` | MCP server: `check_stock`, `plan_delivery_route`, `get_delivery_eta` + `clinics://list` resource |
| `agent_api.py` | Agent API with trace ids (`/ask-logistics`) |
| `CONTRIBUTING.md` | Branching & versioning policy |
| `merge_conflict_log.md` | Resolved merge conflict evidence |
| `observability_trace.md` | One request traced across API + tool logs |
| `agent_transcript.md` | Multi-tool success + honest-failure transcripts |
| `test_mcp_tools.py` | Unit tests for the MCP tools + resource (incl. invalid calls) |
| `mcp_test_evidence.txt` | Captured test output (7/7 pass, invalid-call errors) |
| `container_evidence.md` | Build/run, semantic tag, image size, cache order |
| `VERSION` / `CHANGELOG.md` | Semantic version `1.0.0` matching git tag `v1.0.0` |
| `memo.md` | One-page stakeholder go/no-go memo |
| `Dockerfile` | Container recipe (slim base, cached layers) |
| `docker-compose.yml` | Multi-service stack |
| `deployment.yaml` | Kubernetes manifest (read-only reference) |

### Deliverables (per the capstone notes)

| Deliverable | Requirement | Status |
|-------------|-------------|--------|
| Secure FastAPI (25) | Typed Pydantic models, JWT `/token`, protected routes 401/403, `/health` unprotected, curl evidence of 200/401/403/422 | `triage_api.py`, `auth.py` |
| Containerisation (15) | Slim base, cached layer order, `.dockerignore`, runtime secrets `--env-file`, tag matches git tag | `Dockerfile`, `docker-compose.yml` |
| MCP server (25) | 2+ tools + 1 resource, docstrings, input checking, errors as data, 1 log line/call, tested invalid call | `logistics_mcp.py` |
| Agent integration (20) | LangChain agent consuming MCP tools, authenticated endpoint, multi-tool answer + honest failure | `agent_api.py` |
| Engineering report (15) | Commit history, resolved merge conflict, CONTRIBUTING.md, trace rebuild, stakeholder memo | `CONTRIBUTING.md`, `merge_conflict_log.md`, `memo.md` |

### Setup

```bash
cd capstone-week6
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

### Run

```bash
# Terminal 1 — triage API (port 8000)
uvicorn triage_api:app --port 8000
# Terminal 2 — agent API (port 8001)
uvicorn agent_api:app --port 8001
# Container stack
docker compose up --build
```

### Test (curl evidence)

```bash
curl http://127.0.0.1:8000/health                                      # 200
curl -X POST http://127.0.0.1:8000/token -H "Content-Type: application/json" \
  -d '{"username":"mercy","password":"logistics2026"}'                  # 200 -> access_token
curl -X POST http://127.0.0.1:8000/triage -H "Content-Type: application/json" \
  -H "Authorization: Bearer <TOKEN>" \
  -d '{"patient_message":"I have chest pain","county":"Kisumu"}'        # 200 (coordinator)
curl -X POST http://127.0.0.1:8000/triage -H "Content-Type: application/json" \
  -d '{"patient_message":"hi","county":"Kisumu"}'                       # 422 (invalid input)
curl -X POST http://127.0.0.1:8000/triage -H "Content-Type: application/json" \
  -d '{"patient_message":"I have chest pain","county":"Kisumu"}'        # 401 (no token)
```

### MCP server test

```bash
python logistics_mcp.py        # exposes tools + clinics://list resource
python test_mcp_tools.py       # 7/7 unit tests incl. deliberate invalid calls
```

The deliberate invalid calls (`check_stock("unobtainium")`, `get_delivery_eta("C01","ZZZ")`)
return instructive JSON error data rather than crashing — see `mcp_test_evidence.txt`.

### Version & image tag

- Semantic version: **1.0.0** (`VERSION`), git tag **`v1.0.0`**.
- Docker image tag: **`afyaplus-service-platform:1.0.0`** (matches the git tag).
- Image size and build/run evidence: see `container_evidence.md`.

### Provider

The agent uses **DeepSeek V4.1 Flash via Token Harbor** (avoids rate limits);
falls back to OpenRouter. The triage stand-in costs nothing. MCP tools against
`clinics.json` are free; spend is entirely in LLM calls.

### Fallback paths

- No Docker Desktop: submit the Dockerfile plus a `docker build` transcript.
- No MCP Inspector: unit-test the tool functions with pytest/asserts and paste terminal evidence.
- No OpenAI credits: keep a deterministic stub model behind the same FastAPI contract.