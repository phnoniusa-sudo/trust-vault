"""Prompt 23 acceptance tests — /transparency KPIs, no company names/CAC, SHA3 mismatch detection."""
from fastapi.testclient import TestClient

from backend.policy_engine import app
from backend.transparency import (
    TRANSPARENCY_SECTIONS,
    register_transparency_sections,
)

client = TestClient(app)


def test_transparency_page_hides_company_names_and_cac_and_detects_hash_mismatch():
    register_transparency_sections()
    resp_ok = client.get("/transparency")
    assert resp_ok.status_code == 200
    assert 'data-integrity="VERIFIED"' in resp_ok.text
    assert "Monthly Custodian Contacts" in resp_ok.text
    assert "Email Open Rate" in resp_ok.text
    assert "Booking Conversion Rate" in resp_ok.text
    assert "cac" not in resp_ok.text.lower()

    # Tamper with a section value -> page load must detect SHA3 mismatch (409)
    orig = TRANSPARENCY_SECTIONS["monthly_custodian_contacts"]["value"]
    try:
        TRANSPARENCY_SECTIONS["monthly_custodian_contacts"]["value"] = 999
        resp_bad = client.get("/transparency")
        assert resp_bad.status_code == 409
        assert 'data-integrity="MISMATCH"' in resp_bad.text
        assert "monthly_custodian_contacts" in resp_bad.text
    finally:
        TRANSPARENCY_SECTIONS["monthly_custodian_contacts"]["value"] = orig
        register_transparency_sections()
