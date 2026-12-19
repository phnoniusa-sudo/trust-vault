"""Prompt 4 — Trust Vault PolicyEngine FastAPI service."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from typing import Any

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from .audit_chain import AuditChain
from .mldsa_ffi import MlDsaFfi

app = FastAPI(title="Trust Vault PolicyEngine", version="1.0.0")

# Deterministic local governance signing seed for test/local operation (ML-DSA-65)
_GOV_SEED_32 = hashlib.sha3_256(b"trust-vault-local-governance-mldsa65-seed").digest()
_mldsa = MlDsaFfi()
_GOV_PUBLIC_KEY = _mldsa.public_key_from_seed("ML-DSA-65", _GOV_SEED_32)

# Chain policy state
CHAIN_POLICIES: dict[str, dict[str, Any]] = {
    "solana": {
        "allowed": True,
        "require_pq_signature": True,
        "pq_algorithm": "ML-DSA-44",
        "mitre_coverage_pct": 94.0,
        "priority": 0,
    },
    "evm": {
        "allowed": True,
        "require_pq_signature": False,
        "pq_algorithm": "NONE",
        "mitre_coverage_pct": 88.0,
        "priority": 1,
    },
    "bitcoin": {
        "allowed": False,
        "require_pq_signature": False,
        "pq_algorithm": "NONE",
        "mitre_coverage_pct": 76.0,
        "priority": 2,
    },
}

AUDIT_RECORDS: list[dict[str, Any]] = []
AUDIT_CHAIN = AuditChain()


class PolicyEvaluateRequest(BaseModel):
    chain: str
    tx_digest_hex: str
    sender_address: str
    pq_signature_hex: str | None = None
    pq_public_key_hex: str | None = None
    pq_algorithm: str | None = None


class ChainPolicyUpdate(BaseModel):
    chain: str
    allowed: bool
    require_pq_signature: bool = False
    priority: int | None = None


def _sign_audit_record(record_body: dict[str, Any]) -> dict[str, Any]:
    chain_rec = AUDIT_CHAIN.append(record_body.get("event_type", "attestation"), record_body)
    enriched = {
        **record_body,
        "audit_chain_index": chain_rec.index,
        "audit_chain_hash_sha3": chain_rec.record_hash,
    }
    canonical = json.dumps(enriched, sort_keys=True, separators=(",", ":")).encode()
    record_hash = hashlib.sha3_256(canonical).hexdigest()
    sig_bytes = _mldsa.sign("ML-DSA-65", _GOV_SEED_32, canonical)
    signed = {
        **enriched,
        "record_hash_sha3": record_hash,
        "attestation_algorithm": "ML-DSA-65",
        "attestation_signature_hex": sig_bytes.hex(),
        "attestation_public_key_hex": _GOV_PUBLIC_KEY.hex(),
    }
    AUDIT_RECORDS.append(signed)
    return signed


@app.get("/v1/wallet/policy/chains")
def get_chain_policies() -> dict[str, Any]:
    ordered = sorted(
        [{"chain": k, **v} for k, v in CHAIN_POLICIES.items()],
        key=lambda item: item.get("priority", 99),
    )
    return {"chains": ordered}


@app.put("/v1/wallet/policy/chains")
def update_chain_policy(update: ChainPolicyUpdate) -> dict[str, Any]:
    key = update.chain.lower()
    existing = CHAIN_POLICIES.get(
        key,
        {
            "allowed": False,
            "require_pq_signature": False,
            "pq_algorithm": "NONE",
            "mitre_coverage_pct": 80.0,
            "priority": len(CHAIN_POLICIES),
        },
    )
    existing["allowed"] = update.allowed
    existing["require_pq_signature"] = update.require_pq_signature
    if update.require_pq_signature and key == "solana":
        existing["pq_algorithm"] = "ML-DSA-44"
    if update.priority is not None:
        existing["priority"] = update.priority
    CHAIN_POLICIES[key] = existing

    audit = _sign_audit_record(
        {
            "event_type": "chain_policy_updated",
            "chain": key,
            "allowed": existing["allowed"],
            "require_pq_signature": existing["require_pq_signature"],
            "mitre_attack_id": "T1562.001",
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        }
    )
    return {"chain": key, "policy": existing, "audit_record": audit}


@app.post("/v1/wallet/policy")
def evaluate_policy(req: PolicyEvaluateRequest) -> JSONResponse:
    chain = req.chain.lower()
    policy = CHAIN_POLICIES.get(chain)
    now = datetime.now(timezone.utc).isoformat()

    if policy is None or not policy["allowed"]:
        mitre_id = "T1565.001"  # Stored Data Manipulation / Unauthorized Chain Execution
        audit = _sign_audit_record(
            {
                "event_type": "policy_decision",
                "decision": "BLOCK",
                "reason": f"Chain '{chain}' is blocked by wallet policy",
                "chain": chain,
                "sender_address": req.sender_address,
                "tx_digest_hex": req.tx_digest_hex,
                "mitre_attack_id": mitre_id,
                "timestamp_utc": now,
            }
        )
        return JSONResponse(
            status_code=403,
            content={
                "decision": "BLOCK",
                "reason": f"Chain '{chain}' is blocked by wallet policy",
                "mitre_attack_id": mitre_id,
                "audit_record": audit,
            },
        )

    if policy.get("require_pq_signature", False):
        mitre_pq_id = "T1557"  # Cryptographic downgrade / missing PQ attestation
        if not req.pq_signature_hex or not req.pq_public_key_hex:
            audit = _sign_audit_record(
                {
                    "event_type": "policy_decision",
                    "decision": "BLOCK",
                    "reason": f"Mandatory ML-DSA-44 post-quantum signature missing for '{chain}'",
                    "chain": chain,
                    "sender_address": req.sender_address,
                    "tx_digest_hex": req.tx_digest_hex,
                    "mitre_attack_id": mitre_pq_id,
                    "timestamp_utc": now,
                }
            )
            return JSONResponse(
                status_code=403,
                content={
                    "decision": "BLOCK",
                    "reason": f"Mandatory ML-DSA-44 post-quantum signature missing for '{chain}'",
                    "mitre_attack_id": mitre_pq_id,
                    "audit_record": audit,
                },
            )
        try:
            pk = bytes.fromhex(req.pq_public_key_hex)
            sig = bytes.fromhex(req.pq_signature_hex)
            valid = _mldsa.verify("ML-DSA-44", pk, req.tx_digest_hex.encode(), sig)
        except Exception:
            valid = False
        if not valid:
            audit = _sign_audit_record(
                {
                    "event_type": "policy_decision",
                    "decision": "BLOCK",
                    "reason": f"Invalid ML-DSA-44 post-quantum signature for '{chain}'",
                    "chain": chain,
                    "sender_address": req.sender_address,
                    "tx_digest_hex": req.tx_digest_hex,
                    "mitre_attack_id": mitre_pq_id,
                    "timestamp_utc": now,
                }
            )
            return JSONResponse(
                status_code=403,
                content={
                    "decision": "BLOCK",
                    "reason": f"Invalid ML-DSA-44 post-quantum signature for '{chain}'",
                    "mitre_attack_id": mitre_pq_id,
                    "audit_record": audit,
                },
            )

    mitre_allow_id = "T1078"
    audit = _sign_audit_record(
        {
            "event_type": "policy_decision",
            "decision": "ALLOW",
            "reason": "Transaction complies with active chain policy",
            "chain": chain,
            "sender_address": req.sender_address,
            "tx_digest_hex": req.tx_digest_hex,
            "mitre_attack_id": mitre_allow_id,
            "timestamp_utc": now,
        }
    )
    return JSONResponse(
        status_code=200,
        content={
            "decision": "ALLOW",
            "mitre_attack_id": mitre_allow_id,
            "audit_record": audit,
        },
    )

from .status_page import router as status_router
app.include_router(status_router)

from .transparency import router as transparency_router
app.include_router(transparency_router)

from .geoip import router as geoip_router
app.include_router(geoip_router)

from .health import router as health_router
app.include_router(health_router)
