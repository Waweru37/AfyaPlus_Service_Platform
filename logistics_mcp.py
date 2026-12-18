# logistics_mcp.py - MCP server: validated tools, errors-as-data, logging.
import json
import math
import logging
from mcp.server import MCPServer

mcp = MCPServer("afyaplus-logistics")
logging.basicConfig(level=logging.INFO)
log = logging.getLogger("logistics-mcp")

with open("clinics.json") as f:
    CLINICS = json.load(f)["clinics"]

BY_ID = {c["id"]: c for c in CLINICS}
VALID_ITEMS = ["amoxicillin", "ors_sachets", "malaria_kits"]


@mcp.tool()
def check_stock(item: str) -> str:
    """Check how many units of a medical item each clinic holds.
    Valid items: amoxicillin, ors_sachets, malaria_kits."""
    log.info("check_stock called with item=%s", item)
    if item not in VALID_ITEMS:
        return json.dumps({"error": f"Unknown item '{item}'. Valid items: {VALID_ITEMS}"})
    rows = [{"clinic": c["name"], "county": c["county"], "units": c["stock"][item],
             "reorder_needed": c["stock"][item] < 10} for c in CLINICS]
    return json.dumps({"item": item, "stock": rows})


@mcp.tool()
def plan_delivery_route(start_id: str, stop_ids: list) -> str:
    """Plan a route from a start clinic through a list of stops and back,
    using a nearest-neighbour heuristic at 40 km/h."""
    log.info("plan_delivery_route start=%s stops=%s", start_id, stop_ids)
    if start_id not in BY_ID:
        return json.dumps({"error": f"Unknown start clinic '{start_id}'. Valid: {list(BY_ID)}"})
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
    return json.dumps({"from": start_id, "stops": stop_ids, "route": route,
                       "distance_km": round(total, 1), "eta_minutes": round(total / 40 * 60)})


@mcp.tool()
def get_delivery_eta(from_clinic_id: str, to_clinic_id: str) -> str:
    """Estimate travel time between two clinics at 40 km/h. Estimates only,
    not guaranteed routing. Valid inputs are clinic ids."""
    log.info("get_delivery_eta from=%s to=%s", from_clinic_id, to_clinic_id)
    if from_clinic_id not in BY_ID:
        return json.dumps({"error": f"Unknown clinic '{from_clinic_id}'. Valid: {list(BY_ID)}"})
    if to_clinic_id not in BY_ID:
        return json.dumps({"error": f"Unknown clinic '{to_clinic_id}'. Valid: {list(BY_ID)}"})
    dist = distance_km(BY_ID[from_clinic_id], BY_ID[to_clinic_id])
    return json.dumps({"from": from_clinic_id, "to": to_clinic_id,
                       "distance_km": round(dist, 1), "eta_minutes": round(dist / 40 * 60)})


@mcp.resource("clinics://list")
def list_clinics() -> str:
    """Resource: list all registered clinics with id, name, county, and stock summary."""
    log.info("list_clinics resource read")
    rows = [{"id": c["id"], "name": c["name"], "county": c["county"],
             "stock": c.get("stock", {})} for c in CLINICS]
    return json.dumps({"clinics": rows})


def distance_km(a: dict, b: dict) -> float:
    R = 6371.0
    lat1, lon1 = math.radians(a["lat"]), math.radians(a["lon"])
    lat2, lon2 = math.radians(b["lat"]), math.radians(b["lon"])
    h = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 2 * R * math.asin(math.sqrt(h))


if __name__ == "__main__":
    mcp.run()
