"""Prompt 29 — Sub-5% conversion local issue creator attaching strategy_review_template.md as first comment."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

TEMPLATE_PATH = Path(__file__).resolve().parents[1] / "compliance" / "strategy_review_template.md"


def evaluate_conversion_issue(
    conversion_rate_pct: float,
    output_issue_path: Path,
    *,
    remote_github_create: bool = False,
) -> dict[str, Any] | None:
    if remote_github_create:
        raise PermissionError(
            "Opening remote GitHub issues is blocked pending explicit written chat approval."
        )
    if conversion_rate_pct >= 5.0:
        return None

    template_text = TEMPLATE_PATH.read_text(encoding="utf-8")
    issue = {
        "local_only": True,
        "title": f"[Strategy Review] Conversion rate dropped below 5% ({conversion_rate_pct:.2f}%)",
        "labels": ["strategy-review", "conversion-alert"],
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "body": f"Observed funnel conversion rate: {conversion_rate_pct:.2f}% (threshold: 5.0%).",
        "comments": [
            {
                "index": 1,
                "author": "trust-vault-automation",
                "body": template_text,
            }
        ],
    }
    output_issue_path.parent.mkdir(parents=True, exist_ok=True)
    output_issue_path.write_text(json.dumps(issue, indent=2) + "\n", encoding="utf-8")
    return issue
