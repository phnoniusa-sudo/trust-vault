"""Prompt 50 acceptance tests — release gate blocks unchecked checklist and failing secrets scan."""
from pathlib import Path
from backend.release_gate import evaluate_release_gate


def test_release_gate_blocks_unchecked_checklist_and_blocks_failing_secrets_scan(tmp_path):
    # 1. Repo RELEASE_CHECKLIST.md has all checkboxes unchecked -> release blocked
    repo_root = Path(__file__).resolve().parents[1]
    res_repo = evaluate_release_gate(repo_root / "RELEASE_CHECKLIST.md", repo_root)
    assert res_repo["allowed"] is False
    assert res_repo["unchecked_count"] >= 6

    # 2. Even if all checkboxes are checked, a failing secrets scan MUST block release
    checked = tmp_path / "RELEASE_CHECKLIST.md"
    checked.write_text("- [x] All checks\n", encoding="utf-8")
    leaky = tmp_path / "leak.py"
    leaky.write_text("ALCHEMY_API" + '_KEY = "alch_' + 'LEAKED_TEST_KEY_1234567890"\n', encoding="utf-8")

    res_leak = evaluate_release_gate(checked, tmp_path)
    assert res_leak["allowed"] is False
    assert res_leak["secret_findings_count"] == 1

    # 3. Checked checklist + clean tree -> gate passes
    leaky.unlink()
    res_ok = evaluate_release_gate(checked, tmp_path)
    assert res_ok["allowed"] is True
