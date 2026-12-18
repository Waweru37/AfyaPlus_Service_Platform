# test_mcp_tools.py - unit tests for the Week 6 MCP tools + resource (Deliverable 3).
# Runs with plain asserts (or pytest). Covers normal calls, every tool, the
# clinics://list resource, and at least one DELIBERATE invalid call whose error
# response is asserted to be instructive data (not a crash).
# Run from the AfyaPlus_Service_Platform directory: python test_mcp_tools.py
import json

import logistics_mcp as m


def test_check_stock_valid():
    out = json.loads(m.check_stock("amoxicillin"))
    assert "stock" in out and len(out["stock"]) == 5
    print("PASS test_check_stock_valid")


def test_check_stock_invalid_is_data():
    # Deliberate invalid call: unknown item must return instructive error DATA.
    out = json.loads(m.check_stock("unobtainium"))
    assert "error" in out and "Valid items" in out["error"]
    print("PASS test_check_stock_invalid_is_data ->", out["error"])


def test_plan_delivery_route_valid():
    out = json.loads(m.plan_delivery_route("C01", ["C02", "C03"]))
    assert "route" in out and out["route"][0] == "C01" and out["route"][-1] == "C01"
    assert out["distance_km"] > 0
    print("PASS test_plan_delivery_route_valid ->", out["distance_km"], "km")


def test_plan_delivery_route_invalid_stop():
    out = json.loads(m.plan_delivery_route("C01", ["NOPE"]))
    assert "error" in out
    print("PASS test_plan_delivery_route_invalid_stop ->", out["error"])


def test_get_delivery_eta_valid():
    out = json.loads(m.get_delivery_eta("C01", "C02"))
    assert out["from"] == "C01" and out["to"] == "C02" and out["eta_minutes"] >= 0
    print("PASS test_get_delivery_eta_valid ->", out["eta_minutes"], "min")


def test_get_delivery_eta_invalid():
    # Deliberate invalid call: unknown clinic id must not crash.
    out = json.loads(m.get_delivery_eta("C01", "ZZZ"))
    assert "error" in out
    print("PASS test_get_delivery_eta_invalid ->", out["error"])


def test_clinics_resource():
    out = json.loads(m.list_clinics())
    assert "clinics" in out and len(out["clinics"]) == 5
    print("PASS test_clinics_resource ->", len(out["clinics"]), "clinics")


def main():
    tests = [test_check_stock_valid, test_check_stock_invalid_is_data,
             test_plan_delivery_route_valid, test_plan_delivery_route_invalid_stop,
             test_get_delivery_eta_valid, test_get_delivery_eta_invalid,
             test_clinics_resource]
    for t in tests:
        t()
    print(f"\n{len(tests)}/{len(tests)} MCP tests passed.")


if __name__ == "__main__":
    main()