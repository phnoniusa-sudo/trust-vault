from pathlib import Path
"""Prompt 36 acceptance tests — secrets_check.py rejects fake Alchemy key and passes clean repo."""
from backend.secrets_check import main as secrets_main, scan_for_secrets


def test_fake_alchemy_key_in_python_file_is_rejected_and_clean_repo_passes(tmp_path):
    bad = tmp_path / "config.py"
    bad.write_text('ALCHEMY_API_KEY = "alch_FAKE_TEST_KEY_1234567890abcd"\n', encoding="utf-8")

    findings = scan_for_secrets(tmp_path)
    assert len(findings) == 1
    assert findings[0].provider == "alchemy_api_key"
    assert secrets_main(["secrets_check.py", str(tmp_path)]) == 1

    # Entire Trust Vault repo must pass with zero hardcoded secrets
    assert secrets_main(["secrets_check.py", str(Path(__file__).resolve().parents[1])]) == 0
