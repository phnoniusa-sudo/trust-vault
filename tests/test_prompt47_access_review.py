"""Prompt 47 acceptance tests — quarterly access review workflow & 6-service local issue."""
from pathlib import Path
import yaml

from backend.access_review import REQUIRED_SERVICES, generate_access_review_issue


def test_quarterly_access_review_cron_and_issue_include_all_six_services(tmp_path):
    wf = yaml.safe_load((Path(__file__).resolve().parents[1] / ".github" / "workflows" / "quarterly-access-review.yml").read_text(encoding="utf-8"))
    on_block = wf.get("on") or wf.get(True)
    assert on_block["schedule"][0]["cron"] == "0 9 1 1,4,7,10 *"

    out = tmp_path / "access_review.json"
    issue = generate_access_review_issue(out, remote_github_create=False)
    assert "access-review" in issue["labels"]
    for svc in REQUIRED_SERVICES:
        assert svc in issue["service_user_counts"]
        assert svc in issue["body"]
