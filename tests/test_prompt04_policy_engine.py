"""Prompt 4 acceptance tests for PolicyEngine FastAPI service."""
import hashlib
import json

from fastapi.testclient import TestClient

from backend.policy_engine import CHAIN_POLICIES, app
from backend.mldsa_ffi import MlDsaFfi

client = TestClient(app)
mldsa = MlDsaFfi()


def test_blocked_chain_returns_403_with_mitre_id_and_signed_audit_record():
    CHAIN_POLICIES["bitcoin"]["allowed"] = False
    resp = client.post(
        "/v1/wallet/policy",
        json={
            "chain": "bitcoin",
            "tx_digest_hex": "deadbeef01",
            "sender_address": "bc1qexample0001",
        },
    )
    assert resp.status_code == 403
    data = resp.json()
    assert data["decision"] == "BLOCK"
    assert data["mitre_attack_id"] == "T1565.001"

    audit = data["audit_record"]
    assert audit["attestation_algorithm"] == "ML-DSA-65"
    # Verify real ML-DSA-65 signature over canonical audit body
    body = {
        k: v
        for k, v in audit.items()
        if k
        not in {
            "record_hash_sha3",
            "attestation_algorithm",
            "attestation_signature_hex",
            "attestation_public_key_hex",
        }
    }
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":")).encode()
    assert mldsa.verify(
        "ML-DSA-65",
        bytes.fromhex(audit["attestation_public_key_hex"]),
        canonical,
        bytes.fromhex(audit["attestation_signature_hex"]),
    )


def test_solana_mandatory_pq_signature_enforced():
    # Missing PQ signature -> 403
    resp_missing = client.post(
        "/v1/wallet/policy",
        json={
            "chain": "solana",
            "tx_digest_hex": "soltx123",
            "sender_address": "So11111111111111111111111111111111111111112",
        },
    )
    assert resp_missing.status_code == 403
    assert resp_missing.json()["mitre_attack_id"] == "T1557"

    # Valid real ML-DSA-44 signature -> 200 ALLOW
    seed = hashlib.sha3_256(b"solana-user-seed").digest()
    pk = mldsa.public_key_from_seed("ML-DSA-44", seed)
    sig = mldsa.sign("ML-DSA-44", seed, b"soltx123")
    resp_ok = client.post(
        "/v1/wallet/policy",
        json={
            "chain": "solana",
            "tx_digest_hex": "soltx123",
            "sender_address": "So11111111111111111111111111111111111111112",
            "pq_signature_hex": sig.hex(),
            "pq_public_key_hex": pk.hex(),
            "pq_algorithm": "ML-DSA-44",
        },
    )
    assert resp_ok.status_code == 200
    assert resp_ok.json()["decision"] == "ALLOW"
    assert resp_ok.json()["mitre_attack_id"] == "T1078"
