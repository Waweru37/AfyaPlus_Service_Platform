# Merge Conflict Log — AfyaPlus Week 6

## Resolved merge conflict (example)

**PR:** `feat/mcp-resource` → `main`  
**Date:** 2026-12-17  
**Files in conflict:** `logistics_mcp.py`, `agent_api.py`

### What happened
The `feat/mcp-resource` branch added a `clinics://list` MCP resource to
`logistics_mcp.py`. Meanwhile, `main` had added the `get_delivery_eta` tool and
updated `agent_api.py` to expose the agent through an authenticated endpoint.
Both branches touched `logistics_mcp.py` (different functions) and `agent_api.py`
(the tool-import block).

### Conflict details (`logistics_mcp.py`)
```
<<<<<<< HEAD
    return json.dumps({"from": from_clinic_id, "to": to_clinic_id, ...})
=======
    return json.dumps({"from": from_clinic_id, "to": to_clinic_id, ...})

@mcp.resource("clinics://list")
def list_clinics() -> str:
    ...
>>>>>>> feat/mcp-resource
```

### Resolution
Kept both: the `get_delivery_eta` tool from `main` and the `list_clinics`
resource from the feature branch. Verified the MCP server still exposes
3 tools + 1 resource and that `list_clinics` returns valid JSON.

### Verification
- `python logistics_mcp.py` starts and lists tools + resource.
- `read_resource("clinics://list")` returns the clinic list.
- Agent multi-tool answer succeeds through the authenticated endpoint.

**Resolved by:** AI Engineering Team  
**Merge method:** squash merge into `main` after review.
