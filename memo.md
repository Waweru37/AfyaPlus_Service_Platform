# Stakeholder Memo — AfyaPlus Service Platform

**To:** CTO, AfyaPlus Health  
**From:** AI Engineering Team  
**Re:** Go / no-go recommendation for the Week 6 service platform  
**Domain:** Health-logistics operations (triage API + MCP agent)

## Recommendation: GO (with conditions)

We recommend proceeding to a controlled production pilot of the AfyaPlus Service
Platform, with the triage API, Docker container, and MCP-backed logistics agent
running behind JWT authentication.

## What was built

A complete AI service platform assembled end-to-end:

- **Secure FastAPI service (Deliverable 1):** `/health` (unprotected probe),
  `/token` (JWT login), and `/triage` (protected, coordinator role required).
  Typed Pydantic request/response models with field constraints. Demonstrated
  rejection of invalid input (422) and unauthenticated calls (401) with curl
  evidence.
- **Containerisation (Deliverable 2):** Dockerfile on `python:3.12-slim`,
  cache-friendly layer ordering, `.dockerignore`, runtime secret injection via
  `--env-file` (never baked in), image tagged with a semantic version matching a
  git tag.
- **MCP server (Deliverable 3):** 3 tools (`check_stock`,
  `plan_delivery_route`, `get_delivery_eta`) + 1 resource (`clinics://list`),
  built with the Python MCP SDK, input checking, errors returned as instructive
  data, one log line per call, and tested invalid-call handling.
- **Agent integration (Deliverable 4):** LangChain ReAct agent consuming the MCP
  tools, exposed through an authenticated FastAPI endpoint (`/ask-logistics`)
  reusing the auth module, with one successful multi-tool answer and one honest
  "the data cannot answer this" failure transcript.
- **Engineering report (Deliverable 5):** commit history with a resolved merge
  conflict (see `merge_conflict_log.md`), `CONTRIBUTING.md` branching/versioning
  policy, observability trace rebuilt across API and tool logs, and this memo.

## Highest-value component

The **secured FastAPI triage API with JWT auth** is the highest-value component:
it is the front door that gates every model call, enforces role-based access,
validates input, and provides the audit trail a real health operation requires.
Without it, the MCP tools and agent have no production-grade boundary.

## Risk and mitigation

**Risk:** Agent tool loops can multiply LLM chat calls (and cost) and, if
unchecked, an agent could return a wrong stock/delivery answer that affects
logistics decisions.

**Mitigation:** `recursion_limit` set on every agent invocation (cap of 8),
errors returned as instructive data rather than confident guesses, MCP tools
validated against `clinics.json`, and the pilot runs with human review of all
agent answers before acting on delivery/stock changes.

## Conditions for go-live

1. Human-in-the-loop review of agent answers for the first 4 weeks.
2. Secrets injected only at runtime (`--env-file`), never in the image.
3. Re-run the MCP invalid-call and 401/403/422 curl tests before each release.
