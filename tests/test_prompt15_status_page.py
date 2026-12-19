"""Prompt 15 acceptance tests — Public compliance status page (no login, threshold 70 flip)."""
from fastapi.testclient import TestClient

from backend.policy_engine import app
from backend.status_page import COMPLIANCE_STATE

client = TestClient(app)


def test_public_status_page_flips_state_across_reputation_70_without_login():
    COMPLIANCE_STATE.update({"spam_rate_pct": 2.0, "reputation_score": 85.0, "under_review": False})
    r1 = client.get("/v1/compliance/status")
    assert r1.status_code == 200
    assert r1.json()["state"] == "Sending Active"

    h1 = client.get("/compliance/status")
    assert h1.status_code == 200
    assert "Sending Active" in h1.text

    # Cross below 70 -> Paused for Reputation
    COMPLIANCE_STATE.update({"reputation_score": 69.0})
    r2 = client.get("/v1/compliance/status")
    assert r2.json()["state"] == "Paused for Reputation"
    assert "Paused for Reputation" in client.get("/compliance/status").text

    # Under review -> Domain Under Review
    COMPLIANCE_STATE.update({"under_review": True})
    assert client.get("/v1/compliance/status").json()["state"] == "Domain Under Review"
