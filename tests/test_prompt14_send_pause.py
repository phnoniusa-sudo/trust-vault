"""Prompt 14 acceptance tests — Automatic send pause on spam > 10% or reputation < 70."""
from backend.cron_orchestrator import evaluate_send_pause_guard
from backend.audit_chain import AuditChain


def test_simulated_12_percent_spam_halts_three_scheduled_emails_and_writes_critical_audit():
    chain = AuditChain()
    scheduled = [
        {"id": "mail-1", "to": "a@example.com"},
        {"id": "mail-2", "to": "b@example.com"},
        {"id": "mail-3", "to": "c@example.com"},
    ]
    res = evaluate_send_pause_guard(
        spam_rate_pct=12.0,
        reputation_score=78.0,
        scheduled_emails=scheduled,
        audit_chain=chain,
    )
    assert res["paused"] is True
    assert res["sent_count"] == 0
    assert len(res["queued_emails"]) == 3
    assert all(m["status"] == "queued_paused" for m in res["queued_emails"])
    assert res["audit_severity"] == "CRITICAL"
    assert chain.records[-1]["payload"]["severity"] == "CRITICAL"
    assert chain.verify() is True
