"""Prompt 47 — Quarterly access review generator covering all 6 integrated services (remote GitHub issue HELD)."""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

REQUIRED_SERVICES = (
    "github_collaborators",
    "oracle_db_users",
    "brevo_accounts",
    "stripe_roles",
    "moonpay_dashboard_users",
    "vanta_seats",
)


def generate_access_review_issue(
    output_path: Path,
    service_counts: dict[str, int] | None = None,
    *,
    remote_github_create: bool = False,
) -> dict[str, Any]:
    if remote_github_create:
        raise PermissionError(
            "Opening remote GitHub issues is blocked pending explicit written chat approval."
        )
    counts = service_counts or {
        "github_collaborators": 1,
        "oracle_db_users": 2,
        "brevo_accounts": 1,
        "stripe_roles": 1,
        "moonpay_dashboard_users": 1,
        "vanta_seats": 1,
    }
    for svc in REQUIRED_SERVICES:
        if svc not in counts:
            raise ValueError(f"Missing required service in access review: {svc}")

    now = datetime.now(timezone.utc)
    due = now + timedelta(days=7)
    rows = "\n".join(f"- **{svc}**: {counts[svc]} user(s)" for svc in REQUIRED_SERVICES)
    issue = {
        "local_only": True,
        "title": f"[Quarterly Access Review] Owner Sign-Off Required by {due.date().isoformat()}",
        "labels": ["access-review"],
        "signoff_deadline_utc": due.isoformat(),
        "service_user_counts": counts,
        "body": f"Quarterly access inventory across all integrated Trust Vault services:\n\n{rows}\n\nAccount owner sign-off required within 7 days.",
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(issue, indent=2) + "\n", encoding="utf-8")
    return issue
