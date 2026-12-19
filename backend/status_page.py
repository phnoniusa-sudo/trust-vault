"""Prompt 15 — Public Compliance Status Page (local only for compliance.getlastsignal.com; not deployed)."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter()

COMPLIANCE_STATE: dict[str, Any] = {
    "spam_rate_pct": 2.4,
    "reputation_score": 92.0,
    "under_review": False,
    "updated_at_utc": datetime.now(timezone.utc).isoformat(),
}


def compute_status_label(spam_rate_pct: float, reputation_score: float, under_review: bool = False) -> str:
    if under_review or reputation_score < 50.0:
        return "Domain Under Review"
    if reputation_score < 70.0 or spam_rate_pct > 10.0:
        return "Paused for Reputation"
    return "Sending Active"


@router.get("/v1/compliance/status")
def get_compliance_status() -> dict[str, Any]:
    state = compute_status_label(
        COMPLIANCE_STATE["spam_rate_pct"],
        COMPLIANCE_STATE["reputation_score"],
        COMPLIANCE_STATE["under_review"],
    )
    return {
        "domain": "compliance.getlastsignal.com",
        "state": state,
        "spam_rate_pct": COMPLIANCE_STATE["spam_rate_pct"],
        "reputation_score": COMPLIANCE_STATE["reputation_score"],
        "updated_at_utc": COMPLIANCE_STATE["updated_at_utc"],
        "licensed_third_party_vendors": [
            {"name": "MoonPay", "role": "Fiat-to-crypto on-ramp & KYC", "status": "Licensed Third-Party Vendor"}
        ],
    }


@router.get("/compliance/status", response_class=HTMLResponse)
def render_public_status_page() -> str:
    data = get_compliance_status()
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Trust Vault Compliance Status — compliance.getlastsignal.com</title>
  <style>
    body {{ font-family: Helvetica, Arial, sans-serif; max-width: 720px; margin: 40px auto; color: #0f172a; }}
    .card {{ border: 1px solid #cbd5e1; border-radius: 10px; padding: 24px; background: #fff; }}
    .state {{ font-size: 22px; font-weight: bold; margin: 12px 0; }}
  </style>
</head>
<body>
  <div class="card">
    <h1>Trust Vault Compliance Status</h1>
    <div class="state" data-status="{data['state']}">{data['state']}</div>
    <p>Live Spam Rate: <strong>{data['spam_rate_pct']}%</strong></p>
    <p>Reputation Score: <strong>{data['reputation_score']}/100</strong></p>
    <p>Last Updated (UTC): {data['updated_at_utc']}</p>
    <hr />
    <h3>Licensed Third-Party Vendors</h3>
    <ul>
      <li><strong>MoonPay</strong> — Licensed third-party vendor (Fiat on-ramp, KYC &amp; card payment)</li>
    </ul>
  </div>
</body>
</html>
"""
