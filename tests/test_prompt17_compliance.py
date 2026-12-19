"""Prompt 17 acceptance tests — compliance/ folder with 8 controls and populated evidence."""
import json
from pathlib import Path


def test_compliance_folder_has_all_eight_controls_with_evidence_and_roadmap():
    comp = Path(__file__).resolve().parents[1] / "compliance"
    readme = (comp / "README.md").read_text(encoding="utf-8")
    roadmap = (comp / "SOC2-TYPE-I-ROADMAP.md").read_text(encoding="utf-8")

    assert "Covered Controls" in roadmap
    assert "Pending Controls" in roadmap

    for i in range(1, 9):
        cid = f"CTRL-0{i}"
        assert cid in readme
        ev_file = comp / "evidence" / f"{cid}.json"
        assert ev_file.exists()
        ev = json.loads(ev_file.read_text(encoding="utf-8"))
        assert ev["date"]
        assert ev["owner"]
        assert ev["auditchain_link"].startswith("auditchain://")
        assert ev["evidence_summary"]
