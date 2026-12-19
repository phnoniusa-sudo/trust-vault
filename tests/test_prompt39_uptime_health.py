"""Prompt 39 acceptance tests — /health flips to red on DB disconnect & emits 2-failure alert locally."""
from fastapi.testclient import TestClient

from backend.health import HEALTH_STATE
from backend.policy_engine import app

client = TestClient(app)


def test_db_disconnect_flips_health_to_red_and_triggers_alert_on_two_failures():
    HEALTH_STATE.update({"database_connected": True, "auditchain_ok": True, "consecutive_failures": 0, "alerts_emitted": []})
    r_ok = client.get("/health")
    assert r_ok.status_code == 200
    assert r_ok.json()["dashboard_color"] == "green"

    try:
        HEALTH_STATE["database_connected"] = False
        r1 = client.get("/health")
        assert r1.status_code == 503
        assert r1.json()["dashboard_color"] == "red"
        assert r1.json()["dependencies"]["database"] == "red"
        assert len(HEALTH_STATE["alerts_emitted"]) == 0

        r2 = client.get("/health")
        assert r2.status_code == 503
        assert len(HEALTH_STATE["alerts_emitted"]) == 1
        assert HEALTH_STATE["alerts_emitted"][0]["severity"] == "CRITICAL"
    finally:
        HEALTH_STATE.update({"database_connected": True, "consecutive_failures": 0, "alerts_emitted": []})
