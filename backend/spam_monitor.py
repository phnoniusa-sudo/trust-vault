"""Prompt 11 — Brevo spam placement monitor with critical alerting within 1 hour."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any


@dataclass(frozen=True)
class SpamAlert:
    severity: str
    message_id: str
    domain: str
    template_version: str
    detected_within_sla_minutes: float
    reason: str
    timestamp_utc: str


def poll_brevo_placement(
    placement_events: list[dict[str, Any]],
    *,
    sla_minutes: float = 60.0,
    now_utc: datetime | None = None,
) -> dict[str, Any]:
    """Poll Brevo placement statuses and emit critical alerts for spam placement within 1 hour."""
    now = now_utc or datetime.now(timezone.utc)
    alerts: list[SpamAlert] = []
    delivered = 0
    spam = 0
    bounced = 0

    for ev in placement_events:
        status = str(ev.get("placement", "delivered")).lower()
        if status == "delivered":
            delivered += 1
        elif status == "spam":
            spam += 1
            sent_at = datetime.fromisoformat(ev["sent_at_utc"])
            elapsed_min = max(0.0, (now - sent_at).total_seconds() / 60.0)
            if elapsed_min <= sla_minutes:
                alerts.append(
                    SpamAlert(
                        severity="CRITICAL",
                        message_id=ev["message_id"],
                        domain=ev["domain"],
                        template_version=ev["template_version"],
                        detected_within_sla_minutes=round(elapsed_min, 2),
                        reason="Brevo placement reported SPAM within 1-hour SLA window",
                        timestamp_utc=now.isoformat(),
                    )
                )
        elif status == "bounced":
            bounced += 1

    total = len(placement_events)
    spam_rate_pct = round((spam / total) * 100.0, 2) if total else 0.0
    return {
        "total": total,
        "delivered": delivered,
        "spam": spam,
        "bounced": bounced,
        "spam_rate_pct": spam_rate_pct,
        "alerts": [a.__dict__ for a in alerts],
    }
