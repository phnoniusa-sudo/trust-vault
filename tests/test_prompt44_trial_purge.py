"""Prompt 44 acceptance tests — daily sandbox trial purge & append-only purge_log."""
import sqlite3
from datetime import datetime, timedelta, timezone
import pytest

from backend.cron_orchestrator import run_daily_sandbox_purge_cron
from backend.trial_purge import init_trial_purge_schema


def test_daily_purge_deletes_expired_sandbox_keeps_production_and_writes_append_only_purge_log(tmp_path):
    db = tmp_path / "sandbox_purge_test.db"
    init_trial_purge_schema(db)

    now = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)
    expired_ts = (now - timedelta(days=9)).isoformat()
    fresh_ts = (now - timedelta(days=2)).isoformat()

    with sqlite3.connect(db) as conn:
        conn.execute("INSERT INTO trial_keys VALUES ('tk-exp', 'sandbox', 'secret_sbx', ?)", (expired_ts,))
        conn.execute("INSERT INTO trial_keys VALUES ('tk-fresh', 'sandbox', 'fresh_sbx', ?)", (fresh_ts,))
        conn.execute("INSERT INTO trial_keys VALUES ('tk-prod', 'production', 'prod_key', ?)", (expired_ts,))
        conn.execute("INSERT INTO policy_records VALUES ('pr-exp', 'sandbox', '{}', ?)", (expired_ts,))
        conn.execute("INSERT INTO sandbox_audit_entries VALUES ('ae-exp', 'sandbox', 'abc', ?)", (expired_ts,))

    res = run_daily_sandbox_purge_cron(db, now_utc=now)
    assert res["deleted_row_count"] == 3
    assert len(res["deleted_set_sha3"]) == 64
    assert res["production_records_touched"] == 0

    with sqlite3.connect(db) as conn:
        remaining_keys = [r[0] for r in conn.execute("SELECT id FROM trial_keys ORDER BY id").fetchall()]
        assert remaining_keys == ["tk-fresh", "tk-prod"]

        log_rows = conn.execute("SELECT deleted_row_count, deleted_set_sha3 FROM purge_log").fetchall()
        assert len(log_rows) == 1
        assert log_rows[0] == (3, res["deleted_set_sha3"])

        # Append-only trigger blocks UPDATE/DELETE on purge_log
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute("DELETE FROM purge_log")
