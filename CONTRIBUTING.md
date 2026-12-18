# Contributing â€” AfyaPlus Week 6 Service Platform

## Branching policy
- `main` is the production branch. It is always deployable and protected.
- All feature work happens on short-lived branches named `feat/<short-name>`.
- Bugfixes use `fix/<short-name>`. Releases use `release/v<semver>`.
- No direct pushes to `main`. All changes enter `main` through a pull request
  that passes review and the CI checks.

## Versioning policy
- We use [Semantic Versioning](https://semver.org/) (`MAJOR.MINOR.PATCH`).
- `MAJOR` = breaking API changes (new auth requirement, removed endpoint).
- `MINOR` = new backward-compatible capability (new MCP tool, new route).
- `PATCH` = bugfixes, dependency bumps, documentation.
- Every release is tagged `v<MAJOR>.<MINOR>.<PATCH>`, and the Docker image tag
  matches the git tag (see `Dockerfile`/`docker-compose.yml`).

## Pull request requirements
- Clear description of the change and the issue it addresses.
- At least one approving review before merge.
- All checks pass (lint, tests, Docker build).
- Merge conflict resolution must be recorded in `merge_conflict_log.md`.

## Code standards
- Typed Pydantic models for all request/response bodies.
- Errors returned as instructive data (never raw stack traces to clients).
- One log line per MCP tool call.
- Secrets injected at runtime via `--env-file`, never baked into images.
- Emit timestamped MCP tool logs to both stderr and mcp_tools.log for trace correlation.
- Verify 200/401/403/422 curl checks and 7/7 MCP tests pass before tagging releases.
