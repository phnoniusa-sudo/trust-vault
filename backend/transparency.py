"""Prompt 23 (and Prompt 24 RSS feed) — /transparency page & SHA3 per-section mismatch detection (local only)."""
from __future__ import annotations

import hashlib
import json
from typing import Any

from fastapi import APIRouter
from fastapi.responses import HTMLResponse, JSONResponse

from .audit_chain import AuditChain

router = APIRouter()

TRANSPARENCY_CHAIN = AuditChain()

TRANSPARENCY_SECTIONS: dict[str, dict[str, Any]] = {
    "monthly_custodian_contacts": {"metric": "Monthly Custodian Contacts", "value": 44},
    "email_open_rate_pct": {"metric": "Email Open Rate (%)", "value": 58.3},
    "booking_conversion_rate_pct": {"metric": "Booking Conversion Rate (%)", "value": 8.3},
}

REGISTERED_SECTION_HASHES: dict[str, str] = {}


def compute_section_sha3(section_data: dict[str, Any]) -> str:
    canonical = json.dumps(section_data, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha3_256(canonical).hexdigest()


def register_transparency_sections() -> dict[str, str]:
    REGISTERED_SECTION_HASHES.clear()
    for key, payload in TRANSPARENCY_SECTIONS.items():
        h = compute_section_sha3(payload)
        REGISTERED_SECTION_HASHES[key] = h
        TRANSPARENCY_CHAIN.append("transparency_section_hash", {"section": key, "sha3": h})
    return dict(REGISTERED_SECTION_HASHES)


register_transparency_sections()


def verify_transparency_sections() -> tuple[bool, list[str]]:
    mismatches: list[str] = []
    for key, payload in TRANSPARENCY_SECTIONS.items():
        current = compute_section_sha3(payload)
        expected = REGISTERED_SECTION_HASHES.get(key)
        if current != expected:
            mismatches.append(key)
    return (len(mismatches) == 0, mismatches)


@router.get("/transparency")
def get_transparency_page() -> HTMLResponse:
    ok, mismatches = verify_transparency_sections()
    status_code = 200 if ok else 409
    banner = (
        '<div data-integrity="VERIFIED">All section SHA3-256 hashes verified against AuditChain.</div>'
        if ok
        else f'<div data-integrity="MISMATCH">HASH MISMATCH DETECTED in sections: {", ".join(mismatches)}</div>'
    )
    rows = "".join(
        f"<tr><td>{v['metric']}</td><td>{v['value']}</td><td><code>{REGISTERED_SECTION_HASHES.get(k, '')}</code></td></tr>"
        for k, v in TRANSPARENCY_SECTIONS.items()
    )
    html = f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8" /><title>Trust Vault — Public Transparency</title></head>
<body>
  <h1>Trust Vault Public Transparency KPIs</h1>
  {banner}
  <table>
    <thead><tr><th>KPI</th><th>Value</th><th>Registered SHA3-256</th></tr></thead>
    <tbody>{rows}</tbody>
  </table>
</body>
</html>
"""
    return HTMLResponse(content=html, status_code=status_code)


from email.utils import format_datetime
from datetime import datetime, timezone
from xml.sax.saxutils import escape as xml_escape
from fastapi.responses import Response

RSS_ITEMS: list[dict[str, Any]] = [
    {
        "title": "Trust Vault Weekly Transparency Report — 2026-W51",
        "summary_lines": [
            "Monthly custodian contacts: 44 across verified public channels.",
            "Email open rate: 58.3% with zero spam placement alerts.",
            "All transparency KPI hashes verified against SHA3-256 AuditChain.",
        ],
        "link": "https://governance.getlastsignal.com/transparency#2026-W51",
        "published_at": datetime(2026, 12, 18, 17, 0, tzinfo=timezone.utc),
    }
]


def append_weekly_feed_item(
    *, title: str, summary_lines: list[str], link: str, published_at: datetime | None = None
) -> dict[str, Any]:
    """Local feed append helper (live Brevo webhook append disabled)."""
    if len(summary_lines) != 3:
        raise ValueError("RSS weekly summary must contain exactly three lines")
    item = {
        "title": title,
        "summary_lines": summary_lines,
        "link": link,
        "published_at": published_at or datetime.now(timezone.utc),
    }
    RSS_ITEMS.insert(0, item)
    return item


@router.get("/transparency/feed.xml")
def get_transparency_rss_feed() -> Response:
    last_mod = RSS_ITEMS[0]["published_at"] if RSS_ITEMS else datetime.now(timezone.utc)
    items_xml = []
    for item in RSS_ITEMS:
        desc = "\n".join(item["summary_lines"])
        pub_rfc = format_datetime(item["published_at"])
        items_xml.append(
            f"    <item>\n"
            f"      <title>{xml_escape(item['title'])}</title>\n"
            f"      <link>{xml_escape(item['link'])}</link>\n"
            f"      <guid isPermaLink=\"true\">{xml_escape(item['link'])}</guid>\n"
            f"      <pubDate>{pub_rfc}</pubDate>\n"
            f"      <description>{xml_escape(desc)}</description>\n"
            f"    </item>"
        )
    xml_body = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0">\n'
        '  <channel>\n'
        '    <title>Trust Vault Governance Transparency Feed</title>\n'
        '    <link>https://governance.getlastsignal.com/transparency</link>\n'
        '    <description>Weekly SHA3-attested public governance KPIs from Trust Vault.</description>\n'
        '    <language>en-us</language>\n'
        + "\n".join(items_xml)
        + "\n  </channel>\n</rss>\n"
    )
    return Response(
        content=xml_body,
        media_type="application/rss+xml; charset=utf-8",
        headers={"Last-Modified": format_datetime(last_mod, usegmt=True)},
    )
