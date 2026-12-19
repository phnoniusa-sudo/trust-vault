"""Prompt 6 — Executive Detection Gap HTML & PDF Report (English only)."""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from weasyprint import HTML

from .audit_chain import AuditChain


@dataclass(frozen=True)
class DetectionGapArtifact:
    html_path: Path
    pdf_path: Path
    attestation_sha3: str
    audit_chain_index: int
    audit_chain_hash: str


def _coverage_color(pct: float) -> str:
    if pct >= 90.0:
        return "#16a34a"  # green
    if pct >= 75.0:
        return "#d97706"  # amber/orange
    return "#dc2626"  # red


def generate_detection_gap_report(
    chain_policies: dict[str, dict[str, Any]],
    audit_chain: AuditChain,
    output_dir: Path,
    report_id: str = "detection-gap-executive",
) -> DetectionGapArtifact:
    """Render an English-only HTML & PDF Detection Gap report with SHA3 AuditChain attestation."""
    output_dir.mkdir(parents=True, exist_ok=True)
    generated_at = datetime.now(timezone.utc).isoformat()

    mitre_map = {
        "solana": "T1557 (PQ SIMD-0759 Enforcement)",
        "evm": "T1078 (Authorized Account Policy)",
        "bitcoin": "T1565.001 (Chain Execution Block)",
    }

    rows_data = []
    for chain_name, cfg in sorted(chain_policies.items()):
        rows_data.append(
            {
                "chain": chain_name,
                "status": "ALLOW" if cfg.get("allowed") else "BLOCK",
                "pq_mode": cfg.get("pq_algorithm", "NONE")
                if cfg.get("require_pq_signature")
                else "Classical",
                "mitre_id": mitre_map.get(chain_name, "T1562.001"),
                "coverage_pct": float(cfg.get("mitre_coverage_pct", 80.0)),
            }
        )

    report_payload = {
        "report_id": report_id,
        "language": "en-US",
        "generated_at_utc": generated_at,
        "policies": rows_data,
    }
    canonical = json.dumps(report_payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    report_sha3 = hashlib.sha3_256(canonical).hexdigest()

    chain_rec = audit_chain.append(
        "detection_gap_report_attestation",
        {
            "report_id": report_id,
            "report_sha3": report_sha3,
            "language": "en-US",
            "chain_count": len(rows_data),
        },
    )

    table_rows_html = "\n".join(
        f"""
        <tr>
          <td><strong>{r['chain'].upper()}</strong></td>
          <td><span class="badge {'allow' if r['status'] == 'ALLOW' else 'block'}">{r['status']}</span></td>
          <td>{r['pq_mode']}</td>
          <td><code>{r['mitre_id']}</code></td>
          <td>{r['coverage_pct']:.1f}%</td>
        </tr>
        """
        for r in rows_data
    )

    # Inline color-coded SVG coverage chart
    bars_svg = []
    for i, r in enumerate(rows_data):
        y = 20 + i * 38
        bar_w = int(r["coverage_pct"] * 3.2)
        color = _coverage_color(r["coverage_pct"])
        bars_svg.append(
            f'<text x="0" y="{y + 16}" font-size="12" font-family="sans-serif" fill="#111827">{r["chain"].upper()}</text>'
            f'<rect x="90" y="{y}" width="{bar_w}" height="22" rx="4" fill="{color}"/>'
            f'<text x="{98 + bar_w}" y="{y + 16}" font-size="12" font-family="sans-serif" fill="#374151">{r["coverage_pct"]:.1f}%</text>'
        )
    svg_height = max(80, 30 + len(rows_data) * 38)
    chart_svg = (
        f'<svg width="500" height="{svg_height}" xmlns="http://www.w3.org/2000/svg">'
        + "".join(bars_svg)
        + "</svg>"
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Trust Vault — Executive Detection Gap Report</title>
  <style>
    body {{ font-family: Helvetica, Arial, sans-serif; color: #111827; margin: 32px; }}
    h1 {{ color: #0f172a; border-bottom: 2px solid #0ea5e9; padding-bottom: 8px; }}
    .meta {{ color: #4b5563; font-size: 12px; margin-bottom: 20px; }}
    table {{ width: 100%; border-collapse: collapse; margin: 16px 0 24px 0; }}
    th, td {{ border: 1px solid #d1d5db; padding: 8px 10px; text-align: left; font-size: 13px; }}
    th {{ background: #f1f5f9; }}
    .badge {{ padding: 2px 8px; border-radius: 4px; font-weight: bold; font-size: 11px; }}
    .allow {{ background: #dcfce7; color: #166534; }}
    .block {{ background: #fee2e2; color: #991b1b; }}
    .attestation {{ background: #f8fafc; border: 1px solid #cbd5e1; padding: 14px; border-radius: 6px; font-family: monospace; font-size: 11px; }}
  </style>
</head>
<body>
  <h1>Trust Vault — Executive Detection Gap Report</h1>
  <div class="meta">Report ID: {report_id} | Language: English (en-US) | Generated UTC: {generated_at}</div>

  <h2>1. Chain Policy &amp; MITRE ATT&amp;CK Mapping</h2>
  <table>
    <thead>
      <tr>
        <th>Chain</th>
        <th>Policy</th>
        <th>PQ Mode</th>
        <th>MITRE ATT&amp;CK Technique</th>
        <th>Coverage</th>
      </tr>
    </thead>
    <tbody>
      {table_rows_html}
    </tbody>
  </table>

  <h2>2. Color-Coded Detection Coverage Chart</h2>
  {chart_svg}

  <h2>3. SHA3-256 AuditChain Attestation</h2>
  <div class="attestation">
    <div><strong>Report Payload SHA3-256:</strong> {report_sha3}</div>
    <div><strong>AuditChain Index:</strong> {chain_rec.index}</div>
    <div><strong>AuditChain Record Hash (SHA3-256):</strong> {chain_rec.record_hash}</div>
  </div>
</body>
</html>
"""
    html_path = output_dir / f"{report_id}.html"
    pdf_path = output_dir / f"{report_id}.pdf"
    html_path.write_text(html, encoding="utf-8")
    HTML(string=html).write_pdf(str(pdf_path))

    return DetectionGapArtifact(
        html_path=html_path,
        pdf_path=pdf_path,
        attestation_sha3=report_sha3,
        audit_chain_index=chain_rec.index,
        audit_chain_hash=chain_rec.record_hash,
    )
