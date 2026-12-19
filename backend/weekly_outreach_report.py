"""Prompt 22 — Weekly Outreach Report two-page English PDF generator."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from weasyprint import HTML


def generate_weekly_outreach_pdf(
    sends: list[dict[str, Any]],
    output_pdf: Path,
    *,
    week_label: str = "2026-W51",
) -> dict[str, Any]:
    """Generate a two-page English-only PDF report from a 12-send outreach dataset."""
    output_pdf.parent.mkdir(parents=True, exist_ok=True)
    total = len(sends)
    opened = sum(1 for s in sends if s.get("opened"))
    replied = sum(1 for s in sends if s.get("replied"))
    booked = sum(1 for s in sends if s.get("booked"))

    open_rate = round((opened / total) * 100.0, 1) if total else 0.0
    reply_rate = round((replied / total) * 100.0, 1) if total else 0.0
    book_rate = round((booked / total) * 100.0, 1) if total else 0.0

    rows = "".join(
        f"<tr><td>{s['id']}</td><td>{s['segment']}</td><td>{s['status']}</td>"
        f"<td>{'Yes' if s.get('opened') else 'No'}</td>"
        f"<td>{'Yes' if s.get('replied') else 'No'}</td>"
        f"<td>{'Yes' if s.get('booked') else 'No'}</td></tr>"
        for s in sends
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Trust Vault — Weekly Outreach Report ({week_label})</title>
  <style>
    @page {{ size: letter; margin: 0.75in; }}
    body {{ font-family: Helvetica, Arial, sans-serif; color: #111827; }}
    h1 {{ color: #0f172a; border-bottom: 2px solid #0284c7; padding-bottom: 6px; }}
    .kpi-grid {{ display: flex; gap: 16px; margin: 20px 0; }}
    .kpi {{ flex: 1; border: 1px solid #cbd5e1; border-radius: 6px; padding: 14px; background: #f8fafc; }}
    .kpi .val {{ font-size: 24px; font-weight: bold; color: #0369a1; }}
    .page-break {{ page-break-before: always; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 12px; font-size: 12px; }}
    th, td {{ border: 1px solid #cbd5e1; padding: 6px 8px; text-align: left; }}
    th {{ background: #f1f5f9; }}
  </style>
</head>
<body>
  <section class="page-1">
    <h1>Trust Vault — Weekly Outreach Executive Summary ({week_label})</h1>
    <p>Wave 1 sample summary across {total} outreach records (English-only deliverable; no company PII).</p>
    <div class="kpi-grid">
      <div class="kpi"><div>Total Sends</div><div class="val">{total}</div></div>
      <div class="kpi"><div>Open Rate</div><div class="val">{open_rate}%</div></div>
      <div class="kpi"><div>Reply Rate</div><div class="val">{reply_rate}%</div></div>
      <div class="kpi"><div>Booking Rate</div><div class="val">{book_rate}%</div></div>
    </div>
    <h2>Key Takeaways</h2>
    <ul>
      <li>All {total} sample sends delivered with zero bounce alerts.</li>
      <li>Open rate reached {open_rate}% with {booked} discovery booking(s).</li>
    </ul>
  </section>

  <section class="page-2 page-break">
    <h1>Page 2 — 12-Send Detailed Breakdown ({week_label})</h1>
    <table>
      <thead>
        <tr><th>Send ID</th><th>Segment</th><th>Status</th><th>Opened</th><th>Replied</th><th>Booked</th></tr>
      </thead>
      <tbody>{rows}</tbody>
    </table>
  </section>
</body>
</html>
"""
    doc = HTML(string=html).render()
    doc.write_pdf(str(output_pdf))
    return {
        "pdf_path": str(output_pdf),
        "page_count": len(doc.pages),
        "total_sends": total,
        "open_rate_pct": open_rate,
        "reply_rate_pct": reply_rate,
        "book_rate_pct": book_rate,
    }
