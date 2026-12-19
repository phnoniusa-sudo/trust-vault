from pathlib import Path
"""Prompt 43 acceptance tests — Alembic rollback & re-apply preserves identical AuditChain hashes."""
import json
import sqlite3
from alembic import command
from alembic.config import Config

from backend.audit_chain import AuditChain


def _read_hashes(db_path):
    with sqlite3.connect(db_path) as conn:
        rows = conn.execute(
            "SELECT idx, event_type, payload_json, timestamp_utc, previous_hash, record_hash FROM audit_chain ORDER BY idx"
        ).fetchall()
    rebuilt = []
    for idx, et, pj, ts, prev_h, rec_h in rows:
        recomputed = AuditChain.compute_hash(idx, et, json.loads(pj), ts, prev_h)
        assert recomputed == rec_h
        rebuilt.append(rec_h)
    return rebuilt


def test_alembic_rollback_and_reapply_produces_hash_identical_auditchain(tmp_path):
    db_file = tmp_path / "migration_test.db"
    cfg = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    cfg.set_main_option("sqlalchemy.url", f"sqlite:///{db_file}")

    # Apply all migrations
    command.upgrade(cfg, "head")

    # Insert AuditChain records
    chain = AuditChain(db_path=db_file)
    chain.append("key_derivation", {"chain": "solana"})
    chain.append("policy_decision", {"chain": "bitcoin", "decision": "BLOCK"})
    hashes_before = _read_hashes(db_file)
    assert len(hashes_before) == 2

    # Roll back 1 migration (0002 -> 0001) and re-apply (0001 -> head)
    command.downgrade(cfg, "-1")
    hashes_after_rollback = _read_hashes(db_file)
    assert hashes_after_rollback == hashes_before

    command.upgrade(cfg, "head")
    hashes_after_reapply = _read_hashes(db_file)
    assert hashes_after_reapply == hashes_before
