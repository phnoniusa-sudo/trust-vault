"""Prompt 5 acceptance tests for SHA3-256 append-only AuditChain."""
import sqlite3
import pytest

from backend.audit_chain import AuditChain, AuditChainTamperAlert


def test_audit_chain_links_events_and_detects_tampering(tmp_path):
    alerts: list[AuditChainTamperAlert] = []
    db_file = tmp_path / "auditchain.db"
    chain = AuditChain(db_path=db_file, alert_handler=alerts.append)

    r0 = chain.append("key_derivation", {"chain": "solana", "path": "m/44'/501'/0'/0'"})
    r1 = chain.append("policy_decision", {"chain": "bitcoin", "decision": "BLOCK", "mitre": "T1565.001"})
    r2 = chain.append("attestation", {"report_id": "dg-2026-12-19", "algorithm": "ML-DSA-65"})

    assert r0.previous_hash == AuditChain.GENESIS_HASH
    assert r1.previous_hash == r0.record_hash
    assert r2.previous_hash == r1.record_hash
    assert len(r2.record_hash) == 64
    assert chain.verify() is True

    # SQLite append-only trigger blocks UPDATE and DELETE
    with sqlite3.connect(db_file) as conn:
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute("UPDATE audit_chain SET event_type = 'forged' WHERE idx = 1")
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute("DELETE FROM audit_chain WHERE idx = 1")

    # Tamper with in-memory record 1 payload -> verify() must fail and trigger alert
    chain.records[1]["payload"]["decision"] = "ALLOW"
    with pytest.raises(AuditChainTamperAlert) as exc_info:
        chain.verify()

    assert exc_info.value.index == 1
    assert len(alerts) == 1
    assert "SHA3-256" in alerts[0].reason
