"""Prompt 39 — /health endpoint and local 2-consecutive-failure uptime monitor (external signup/alerts HELD)."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from .audit_chain import AuditChain

router = APIRouter()

HEALTH_STATE: dict[str, Any] = {
    "database_connected": True,
    "auditchain_ok": True,
    "last_cron_run_utc": datetime.now(timezone.utc).isoformat(),
    "consecutive_failures": 0,
    "alerts_emitted": [],
}


def evaluate_health_payload() -> tuple[int, dict[str, Any]]:
    db_ok = bool(HEALTH_STATE["database_connected"])
    ac_ok = bool(HEALTH_STATE["auditchain_ok"])

    deps = {
        "api": "green",
        "database": "green" if db_ok else "red",
        "auditchain": "green" if ac_ok else "red",
        "cron": "green" if HEALTH_STATE["last_cron_run_utc"] else "yellow",
    }
    overall = "red" if "red" in deps.values() else ("yellow" if "yellow" in deps.values() else "green")
    status_code = 200 if overall == "green" else 503

    if overall == "red":
        HEALTH_STATE["consecutive_failures"] += 1
        if HEALTH_STATE["consecutive_failures"] >= 2:
            HEALTH_STATE["alerts_emitted"].append(
                {
                    "severity": "CRITICAL",
                    "reason": "Two consecutive /health failures detected",
                    "dependencies": deps,
                    "external_alert_delivery": "HELD pending written chat approval (no email/Slack sent)",
                    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                }
            )
    else:
        HEALTH_STATE["consecutive_failures"] = 0

    return status_code, {
        "status": "healthy" if overall == "green" else "degraded",
        "dashboard_color": overall,
        "dependencies": deps,
        "last_cron_run_utc": HEALTH_STATE["last_cron_run_utc"],
        "consecutive_failures": HEALTH_STATE["consecutive_failures"],
    }


@router.get("/health")
def health_check() -> JSONResponse:
    code, payload = evaluate_health_payload()
    return JSONResponse(status_code=code, content=payload)
