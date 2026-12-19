"""Prompt 27 acceptance tests — linkedin_analytics.py with 3 UTM posts joined beside X."""
from backend.linkedin_analytics import build_cross_platform_funnel


def test_three_linkedin_sample_posts_render_conversion_rates_beside_x():
    li_posts = [
        {"utm_campaign": "li-governance", "impressions": 3000, "clicks": 100, "conversions": 12},
        {"utm_campaign": "li-swagger", "impressions": 2200, "clicks": 80, "conversions": 8},
        {"utm_campaign": "li-diff", "impressions": 2800, "clicks": 120, "conversions": 16},
    ]
    x_rows = [
        {"week": "2026-W50", "link_clicks": 100, "conversions": 6},
        {"week": "2026-W51", "link_clicks": 100, "conversions": 6},
    ]
    funnel = build_cross_platform_funnel(li_posts, x_rows)
    assert len(funnel["linkedin_posts"]) == 3
    assert funnel["funnel_comparison"]["linkedin"]["conversion_rate_pct"] == 12.0
    assert funnel["funnel_comparison"]["x"]["conversion_rate_pct"] == 6.0
