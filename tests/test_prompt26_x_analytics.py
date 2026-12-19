"""Prompt 26 acceptance tests — x_transparency_analytics.py two-week sample."""
from backend.x_transparency_analytics import aggregate_x_transparency_analytics


def test_two_week_sample_populates_x_analytics_and_joins_utm_sessions():
    posts = [
        {"week": "2026-W50", "post_id": "x1", "impressions": 4200, "engagements": 210, "link_clicks": 84},
        {"week": "2026-W51", "post_id": "x2", "impressions": 5100, "engagements": 280, "link_clicks": 112},
    ]
    sessions = [
        {"week": "2026-W50", "utm_campaign": "x-transparency", "sessions": 68},
        {"week": "2026-W51", "utm_campaign": "x-transparency", "sessions": 95},
        {"week": "2026-W51", "utm_campaign": "other", "sessions": 500},
    ]
    rows = aggregate_x_transparency_analytics(posts, sessions)
    assert len(rows) == 2
    assert rows[0]["impressions"] == 4200
    assert rows[0]["engagements"] == 210
    assert rows[0]["link_clicks"] == 84
    assert rows[0]["compliance_sessions"] == 68
    assert rows[1]["compliance_sessions"] == 95
