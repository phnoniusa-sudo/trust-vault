"""Prompt 20 acceptance tests — DMARC TXT content & weekly verification check."""
from backend.dmarc_verify import (
    DMARC_TARGET_QUARANTINE,
    DMARC_WEEK1_TRANSITION,
    get_prepared_dmarc_records,
    verify_dmarc_policy_syntax,
)


def test_dmarc_records_prepared_and_syntax_verified():
    rec = get_prepared_dmarc_records()
    assert rec["host"] == "_dmarc.getlastsignal.com"
    assert rec["dns_published"] is False
    assert "BLOCKED" in rec["mail_tester_live_send"]

    assert verify_dmarc_policy_syntax(DMARC_WEEK1_TRANSITION, expected_policy="none")["valid"] is True
    assert verify_dmarc_policy_syntax(DMARC_TARGET_QUARANTINE, expected_policy="quarantine")["valid"] is True
