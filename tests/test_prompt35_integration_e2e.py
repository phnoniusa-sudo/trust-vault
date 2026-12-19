"""Prompt 35 acceptance tests — 3-layer test infrastructure (integration + E2E < 30s + ci.yml wiring)."""
import hashlib
import time
from pathlib import Path
import yaml
from fastapi.testclient import TestClient

from backend.mldsa_ffi import MlDsaFfi
from backend.policy_engine import app

client = TestClient(app)
mldsa = MlDsaFfi()


def test_e2e_seed_to_pq_signed_solana_policy_approval_under_30s():
    t0 = time.monotonic()
    seed = hashlib.sha3_256(b"prompt35-devnet-e2e-seed").digest()
    pk = mldsa.public_key_from_seed("ML-DSA-44", seed)
    tx_digest = "devnet_tx_digest_e2e_001"
    sig = mldsa.sign("ML-DSA-44", seed, tx_digest.encode())

    resp = client.post(
        "/v1/wallet/policy",
        json={
            "chain": "solana",
            "tx_digest_hex": tx_digest,
            "sender_address": "So11111111111111111111111111111111111111112",
            "pq_signature_hex": sig.hex(),
            "pq_public_key_hex": pk.hex(),
            "pq_algorithm": "ML-DSA-44",
        },
    )
    elapsed = time.monotonic() - t0
    assert resp.status_code == 200
    assert resp.json()["decision"] == "ALLOW"
    assert elapsed < 30.0


def test_ci_yml_wires_required_test_and_flutter_jobs():
    ci = yaml.safe_load((Path(__file__).resolve().parents[1] / "ci.yml").read_text(encoding="utf-8"))
    assert "test" in ci["jobs"]
    assert "flutter-build" in ci["jobs"]
    assert "test" in ci["jobs"]["flutter-build"]["needs"]
