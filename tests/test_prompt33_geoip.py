"""Prompt 33 acceptance tests — MaxMind GeoIP signup blocking & ASN warning cron."""
from datetime import datetime, timezone
from fastapi.testclient import TestClient

from backend.audit_chain import AuditChain
from backend.geoip import GEOIP_AUDIT_CHAIN, run_weekly_asn_abuse_check
from backend.policy_engine import app

client = TestClient(app)


def test_sanctioned_iran_north_korea_cuba_ips_blocked_with_403_and_hashed_ip_logged():
    for ip, expected_cc in [("5.160.0.10", "IR"), ("175.45.176.5", "KP"), ("152.206.0.12", "CU")]:
        resp = client.post("/v1/auth/signup", json={"email": "u@example.com", "client_ip": ip})
        assert resp.status_code == 403
        assert resp.json()["detail"] == "Access unavailable in your region."
        rec = GEOIP_AUDIT_CHAIN.records[-1]
        assert rec["payload"]["country_code"] == expected_cc
        assert ip not in str(rec["payload"])
        assert len(rec["payload"]["ip_hash_sha3"]) == 64

    # Non-sanctioned US IP allowed
    ok = client.post("/v1/auth/signup", json={"email": "us@example.com", "client_ip": "198.51.100.25"})
    assert ok.status_code == 200
    assert GEOIP_AUDIT_CHAIN.verify() is True


def test_repeated_asn_attempts_above_10_in_24h_flags_warning():
    now = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)
    attempts = [{"asn": "AS44244", "timestamp_utc": now.isoformat()} for _ in range(11)]
    chain = AuditChain()
    warnings = run_weekly_asn_abuse_check(attempts, chain, now_utc=now)
    assert len(warnings) == 1
    assert warnings[0]["severity"] == "WARNING"
    assert warnings[0]["asn"] == "AS44244"
