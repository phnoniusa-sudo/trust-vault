"""Prompt 7 acceptance tests — CI YAML validation & private key leakage scanner."""
from pathlib import Path
import yaml

from backend.attestation_verify import main as verify_main, scan_path


def test_ci_yml_contains_flutter_build_appbundle_ipa_cache_and_scanner():
    ci_path = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "ci.yml"
    data = yaml.safe_load(ci_path.read_text(encoding="utf-8"))
    jobs = data["jobs"]
    assert "attestation-verify" in jobs
    assert "flutter-build" in jobs

    raw = ci_path.read_text(encoding="utf-8")
    assert "appbundle" in raw
    assert "ipa" in raw
    assert "actions/cache@v4" in raw
    assert "attestation_verify.py" in raw


def test_debug_key_log_fails_ci_and_clean_repo_passes(tmp_path):
    bad_file = tmp_path / "leaky_wallet.dart"
    bad_file.write_text("void dump(String privateKey) { debugPrint('key=' + privateKey); }\n")
    findings = scan_path(tmp_path)
    assert len(findings) == 1
    assert findings[0].rule == "debug_key_log"
    assert verify_main(["attestation_verify.py", str(tmp_path)]) == 1

    # Clean Trust Vault repo itself must pass
    assert verify_main(["attestation_verify.py", str(Path(__file__).resolve().parents[1] / "trust_vault_core")]) == 0
    assert verify_main(["attestation_verify.py", str(Path(__file__).resolve().parents[1] / "backend")]) == 0
