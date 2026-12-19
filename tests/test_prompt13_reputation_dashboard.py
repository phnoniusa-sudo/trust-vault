"""Prompt 13 acceptance tests — 7-panel domain reputation dashboard."""
from backend.domain_reputation import render_reputation_dashboard, spam_color


def test_four_week_declining_reputation_dashboard_renders_seven_panels_and_colors(tmp_path):
    weeks = [
        {"week": "W1", "spam_rate_pct": 2.1, "open_rate_pct": 48.0, "click_rate_pct": 12.0, "bounce_rate_pct": 0.5, "quarantined_count": 0, "reputation_score": 94},
        {"week": "W2", "spam_rate_pct": 4.8, "open_rate_pct": 44.0, "click_rate_pct": 10.5, "bounce_rate_pct": 1.1, "quarantined_count": 1, "reputation_score": 86},
        {"week": "W3", "spam_rate_pct": 7.5, "open_rate_pct": 39.0, "click_rate_pct": 8.0, "bounce_rate_pct": 2.0, "quarantined_count": 3, "reputation_score": 74},
        {"week": "W4", "spam_rate_pct": 12.4, "open_rate_pct": 31.0, "click_rate_pct": 5.2, "bounce_rate_pct": 3.5, "quarantined_count": 7, "reputation_score": 62},
    ]
    ab = {
        "Version A": {"open_rate_pct": 45.0, "click_rate_pct": 11.0, "spam_rate_pct": 3.0},
        "Version B": {"open_rate_pct": 33.0, "click_rate_pct": 6.0, "spam_rate_pct": 9.0},
    }
    out = tmp_path / "reputation_dashboard.html"
    res = render_reputation_dashboard(weeks, ab, out)

    assert res["panel_count"] == 7
    assert res["trend"] == "declining"
    assert spam_color(2.1) == "#16a34a"   # green <5%
    assert spam_color(7.5) == "#ea580c"   # orange 5-10%
    assert spam_color(12.4) == "#dc2626"  # red >10%

    html = out.read_text(encoding="utf-8")
    assert "DECLINING" in html
    assert html.count('class="panel"') == 7
    assert "#16a34a" in html and "#ea580c" in html and "#dc2626" in html
