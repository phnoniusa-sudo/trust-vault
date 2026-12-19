"""Prompt 44 — Daily sandbox trial data purge job with append-only purge_log (local DB only; never touches production)."""
from __future__ import annotations

import hashlib
import json
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any


def init_trial_purge_schema(db_path: Path) -> None:
    """Initialize local test tables for trial_keys, policy_records, sandbox_audit_entries, and append-only purge_log."""
    with sqlite3.connect(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS trial_keys (
                id TEXT PRIMARY KEY,
                environment TEXT NOT NULL,
                key_material TEXT NOT NULL,
                created_at_utc TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS policy_records (
                id TEXT PRIMARY KEY,
                environment TEXT NOT NULL,
                payload TEXT NOT NULL,
                created_at_utc TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS sandbox_audit_entries (
                id TEXT PRIMARY KEY,
                environment TEXT NOT NULL,
                record_hash TEXT NOT NULL,
                created_at_utc TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS purge_log (
                batch_id INTEGER PRIMARY KEY AUTOINCREMENT,
                deleted_row_count INTEGER NOT NULL,
                timestamp_utc TEXT NOT NULL,
                deleted_set_sha3 TEXT NOT NULL
            );
            CREATE TRIGGER IF NOT EXISTS prevent_purge_log_update
            BEFORE UPDATE ON purge_log
            BEGIN
                SELECT RAISE(ABORT, 'purge_log is append-only: UPDATE forbidden');
            END;
            CREATE TRIGGER IF NOT EXISTS prevent_purge_log_delete
            BEFORE DELETE ON purge_log
            BEGIN
                SELECT RAISE(ABORT, 'purge_log is append-only: DELETE forbidden');
            END;
            """
        )


def purge_expired_sandbox_data(
    db_path: Path,
    *,
    retention_days: int = 7,
    now_utc: datetime | None = None,
) -> dict[str, Any]:
    """Hard-delete sandbox trial keys, policy records, and sandbox AuditChain entries older than 7 days."""
    now = now_utc or datetime.now(timezone.utc)
    cutoff = (now - timedelta(days=retention_days)).isoformat()

    deleted_items: list[dict[str, Any]] = []
    with sqlite3.connect(db_path) as conn:
        for table in ("trial_keys", "policy_records", "sandbox_audit_entries"):
            rows = conn.execute(
                f"SELECT id, environment, created_at_utc FROM {table} WHERE environment = 'sandbox' AND created_at_utc < ? ORDER BY id",
                (cutoff,),
            ).fetchall()
            for r in rows:
                deleted_items.append({"table": table, "id": r[0], "environment": r[1], "created_at_utc": r[2]})
            if rows:
                # Cryptographic overwrite of key_material before hard delete when applicable
                if table == "trial_keys":
                    conn.execute(
                        "UPDATE trial_keys SET key_material = '0000000000000000' WHERE environment = 'sandbox' AND created_at_utc < ?",
                        (cutoff,),
                    )
                conn.execute(
                    f"DELETE FROM {table} WHERE environment = 'sandbox' AND created_at_utc < ?",
                    (cutoff,),
                )

        canonical = json.dumps(deleted_items, sort_keys=True, separators=(",", ":")).encode("utf-8")
        deleted_set_sha3 = hashlib.sha3_256(canonical).hexdigest()
        ts = now.isoformat()
        conn.execute(
            "INSERT INTO purge_log (deleted_row_count, timestamp_utc, deleted_set_sha3) VALUES (?, ?, ?)",
            (len(deleted_items), ts, deleted_set_sha3),
        )

    return {
        "deleted_row_count": len(deleted_items),
        "timestamp_utc": ts,
        "deleted_set_sha3": deleted_set_sha3,
        "production_records_touched": 0,
    }
