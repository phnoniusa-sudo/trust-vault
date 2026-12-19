"""Prompt 5 — Append-only SHA3-256 AuditChain with tamper detection alerts."""
from __future__ import annotations

import hashlib
import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable


class AuditChainTamperAlert(RuntimeError):
    """Raised when SHA3-256 hash-chain verification detects record modification."""

    def __init__(self, index: int, expected_hash: str, actual_hash: str, reason: str) -> None:
        self.index = index
        self.expected_hash = expected_hash
        self.actual_hash = actual_hash
        self.reason = reason
        super().__init__(
            f"AUDIT_CHAIN_TAMPER_ALERT at index={index}: {reason} "
            f"(expected={expected_hash[:16]}..., actual={actual_hash[:16]}...)"
        )


@dataclass(frozen=True)
class AuditChainRecord:
    index: int
    event_type: str
    payload: dict[str, Any]
    timestamp_utc: str
    previous_hash: str
    record_hash: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "index": self.index,
            "event_type": self.event_type,
            "payload": self.payload,
            "timestamp_utc": self.timestamp_utc,
            "previous_hash": self.previous_hash,
            "record_hash": self.record_hash,
        }


class AuditChain:
    GENESIS_HASH = "0" * 64

    def __init__(
        self,
        db_path: str | Path | None = None,
        alert_handler: Callable[[AuditChainTamperAlert], None] | None = None,
    ) -> None:
        self._records: list[dict[str, Any]] = []
        self._alert_handler = alert_handler
        self._db_path = Path(db_path) if db_path else None
        if self._db_path:
            self._init_sqlite(self._db_path)

    def _init_sqlite(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS audit_chain (
                    idx INTEGER PRIMARY KEY,
                    event_type TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    timestamp_utc TEXT NOT NULL,
                    previous_hash TEXT NOT NULL,
                    record_hash TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TRIGGER IF NOT EXISTS prevent_audit_update
                BEFORE UPDATE ON audit_chain
                BEGIN
                    SELECT RAISE(ABORT, 'AuditChain is append-only: UPDATE forbidden');
                END;
                """
            )
            conn.execute(
                """
                CREATE TRIGGER IF NOT EXISTS prevent_audit_delete
                BEFORE DELETE ON audit_chain
                BEGIN
                    SELECT RAISE(ABORT, 'AuditChain is append-only: DELETE forbidden');
                END;
                """
            )

    @staticmethod
    def compute_hash(
        index: int,
        event_type: str,
        payload: dict[str, Any],
        timestamp_utc: str,
        previous_hash: str,
    ) -> str:
        body = {
            "index": index,
            "event_type": event_type,
            "payload": payload,
            "timestamp_utc": timestamp_utc,
            "previous_hash": previous_hash,
        }
        canonical = json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")
        return hashlib.sha3_256(canonical).hexdigest()

    def append(self, event_type: str, payload: dict[str, Any]) -> AuditChainRecord:
        idx = len(self._records)
        prev_hash = self._records[-1]["record_hash"] if self._records else self.GENESIS_HASH
        ts = datetime.now(timezone.utc).isoformat()
        rec_hash = self.compute_hash(idx, event_type, payload, ts, prev_hash)
        rec_dict = {
            "index": idx,
            "event_type": event_type,
            "payload": payload,
            "timestamp_utc": ts,
            "previous_hash": prev_hash,
            "record_hash": rec_hash,
        }
        self._records.append(rec_dict)
        if self._db_path:
            with sqlite3.connect(self._db_path) as conn:
                conn.execute(
                    """
                    INSERT INTO audit_chain (idx, event_type, payload_json, timestamp_utc, previous_hash, record_hash)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (idx, event_type, json.dumps(payload, sort_keys=True), ts, prev_hash, rec_hash),
                )
        return AuditChainRecord(**rec_dict)

    @property
    def records(self) -> list[dict[str, Any]]:
        return self._records

    @property
    def head_hash(self) -> str:
        return self._records[-1]["record_hash"] if self._records else self.GENESIS_HASH

    def verify(self) -> bool:
        expected_prev = self.GENESIS_HASH
        for i, rec in enumerate(self._records):
            if rec["previous_hash"] != expected_prev:
                alert = AuditChainTamperAlert(
                    i, expected_prev, rec["previous_hash"], "previous_hash linkage broken"
                )
                if self._alert_handler:
                    self._alert_handler(alert)
                raise alert
            recomputed = self.compute_hash(
                rec["index"],
                rec["event_type"],
                rec["payload"],
                rec["timestamp_utc"],
                rec["previous_hash"],
            )
            if recomputed != rec["record_hash"]:
                alert = AuditChainTamperAlert(
                    i, recomputed, rec["record_hash"], "SHA3-256 record hash mismatch"
                )
                if self._alert_handler:
                    self._alert_handler(alert)
                raise alert
            expected_prev = rec["record_hash"]
        return True
