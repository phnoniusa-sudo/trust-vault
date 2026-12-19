"""Prompt 32 — On-Ramp Conversion Alert (local issue record tagged onramp-ux; remote GitHub issue blocked)."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def check_onramp_conversion_alert(
    conversion_rate_pct: float,
    funnel_steps: list[dict[str, Any]],
    output_issue_path: Path,
    *,
    threshold_pct: float = 20.0,
    remote_github_create: bool = False,
) -> dict[str, Any] | None:
    if remote_github_create:
        raise PermissionError(
            "Opening remote GitHub issues is blocked pending explicit written chat approval."
        )
    if conversion_rate_pct >= threshold_pct:
        return None

    issue = {
        "local_only": True,
        "title": f"[On-Ramp UX] Click-to-purchase conversion dropped to {conversion_rate_pct:.1f}% (< {threshold_pct:.0f}%)",
        "labels": ["onramp-ux"],
        "conversion_rate_pct": conversion_rate_pct,
        "threshold_pct": threshold_pct,
        "funnel_steps": funnel_steps,
        "funnel_screenshots": [
            "artifacts/funnel/01_purchase_menu_click.png",
            "artifacts/funnel/02_moonpay_quote_fee_display.png",
            "artifacts/funnel/03_sandbox_card_checkout.png",
        ],
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    output_issue_path.parent.mkdir(parents=True, exist_ok=True)
    output_issue_path.write_text(json.dumps(issue, indent=2) + "\n", encoding="utf-8")
    return issue
