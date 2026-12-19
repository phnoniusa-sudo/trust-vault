"""Prompt 12 acceptance tests — 5-step weekly placement cron chain."""
import json
from datetime import datetime, timezone

from backend.cron_orchestrator import run_weekly_placement_cron
from backend.audit_chain import AuditChain


def test_five_step_cron_chain_runs_green_and_flags_high_spam(tmp_path):
    now = datetime.now(timezone.utc).isoformat()
    # 2 out of 10 spam = 20% (> 10%)
    events = [
        {"message_id": f"<m{i}>", "placement": "spam" if i < 2 else "delivered", "domain": "getlastsignal.com", "template_version": "IL15-v2", "sent_at_utc": now}
        for i in range(10)
    ]
    report_path = tmp_path / "channel_report.json"
    chain = AuditChain()

    res = run_weekly_placement_cron(events, report_path, chain, week_label="2026-W51")
    assert res["status"] == "green"
    assert len(res["steps"]) == 5
    assert all(s["status"] == "ok" for s in res["steps"])
    assert res["audit_severity"] == "HIGH"

    saved = json.loads(report_path.read_text(encoding="utf-8"))
    assert len(saved["weeks"]) == 1
    assert saved["weeks"][0]["spam_rate_pct"] == 20.0
    assert chain.records[-1]["payload"]["severity"] == "HIGH"
    assert chain.verify() is True
