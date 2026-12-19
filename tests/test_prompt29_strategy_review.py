"""Prompt 29 acceptance tests — strategy_review_template.md & local issue creation."""
import json
from backend.strategy_review import evaluate_conversion_issue


def test_sub_five_percent_conversion_creates_local_issue_with_template_comment(tmp_path):
    issue_file = tmp_path / "issue_sub5.json"
    issue = evaluate_conversion_issue(3.4, issue_file, remote_github_create=False)
    assert issue is not None
    assert issue_file.exists()

    saved = json.loads(issue_file.read_text(encoding="utf-8"))
    assert saved["local_only"] is True
    first_comment = saved["comments"][0]["body"]
    assert "Root-Cause Diagnosis" in first_comment
    assert "Corrective Decision" in first_comment
    assert "Execution Deadline" in first_comment
