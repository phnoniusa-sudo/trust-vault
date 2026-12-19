"""Prompt 12 (and later Prompt 14/44 hooks) — Trust Vault Cron Orchestrator."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from backend.spam_monitor import poll_brevo_placement
from backend.audit_chain import AuditChain


def run_weekly_placement_cron(
    placement_events: list[dict[str, Any]],
    channel_report_path: Path,
    audit_chain: AuditChain,
    *,
    week_label: str = "2026-W51",
) -> dict[str, Any]:
    """Five-step weekly placement cron chain."""
    steps_status: list[dict[str, Any]] = []

    # Step 1: Poll spam monitor
    poll_result = poll_brevo_placement(placement_events)
    steps_status.append({"step": 1, "name": "poll_spam_monitor", "status": "ok"})

    # Step 2: Compute weekly placement rates
    total = poll_result["total"]
    delivered_rate = round((poll_result["delivered"] / total) * 100.0, 2) if total else 0.0
    spam_rate = poll_result["spam_rate_pct"]
    bounce_rate = round((poll_result["bounced"] / total) * 100.0, 2) if total else 0.0
    weekly_entry = {
        "week": week_label,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "total_sent": total,
        "delivered_rate_pct": delivered_rate,
        "spam_rate_pct": spam_rate,
        "bounce_rate_pct": bounce_rate,
    }
    steps_status.append({"step": 2, "name": "compute_weekly_placement", "status": "ok"})

    # Step 3: Append to channel report JSON
    channel_report_path.parent.mkdir(parents=True, exist_ok=True)
    if channel_report_path.exists():
        report_data = json.loads(channel_report_path.read_text(encoding="utf-8"))
    else:
        report_data = {"weeks": []}
    report_data["weeks"].append(weekly_entry)
    channel_report_path.write_text(json.dumps(report_data, indent=2), encoding="utf-8")
    steps_status.append({"step": 3, "name": "append_channel_report_json", "status": "ok"})

    # Step 4: Flag spam rate > 10% as high-level audit record
    audit_severity = "HIGH" if spam_rate > 10.0 else "INFO"
    audit_rec = audit_chain.append(
        "weekly_placement_summary",
        {
            "week": week_label,
            "spam_rate_pct": spam_rate,
            "severity": audit_severity,
            "threshold_exceeded": spam_rate > 10.0,
        },
    )
    steps_status.append({"step": 4, "name": "evaluate_spam_audit_threshold", "status": "ok"})

    # Step 5: Verify AuditChain integrity
    verified = audit_chain.verify()
    steps_status.append({"step": 5, "name": "verify_auditchain_integrity", "status": "ok" if verified else "fail"})

    return {
        "status": "green",
        "steps": steps_status,
        "weekly_entry": weekly_entry,
        "audit_severity": audit_severity,
        "audit_chain_hash": audit_rec.record_hash,
    }


def evaluate_send_pause_guard(
    *,
    spam_rate_pct: float,
    reputation_score: float,
    scheduled_emails: list[dict[str, Any]],
    audit_chain: AuditChain,
) -> dict[str, Any]:
    """Prompt 14 — Halt and queue pending Brevo sends if spam > 10% or reputation < 70."""
    should_pause = spam_rate_pct > 10.0 or reputation_score < 70.0
    if should_pause:
        queued = [{**mail, "status": "queued_paused"} for mail in scheduled_emails]
        audit_rec = audit_chain.append(
            "automatic_send_pause",
            {
                "severity": "CRITICAL",
                "spam_rate_pct": spam_rate_pct,
                "reputation_score": reputation_score,
                "halted_count": len(queued),
                "reason": "spam_rate > 10% or reputation < 70",
            },
        )
        return {
            "paused": True,
            "sent_count": 0,
            "queued_emails": queued,
            "audit_severity": "CRITICAL",
            "audit_chain_hash": audit_rec.record_hash,
        }

    return {
        "paused": False,
        "sent_count": len(scheduled_emails),
        "queued_emails": [],
        "audit_severity": "INFO",
        "audit_chain_hash": None,
    }


def run_daily_sandbox_purge_cron(db_path: Path, *, now_utc: datetime | None = None) -> dict[str, Any]:
    """Prompt 44 — Daily cron job purging sandbox trial records older than 7 days."""
    from backend.trial_purge import purge_expired_sandbox_data
    return purge_expired_sandbox_data(db_path, retention_days=7, now_utc=now_utc)
