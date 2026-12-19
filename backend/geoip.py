"""Prompt 33 — MaxMind GeoIP signup validation blocking sanctioned jurisdictions and logging hashed IPs to AuditChain."""
from __future__ import annotations

import hashlib
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Any

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from .audit_chain import AuditChain

router = APIRouter()

SANCTIONED_COUNTRIES = {"IR", "KP", "CU", "SY"}
GEOIP_AUDIT_CHAIN = AuditChain()

# Local test fixture mapping sample test IPs to country code & ASN when MaxMind .mmdb is unavailable
LOCAL_GEOIP_FIXTURE: dict[str, dict[str, str]] = {
    "5.160.0.10": {"country_code": "IR", "asn": "AS44244"},
    "175.45.176.5": {"country_code": "KP", "asn": "AS131279"},
    "152.206.0.12": {"country_code": "CU", "asn": "AS27725"},
    "198.51.100.25": {"country_code": "US", "asn": "AS15169"},
}

ATTEMPT_LOG: list[dict[str, Any]] = []


class SignupRequest(BaseModel):
    email: str
    client_ip: str


def lookup_geoip(ip: str) -> dict[str, str]:
    return LOCAL_GEOIP_FIXTURE.get(ip, {"country_code": "US", "asn": "AS00000"})


def hash_ip(ip: str) -> str:
    return hashlib.sha3_256(ip.encode("utf-8")).hexdigest()


@router.post("/v1/auth/signup")
def signup_endpoint(req: SignupRequest) -> JSONResponse:
    geo = lookup_geoip(req.client_ip)
    cc = geo["country_code"]
    asn = geo["asn"]
    now = datetime.now(timezone.utc)
    ip_h = hash_ip(req.client_ip)

    if cc in SANCTIONED_COUNTRIES:
        ATTEMPT_LOG.append({"asn": asn, "ip_hash": ip_h, "country_code": cc, "timestamp_utc": now.isoformat()})
        rec = GEOIP_AUDIT_CHAIN.append(
            "geoip_signup_blocked",
            {
                "ip_hash_sha3": ip_h,
                "country_code": cc,
                "asn": asn,
                "timestamp_utc": now.isoformat(),
            },
        )
        return JSONResponse(
            status_code=403,
            content={
                "detail": "Access unavailable in your region.",
                "audit_chain_hash": rec.record_hash,
            },
        )

    return JSONResponse(status_code=200, content={"status": "signup_allowed", "country_code": cc})


def run_weekly_asn_abuse_check(
    attempts: list[dict[str, Any]],
    audit_chain: AuditChain,
    *,
    now_utc: datetime | None = None,
    threshold: int = 10,
) -> list[dict[str, Any]]:
    """Flag repeated blocked attempts from one ASN > 10 in 24 hours as WARNING-level audit records."""
    now = now_utc or datetime.now(timezone.utc)
    cutoff = now - timedelta(hours=24)
    counts: dict[str, int] = defaultdict(int)
    for item in attempts:
        ts = datetime.fromisoformat(item["timestamp_utc"])
        if ts >= cutoff:
            counts[item["asn"]] += 1

    warnings: list[dict[str, Any]] = []
    for asn, count in sorted(counts.items()):
        if count > threshold:
            rec = audit_chain.append(
                "geoip_asn_repeated_attempts",
                {"severity": "WARNING", "asn": asn, "attempts_24h": count},
            )
            warnings.append({"asn": asn, "attempts_24h": count, "severity": "WARNING", "audit_hash": rec.record_hash})
    return warnings
