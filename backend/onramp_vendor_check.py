"""Prompt 49 — Quarterly vendor certification & license cadence check comparing live status against compliance/vendors.md."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

BASELINE_VENDORS_PATH = Path(__file__).resolve().parents[1] / "compliance" / "vendors.md"


def parse_baseline_vendors(vendors_md_path: Path = BASELINE_VENDORS_PATH) -> dict[str, str]:
    baseline: dict[str, str] = {}
    for line in vendors_md_path.read_text(encoding="utf-8").splitlines():
        if line.startswith("|") and "---" not in line and "Vendor" not in line:
            parts = [p.strip() for p in line.strip("|").split("|")]
            if len(parts) >= 3:
                baseline[parts[0]] = parts[2]
    return baseline


def run_quarterly_vendor_review(
    observed_statuses: dict[str, str],
    output_issue_path: Path,
    *,
    vendors_md_path: Path = BASELINE_VENDORS_PATH,
    remote_github_create: bool = False,
) -> dict[str, Any] | None:
    if remote_github_create:
        raise PermissionError(
            "Opening remote GitHub issues is blocked pending explicit written chat approval."
        )
    baseline = parse_baseline_vendors(vendors_md_path)
    drifts: list[dict[str, str]] = []
    for vendor, expected_status in baseline.items():
        actual = observed_statuses.get(vendor, "missing")
        if actual != expected_status or "expired" in actual.lower() or "lapsed" in actual.lower():
            drifts.append({"vendor": vendor, "expected": expected_status, "observed": actual})

    if not drifts:
        return None

    issue = {
        "local_only": True,
        "title": f"[Vendor Review] Certification/license change detected for {len(drifts)} vendor(s)",
        "labels": ["vendor-review"],
        "drifts": drifts,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    output_issue_path.parent.mkdir(parents=True, exist_ok=True)
    output_issue_path.write_text(json.dumps(issue, indent=2) + "\n", encoding="utf-8")
    return issue
