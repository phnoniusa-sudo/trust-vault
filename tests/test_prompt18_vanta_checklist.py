"""Prompt 18 acceptance tests — 8-item Vanta checklist mapped to questionnaire fields."""
import json
from pathlib import Path


def test_vanta_checklist_has_eight_items_each_mapped_to_questionnaire_field():
    data = json.loads((Path(__file__).resolve().parents[1] / "compliance" / "vanta_checklist.json").read_text(encoding="utf-8"))
    assert data["oracle_cloud_resources_modified"] is False
    items = data["items"]
    assert len(items) == 8
    fields = [item["vanta_questionnaire_field"] for item in items]
    assert len(set(fields)) == 8
    for item in items:
        assert item["vanta_questionnaire_field"].startswith("VANTA_")
        assert item["title"]
        assert item["evidence_ref"]
