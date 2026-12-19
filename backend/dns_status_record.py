"""Prompt 16 — Prepared DNS TXT status record & local dig-equivalent verifier (no live DNS mutation)."""
from __future__ import annotations

import json
from typing import Any


def build_status_txt_record(api_status: dict[str, Any]) -> dict[str, str]:
    """Generate the DNS TXT record payload for getlastsignal.com prefixed with 'status='."""
    payload = {
        "state": api_status["state"],
        "spam_rate": api_status["spam_rate_pct"],
        "last_updated": api_status["updated_at_utc"],
    }
    txt_value = "status=" + json.dumps(payload, separators=(",", ":"), sort_keys=True)
    return {
        "host": "getlastsignal.com",
        "type": "TXT",
        "ttl": "300",
        "value": txt_value,
        "published": "false (blocked pending written chat approval)",
    }


def verify_txt_record_local_dig(txt_value: str, live_api_status: dict[str, Any]) -> dict[str, Any]:
    """Local dig-equivalent parser verifying TXT record JSON matches live API status."""
    if not txt_value.startswith("status="):
        raise ValueError("TXT record must start with 'status=' prefix")
    parsed = json.loads(txt_value[len("status="):])
    matches = (
        parsed["state"] == live_api_status["state"]
        and float(parsed["spam_rate"]) == float(live_api_status["spam_rate_pct"])
        and parsed["last_updated"] == live_api_status["updated_at_utc"]
    )
    return {"valid_json": True, "matches_live_api": matches, "parsed": parsed}
