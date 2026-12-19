"""Prompt 19 — Calendar automation payloads (local only; live Google Calendar creation blocked)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def build_january_review_calendar_payloads() -> list[dict[str, Any]]:
    """Build local calendar event payloads for Jan 31, 2027 review and Jan 24, 2027 7-day reminder."""
    brief_sections = [
        "1. SOC 2 Progress — Review 8 Vanta controls, covered vs pending evidence, and audit readiness.",
        "2. First-Wave Outreach Numbers — Review 12-send wave metrics, open rates, and replies.",
        "3. Spam Rate and Domain Reputation — Review weekly Brevo spam placement and 0-100 score.",
        "4. Pricing Calculator Events — Review inbound calculator interactions and conversion funnel.",
        "5. Explicit Go / No-Go Recommendation for February — Document binding decision in AuditChain.",
    ]
    brief_text = "\n".join(brief_sections)

    review_event = {
        "summary": "Trust Vault — January 31 Review Meeting & February Go/No-Go",
        "start": {"dateTime": "2027-01-31T09:00:00-06:00", "timeZone": "America/Chicago"},
        "end": {"dateTime": "2027-01-31T10:00:00-06:00", "timeZone": "America/Chicago"},
        "recurrence": [],
        "one_time_execution": True,
        "description": brief_text,
        "brief_sections": brief_sections,
        "live_created": False,
        "status": "prepared_local_only_blocked_pending_written_approval",
    }

    reminder_event = {
        "summary": "7-Day Reminder: Prepare Brief for Jan 31 Trust Vault Review",
        "start": {"dateTime": "2027-01-24T09:00:00-06:00", "timeZone": "America/Chicago"},
        "end": {"dateTime": "2027-01-24T09:30:00-06:00", "timeZone": "America/Chicago"},
        "recurrence": [],
        "one_time_execution": True,
        "description": "Seven-day reminder ahead of the January 31, 2027 9:00 AM America/Chicago review.\n\n" + brief_text,
        "brief_sections": brief_sections,
        "live_created": False,
        "status": "prepared_local_only_blocked_pending_written_approval",
    }
    return [reminder_event, review_event]


def save_calendar_payloads(output_path: Path) -> list[dict[str, Any]]:
    payloads = build_january_review_calendar_payloads()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payloads, indent=2) + "\n", encoding="utf-8")
    return payloads
