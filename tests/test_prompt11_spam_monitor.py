"""Prompt 11 acceptance tests — spam_monitor.py."""
from datetime import datetime, timedelta, timezone

from backend.spam_monitor import poll_brevo_placement


def test_simulated_spam_placement_triggers_critical_alert_with_domain_and_version():
    now = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)
    events = [
        {
            "message_id": "<m1@mock.brevo>",
            "placement": "delivered",
            "domain": "getlastsignal.com",
            "template_version": "IL15-v2",
            "sent_at_utc": (now - timedelta(minutes=25)).isoformat(),
        },
        {
            "message_id": "<m2@mock.brevo>",
            "placement": "spam",
            "domain": "getlastsignal.com",
            "template_version": "IL15-v2",
            "sent_at_utc": (now - timedelta(minutes=18)).isoformat(),
        },
    ]
    summary = poll_brevo_placement(events, now_utc=now)
    assert summary["spam"] == 1
    assert summary["spam_rate_pct"] == 50.0
    assert len(summary["alerts"]) == 1

    alert = summary["alerts"][0]
    assert alert["severity"] == "CRITICAL"
    assert alert["domain"] == "getlastsignal.com"
    assert alert["template_version"] == "IL15-v2"
    assert alert["detected_within_sla_minutes"] <= 60.0
