"""Prompt 37 — OpenAPI snapshot verification failing CI when live FastAPI schema drifts from openapi.json."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from backend.main import app


def verify_openapi_snapshot(snapshot_path: Path) -> bool:
    if not snapshot_path.exists():
        return False
    committed = json.loads(snapshot_path.read_text(encoding="utf-8"))
    live = app.openapi()
    return committed == live


def export_openapi_snapshot(snapshot_path: Path) -> dict:
    live = app.openapi()
    snapshot_path.write_text(json.dumps(live, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return live


def main() -> int:
    snap = Path(__file__).resolve().parents[1] / "openapi.json"
    if not verify_openapi_snapshot(snap):
        print("SCHEMA_CHECK FAILED: live FastAPI OpenAPI schema differs from committed openapi.json")
        return 1
    print("SCHEMA_CHECK PASSED: openapi.json matches live FastAPI schema")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
