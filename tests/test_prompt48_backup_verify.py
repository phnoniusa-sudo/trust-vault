"""Prompt 48 acceptance tests — valid & corrupted backup restore integrity verification."""
import sqlite3

from backend.audit_chain import AuditChain
from backend.backup_verify import run_monthly_backup_restore_test


def test_valid_and_corrupted_backup_snapshot_restore_tests(tmp_path):
    snap = tmp_path / "snapshot.db"
    src_chain = AuditChain(db_path=snap)
    src_chain.append("key_derivation", {"chain": "solana"})
    src_chain.append("policy_decision", {"chain": "bitcoin", "decision": "BLOCK"})

    obs_chain = AuditChain()
    ok_res = run_monthly_backup_restore_test(snap, obs_chain)
    assert ok_res["result"] == "PASS"
    assert ok_res["critical_alert_raised"] is False
    assert ok_res["temp_instance_destroyed"] is True

    # Simulate corrupted backup snapshot by dropping trigger on copy & altering payload_json
    bad_snap = tmp_path / "corrupted_snapshot.db"
    bad_snap.write_bytes(snap.read_bytes())
    with sqlite3.connect(bad_snap) as conn:
        conn.execute("DROP TRIGGER IF EXISTS prevent_audit_update")
        conn.execute("UPDATE audit_chain SET payload_json = ? WHERE idx = 1", ('{"tampered":true}',))

    fail_res = run_monthly_backup_restore_test(bad_snap, obs_chain)
    assert fail_res["result"] == "FAIL"
    assert fail_res["severity"] == "CRITICAL"
    assert fail_res["critical_alert_raised"] is True
    assert fail_res["temp_instance_destroyed"] is True
    assert obs_chain.verify() is True
