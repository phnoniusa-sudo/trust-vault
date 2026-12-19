"""Prompt 13 — Seven-panel Domain Reputation Dashboard generator."""
from __future__ import annotations

from pathlib import Path
from typing import Any


def spam_color(spam_rate_pct: float) -> str:
    if spam_rate_pct < 5.0:
        return "#16a34a"  # green
    if spam_rate_pct <= 10.0:
        return "#ea580c"  # orange
    return "#dc2626"  # red


def detect_reputation_trend(weeks: list[dict[str, Any]]) -> str:
    scores = [float(w["reputation_score"]) for w in weeks]
    if len(scores) >= 2 and all(scores[i] > scores[i + 1] for i in range(len(scores) - 1)):
        return "declining"
    if len(scores) >= 2 and all(scores[i] < scores[i + 1] for i in range(len(scores) - 1)):
        return "improving"
    return "mixed"


def render_reputation_dashboard(
    weeks: list[dict[str, Any]],
    ab_comparison: dict[str, dict[str, float]],
    output_path: Path,
) -> dict[str, Any]:
    """Render 7-panel HTML dashboard for domain reputation metrics."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    trend = detect_reputation_trend(weeks)
    latest = weeks[-1]

    spam_rows = "".join(
        f'<tr><td>{w["week"]}</td><td style="color:{spam_color(w["spam_rate_pct"])};font-weight:bold">{w["spam_rate_pct"]:.1f}%</td></tr>'
        for w in weeks
    )
    rep_rows = "".join(
        f'<tr><td>{w["week"]}</td><td>{w["reputation_score"]}/100</td></tr>'
        for w in weeks
    )
    ab_rows = "".join(
        f'<tr><td>{ver}</td><td>{m["open_rate_pct"]:.1f}%</td><td>{m["click_rate_pct"]:.1f}%</td><td>{m["spam_rate_pct"]:.1f}%</td></tr>'
        for ver, m in ab_comparison.items()
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Trust Vault — Domain Reputation Dashboard</title>
  <style>
    body {{ font-family: Helvetica, Arial, sans-serif; margin: 24px; background: #f8fafc; color: #0f172a; }}
    .grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }}
    .panel {{ background: #fff; border: 1px solid #cbd5e1; border-radius: 8px; padding: 16px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
    th, td {{ border-bottom: 1px solid #e2e8f0; padding: 6px; text-align: left; }}
  </style>
</head>
<body>
  <h1>Domain Reputation Dashboard (Trend: {trend.upper()})</h1>
  <div class="grid">
    <section class="panel" data-panel="1-spam-rate-trend">
      <h2>1. Weekly Spam Rate Trend</h2>
      <table><tr><th>Week</th><th>Spam Rate</th></tr>{spam_rows}</table>
    </section>
    <section class="panel" data-panel="2-open-rate">
      <h2>2. Open Rate</h2>
      <p>{latest["open_rate_pct"]:.1f}%</p>
    </section>
    <section class="panel" data-panel="3-click-rate">
      <h2>3. Click Rate</h2>
      <p>{latest["click_rate_pct"]:.1f}%</p>
    </section>
    <section class="panel" data-panel="4-bounce-rate">
      <h2>4. Bounce Rate</h2>
      <p>{latest["bounce_rate_pct"]:.1f}%</p>
    </section>
    <section class="panel" data-panel="5-quarantined-count">
      <h2>5. Quarantined Count</h2>
      <p>{latest["quarantined_count"]}</p>
    </section>
    <section class="panel" data-panel="6-reputation-score">
      <h2>6. Reputation Score (0–100)</h2>
      <table><tr><th>Week</th><th>Score</th></tr>{rep_rows}</table>
    </section>
    <section class="panel" data-panel="7-ab-comparison">
      <h2>7. A vs B Version Comparison</h2>
      <table><tr><th>Version</th><th>Open</th><th>Click</th><th>Spam</th></tr>{ab_rows}</table>
    </section>
  </div>
</body>
</html>
"""
    output_path.write_text(html, encoding="utf-8")
    return {
        "output_path": str(output_path),
        "panel_count": 7,
        "trend": trend,
        "latest_spam_color": spam_color(latest["spam_rate_pct"]),
    }
