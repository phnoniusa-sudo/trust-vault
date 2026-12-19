"""Prompt 37 acceptance tests — Swagger /docs, /redoc, and OpenAPI snapshot drift detection."""
import json
from pathlib import Path
from fastapi.testclient import TestClient

from backend.main import app
from backend.schema_check import export_openapi_snapshot, verify_openapi_snapshot

client = TestClient(app)


def test_swagger_docs_redoc_and_openapi_snapshot_drift_detection(tmp_path):
    assert client.get("/docs").status_code == 200
    assert client.get("/redoc").status_code == 200

    schema = client.get("/openapi.json").json()
    for path in ["/v1/wallet/policy", "/v1/wallet/policy/chains", "/v1/compliance/status", "/transparency", "/transparency/feed.xml", "/v1/auth/signup"]:
        assert path in schema["paths"]

    # Committed openapi.json matches live schema
    repo_snap = Path(__file__).resolve().parents[1] / "openapi.json"
    assert verify_openapi_snapshot(repo_snap) is True

    # Modified snapshot fails CI schema check
    drifted = tmp_path / "drifted_openapi.json"
    export_openapi_snapshot(drifted)
    data = json.loads(drifted.read_text(encoding="utf-8"))
    data["info"]["version"] = "9.9.9-drifted"
    drifted.write_text(json.dumps(data), encoding="utf-8")
    assert verify_openapi_snapshot(drifted) is False
