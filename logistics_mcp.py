# logistics_mcp.py - MCP server: validated tools, errors-as-data, one log line per call.
import json
import logging
import math
import os
try:
    from mcp.server.fastmcp import FastMCP as _MCPServer
except ImportError:
    from mcp.server import MCPServer as _MCPServer

mcp = _MCPServer("afyaplus-logistics")

LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s %(message)s"
log = logging.getLogger("logistics-mcp")
log.setLevel(logging.INFO)
if not log.handlers:
    _fmt = logging.Formatter(LOG_FORMAT)
    _fh = logging.FileHandler(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mcp_tools.log"), encoding="utf-8")
    _fh.setFormatter(_fmt)
    _sh = logging.StreamHandler()
    _sh.setFormatter(_fmt)
    log.addHandler(_fh)
    log.addHandler(_sh)
log.propagate = False

with open(os.path.join(os.path.dirname(__file__), "clinics.json"), encoding="utf-8") as f:
    CLINICS = json.load(f)["clinics"]

BY_ID = {c["id"]: c for c in CLINICS}
VALID_ITEMS = ["amoxicillin", "ors_sachets", "malaria_kits"]


@mcp.tool()
def check_stock(item: str) -> str:
    """Check how many units of a medical item each clinic holds.
    Valid items: amoxicillin, ors_sachets, malaria_kits."""
    log.info("tool=check_stock item=%s", item)
    if not isinstance(item, str) or item not in VALID_ITEMS:
        return json.dumps({"error": f"Unknown item '{item}'. Valid items: {VALID_ITEMS}"})
    rows = [
        {
            "id": c["id"],
            "clinic": c["name"],
            "county": c["county"],
            "units": c["stock"][item],
            "reorder_needed": c["stock"][item] < 10,
        }
        for c in CLINICS
    ]
    return json.dumps({"item": item, "stock": rows})


@mcp.tool()
def plan_delivery_route(start_id: str, stop_ids: list) -> str:
    """Plan a route from a start clinic through a list of stops and back,
    using a nearest-neighbour heuristic at 40 km/h."""
    log.info("tool=plan_delivery_route start=%s stops=%s", start_id, stop_ids)
    if start_id not in BY_ID:
        return json.dumps({"error": f"Unknown start clinic '{start_id}'. Valid: {list(BY_ID)}"})
    if not isinstance(stop_ids, list) or not stop_ids:
        return json.dumps({"error": "stop_ids must be a non-empty list of clinic IDs."})
    for sid in stop_ids:
        if sid not in BY_ID:
            return json.dumps({"error": f"Unknown stop clinic '{sid}'. Valid: {list(BY_ID)}"})

    current, remaining, route, total = BY_ID[start_id], list(stop_ids), [start_id], 0.0
    while remaining:
        nearest = min(remaining, key=lambda sid: distance_km(current, BY_ID[sid]))
        total += distance_km(current, BY_ID[nearest])
        current = BY_ID[nearest]
        route.append(nearest)
        remaining.remove(nearest)
    total += distance_km(current, BY_ID[start_id])
    route.append(start_id)
    return json.dumps({
        "from": start_id,
        "stops": stop_ids,
        "route": route,
        "distance_km": round(total, 1),
        "eta_minutes": round(total / 40 * 60),
    })


@mcp.tool()
def get_delivery_eta(from_clinic_id: str, to_clinic_id: str) -> str:
    """Estimate travel time between two clinics at 40 km/h. Estimates only,
    not guaranteed routing. Valid inputs are clinic ids."""
    log.info("tool=get_delivery_eta from=%s to=%s", from_clinic_id, to_clinic_id)
    if from_clinic_id not in BY_ID:
        return json.dumps({"error": f"Unknown clinic '{from_clinic_id}'. Valid: {list(BY_ID)}"})
    if to_clinic_id not in BY_ID:
        return json.dumps({"error": f"Unknown clinic '{to_clinic_id}'. Valid: {list(BY_ID)}"})
    dist = distance_km(BY_ID[from_clinic_id], BY_ID[to_clinic_id])
    return json.dumps({
        "from": from_clinic_id,
        "to": to_clinic_id,
        "distance_km": round(dist, 1),
        "eta_minutes": round(dist / 40 * 60),
    })


@mcp.resource("clinics://list")
def list_clinics() -> str:
    """Resource: list all registered clinics with id, name, county, and stock summary."""
    log.info("resource=clinics://list")
    rows = [
        {
            "id": c["id"],
            "name": c["name"],
            "county": c["county"],
            "stock": c.get("stock", {}),
        }
        for c in CLINICS
    ]
    return json.dumps({"clinics": rows})


def distance_km(a: dict, b: dict) -> float:
    r = 6371.0
    lat1, lon1 = math.radians(a["lat"]), math.radians(a["lon"])
    lat2, lon2 = math.radians(b["lat"]), math.radians(b["lon"])
    h = (
        math.sin((lat2 - lat1) / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    )
    return 2 * r * math.asin(math.sqrt(h))


if __name__ == "__main__":
    mcp.run()
