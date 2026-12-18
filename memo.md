# Stakeholder Memo — AfyaPlus Service Platform

**To:** CTO, AfyaPlus Health  
**From:** AfyaPlus AI Engineering  
**Re:** Go / No-Go recommendation for the Week 6 service platform  
**Domain:** Health-logistics operations (Triage API + Container + MCP Logistics Agent)

## Recommendation: GO (with pilot conditions)

We recommend proceeding to a controlled pilot of the AfyaPlus Service Platform with the secured Triage API, Docker deployment recipe, and MCP-backed logistics agent running behind JWT authentication.

## What Was Built & Verified

- **Secure FastAPI Service:** `/health` (unprotected probe), `/token` (JWT login), and `/triage` (coordinator-only route with Pydantic constraints and per-user rate limiting), backed by DeepSeek V4.1 Flash / NVIDIA Nemotron with a deterministic offline fallback. Live HTTP verification confirmed `200` (health, login, valid triage), `401` (missing token), `403` (viewer role rejected), and `422` (short invalid message rejected).
- **Containerisation:** `python:3.12-slim` Dockerfile with cache-ordered dependency installation (`390 MB` disk usage / `84.2 MB` compressed, Image ID `41d5baf9040f`), `.dockerignore` verified excluding `.env` from `/app`, live `/health` probe verified with runtime `--env-file .env`, and `1.0.0` semantic versioning matching git tag `v1.0.0`.
- **MCP Server:** 3 validated tools (`check_stock`, `plan_delivery_route`, `get_delivery_eta`) plus `clinics://list` resource over the Python MCP SDK, returning invalid inputs as instructive JSON errors rather than crashing (`7/7` tests passed) and logging one structured line per call.
- **Agent Integration & Observability:** Authenticated `/ask-logistics` LangChain ReAct agent chained `check_stock` and `get_delivery_eta` to answer multi-clinic stock/ETA questions, cleanly refused out-of-scope patient vital-sign queries (*"The available data cannot answer this"*), and emitted end-to-end `trace_id` + MCP tool logs.

## Highest-Value Component

The **JWT-authenticated FastAPI boundary (`auth.py` + `triage_api.py`)** is the highest-value component because it protects every model and agent route with role-based access control, strict schema validation, rate limiting, and request-level audit logging.

## Key Risk & Mitigation

**Risk:** Unbounded agent tool loops can inflate LLM token spend or cause inaccurate logistics guidance if clinic data is missing.  
**Mitigation:** Every agent invocation enforces `recursion_limit = 8`, MCP tools validate clinic/item IDs against `clinics.json` and return errors as data, and the pilot keeps human coordinator confirmation on all reorder/dispatch actions.

## Conditions for Go-Live

1. Run container deployment smoke tests (`--env-file` + `/health`) in staging before cutting over production traffic.
2. Require coordinator sign-off on automated stock-reorder recommendations for the first 4 weeks.
3. Inject `JWT_SECRET` and API keys strictly at runtime via `--env-file`, never inside images or git history.
