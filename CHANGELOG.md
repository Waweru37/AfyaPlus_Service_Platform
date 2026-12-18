# Changelog — AfyaPlus Service Platform

All notable changes to the Week 6 service platform are documented here.
This project follows [Semantic Versioning](https://semver.org/).

## [1.0.0] — 2026-12-17

### Added
- Secure FastAPI triage service (`triage_api.py`): `/health`, `/token` (JWT),
  `/triage` (coordinator-only), typed Pydantic models with field constraints.
- JWT auth module (`auth.py`) with bcrypt password hashing and a `current_user`
  dependency enforcing 401/403 behaviour.
- Per-user rate limiting (`rate_limit.py`).
- MCP logistics server (`logistics_mcp.py`): 3 tools (`check_stock`,
  `plan_delivery_route`, `get_delivery_eta`) + 1 resource (`clinics://list`).
- Authenticated agent endpoint (`agent_api.py`, `/ask-logistics`) with `trace_id`
  propagation into tool logs.
- Containerisation: `Dockerfile` (python:3.12-slim), `.dockerignore`,
  `docker-compose.yml`, and a read-only `deployment.yaml`.
- Engineering report assets: `CONTRIBUTING.md`, `merge_conflict_log.md`,
  `observability_trace.md`, `agent_transcript.md`, `memo.md`.
- MCP test suite `test_mcp_tools.py` with deliberate invalid-call coverage
  (evidence captured in `mcp_test_evidence.txt`).

### Image
- Docker image tag: `afyaplus-service-platform:1.0.0` (matches git tag `v1.0.0`).

[1.0.0]: https://example.com/afyaplus/week6/releases/tag/v1.0.0