# Observability — Reconstructed Request Trace Across API & Tool Logs (Deliverable 5)

Every `/ask-logistics` request receives a unique `trace_id` in `agent_api.py`, recorded alongside elapsed latency and invoked tool calls in `agent_api.log`, while `logistics_mcp.py` emits one timestamped log line per tool call in `mcp_tools.log`.

## Captured Trace (`trace_id = ebaae330`)

### 1. API Layer (`agent_api.log`)
```text
2026-12-18 21:00:01,833 INFO HTTP Request: POST https://tokenharbor.ai/v1/chat/completions "HTTP/1.1 200 OK"
2026-12-18 21:00:06,263 INFO HTTP Request: POST https://tokenharbor.ai/v1/chat/completions "HTTP/1.1 200 OK"
2026-12-18 21:00:10,294 INFO HTTP Request: POST https://tokenharbor.ai/v1/chat/completions "HTTP/1.1 200 OK"
2026-12-18 21:00:10,296 INFO trace=ebaae330 user=mercy ms=19100 tools=check_stock({'item': 'amoxicillin'}),get_delivery_eta({'from_clinic_id': 'C01', 'to_clinic_id': 'C02'}),get_delivery_eta({'from_clinic_id': 'C01', 'to_clinic_id': 'C04'}) question_chars=125
```

### 2. MCP Tool Layer (`mcp_tools.log`)
```text
2026-12-18 21:00:02,789 INFO logistics-mcp tool=check_stock item=amoxicillin
2026-12-18 21:00:07,302 INFO logistics-mcp tool=get_delivery_eta from=C01 to=C02
2026-12-18 21:00:07,303 INFO logistics-mcp tool=get_delivery_eta from=C01 to=C04
```

### 3. Reconstructed End-to-End Call Flow
1. Authenticated request `POST /ask-logistics` (`user=mercy`, `trace_id=ebaae330`) entered `agent_api.py`.
2. LangGraph ReAct agent (`recursion_limit=8`) spawned `logistics_mcp.py` over stdio and executed: `["check_stock({'item': 'amoxicillin'})", "get_delivery_eta({'from_clinic_id': 'C01', 'to_clinic_id': 'C02'})", "get_delivery_eta({'from_clinic_id': 'C01', 'to_clinic_id': 'C04'})"]`.
3. Each MCP tool emitted one timestamped log line to `mcp_tools.log` inside the exact request execution window.
4. `agent_api.py` returned HTTP 200 with `trace_id=ebaae330` and wrote the API latency summary line to `agent_api.log`.
