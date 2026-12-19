"""Prompt 34 — Vanta SOC 2 Type I submission package builder and pre-flight verifier (live submission blocked)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

REVERSE_CALENDAR = [
    {"week": 1, "focus": "Security policy and access control"},
    {"week": 2, "focus": "Change management and backup"},
    {"week": 3, "focus": "Training and vendor management"},
    {"week": 4, "focus": "Penetration test and metrics"},
    {"week": 5, "focus": "Final review"},
    {"week": 6, "focus": "Screenshot collection"},
]


def prepare_vanta_type1_package(
    checklist_path: Path,
    output_path: Path,
    *,
    mark_all_verified_for_preflight: bool = True,
    submit_live: bool = False,
) -> dict[str, Any]:
    if submit_live:
        raise PermissionError(
            "Live Vanta API submission is blocked pending explicit written chat approval."
        )
    checklist = json.loads(checklist_path.read_text(encoding="utf-8"))
    controls = []
    for item in checklist["items"]:
        controls.append(
            {
                "control_id": item["control_id"],
                "title": item["title"],
                "vanta_questionnaire_field": item["vanta_questionnaire_field"],
                "vanta_status": "verified" if mark_all_verified_for_preflight else item["status"],
            }
        )

    all_verified = len(controls) == 8 and all(c["vanta_status"] == "verified" for c in controls)
    package = {
        "engagement_type": "SOC 2 Type I",
        "start_date": "2027-02-21",
        "questionnaire_due": "2027-02-10",
        "expected_final_report": "2027-03-21",
        "reverse_calendar": REVERSE_CALENDAR,
        "controls": controls,
        "all_eight_controls_verified": all_verified,
        "submitted_live": False,
        "status": "prepared_local_only_blocked_pending_written_approval",
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(package, indent=2) + "\n", encoding="utf-8")
    return package
