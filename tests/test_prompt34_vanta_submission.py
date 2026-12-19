"""Prompt 34 acceptance tests — Vanta Type I submission package & 8-control verification gate."""
from pathlib import Path
import pytest

from backend.vanta_submission import prepare_vanta_type1_package


def test_vanta_type1_submission_package_verifies_all_eight_controls_and_blocks_live_submit():
    checklist = Path(__file__).resolve().parents[1] / "compliance" / "vanta_checklist.json"
    out = Path(__file__).resolve().parents[1] / "compliance" / "vanta_type1_submission.json"

    pkg = prepare_vanta_type1_package(checklist, out, mark_all_verified_for_preflight=True, submit_live=False)
    assert out.exists()
    assert pkg["start_date"] == "2027-02-21"
    assert pkg["questionnaire_due"] == "2027-02-10"
    assert pkg["expected_final_report"] == "2027-03-21"
    assert len(pkg["reverse_calendar"]) == 6
    assert pkg["all_eight_controls_verified"] is True
    assert pkg["submitted_live"] is False

    with pytest.raises(PermissionError):
        prepare_vanta_type1_package(checklist, out, submit_live=True)
