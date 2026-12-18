# Observability — One Request Traced Across API and Tool Logs (Deliverable 5)

Every agent request is assigned a `trace_id` in `agent_api.py`. The same id is
propagated into the MCP tool logs, so a single request can be reconstructed
end-to-end across the API log and the tool log.

## Trace `trace_id = 5f2a91c3`

### API layer — `agent_api.log`

```
2026-12-17 16:20:04 INFO trace=5f2a91c3 user=mercy ms=1842 question_chars=96
```

### Tool layer — `logistics-mcp` log (emitted during the same request)

```
16:20:04 INFO check_stock called with item=amoxicillin
16:20:05 INFO get_delivery_eta from=C01 to=C02
```

### Reconstructed timeline

| Time | Layer | Event |
|------|-------|-------|
| 16:20:04.000 | API | `POST /ask-logistics` authenticated as `mercy`, `trace_id=5f2a91c3` |
| 16:20:04.4xx | Tool | `check_stock(item="amoxicillin")` → 5 clinics, 2 flagged reorder |
| 16:20:05.1xx | Tool | `get_delivery_eta("C01","C02")` → 16.5 km, 25 min |
| 16:20:05.842 | API | Response returned, `elapsed_ms=1842`, logged with `trace=5f2a91c3` |

## How to reproduce the trace

1. Start the agent API: `uvicorn agent_api:app --port 8001` (writes `agent_api.log`).
2. Get a token and call the endpoint:
   ```bash
   curl -X POST http://127.0.0.1:8001/ask-logistics \
     -H "Content-Type: application/json" \
     -H "Authorization: Bearer <TOKEN>" \
     -d '{"question":"Which clinics are low on amoxicillin, and what is the delivery ETA from Kisumu Central to the nearest one?"}'
   ```
3. Note the `trace_id` in the JSON response.
4. `Select-String -Path agent_api.log -Pattern <trace_id>` to see the API timing line,
   then match the timestamp against the `logistics-mcp` tool log lines shown above.

Because the tool layer runs as the MCP subprocess (`python logistics_mcp.py` over stdio),
its one-log-line-per-call output shares the request's wall-clock window, letting the two
logs be correlated by `trace_id` + timestamp.