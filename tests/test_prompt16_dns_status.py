"""Prompt 16 acceptance tests — DNS TXT status record & local dig check."""
from fastapi.testclient import TestClient

from backend.dns_status_record import build_status_txt_record, verify_txt_record_local_dig
from backend.policy_engine import app

client = TestClient(app)


def test_prepared_dns_txt_record_matches_live_compliance_api():
    api_status = client.get("/v1/compliance/status").json()
    record = build_status_txt_record(api_status)

    assert record["host"] == "getlastsignal.com"
    assert record["type"] == "TXT"
    assert record["value"].startswith("status=")
    assert "blocked" in record["published"]

    check = verify_txt_record_local_dig(record["value"], api_status)
    assert check["valid_json"] is True
    assert check["matches_live_api"] is True
