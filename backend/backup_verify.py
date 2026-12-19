"""Prompt 48 — Monthly backup restore verification on ephemeral local DB (no Oracle Cloud instances touched)."""
from __future__ import annotations

import json
import shutil
import sqlite3
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .audit_chain import AuditChain


def run_monthly_backup_restore_test(
    snapshot_db_path: Path,
    audit_chain: AuditChain,
) -> dict[str, Any]:
    """Restore snapshot into an ephemeral temp DB, verify AuditChain SHA3 integrity, destroy temp DB, log result."""
    now = datetime.now(timezone.utc).isoformat()
    tmp_dir = Path(tempfile.mkdtemp(prefix="tv_restore_test_"))
    restored_db = tmp_dir / "restored_snapshot.db"
    passed = False
    error_reason = ""
    records_checked = 0

    try:
        shutil.copy2(snapshot_db_path, restored_db)
        with sqlite3.connect(restored_db) as conn:
            rows = conn.execute(
                "SELECT idx, event_type, payload_json, timestamp_utc, previous_hash, record_hash FROM audit_chain ORDER BY idx"
            ).fetchall()
        expected_prev = AuditChain.GENESIS_HASH
        for idx, et, pj, ts, prev_h, rec_h in rows:
            records_checked += 1
            if prev_h != expected_prev:
                raise ValueError(f"Broken previous_hash linkage at idx={idx}")
            recomputed = AuditChain.compute_hash(idx, et, json.loads(pj), ts, prev_h)
            if recomputed != rec_h:
                raise ValueError(f"Corrupted SHA3-256 record_hash at idx={idx}")
            expected_prev = rec_h
        passed = True
    except Exception as exc:
        passed = False
        error_reason = str(exc)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    severity = "INFO" if passed else "CRITICAL"
    rec = audit_chain.append(
        "monthly_backup_restore_test",
        {
            "result": "PASS" if passed else "FAIL",
            "severity": severity,
            "records_checked": records_checked,
            "error_reason": error_reason,
            "temp_instance_destroyed": not tmp_dir.exists(),
            "timestamp_utc": now,
        },
    )
    return {
        "result": "PASS" if passed else "FAIL",
        "severity": severity,
        "critical_alert_raised": not passed,
        "error_reason": error_reason,
        "temp_instance_destroyed": not tmp_dir.exists(),
        "audit_chain_hash": rec.record_hash,
    }
