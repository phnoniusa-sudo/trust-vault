"""Prompt 27 — LinkedIn analytics (li-governance, li-swagger, li-diff) joined beside X funnel columns."""
from __future__ import annotations

from typing import Any

ALLOWED_LI_UTMS = {"li-governance", "li-swagger", "li-diff"}


def build_cross_platform_funnel(
    linkedin_posts: list[dict[str, Any]],
    x_rows: list[dict[str, Any]],
) -> dict[str, Any]:
    """Compute per-post and per-platform conversion rates joining LinkedIn beside X columns."""
    li_results = []
    for p in linkedin_posts:
        utm = p["utm_campaign"]
        if utm not in ALLOWED_LI_UTMS:
            raise ValueError(f"Unsupported LinkedIn UTM tag: {utm}")
        clicks = int(p["clicks"])
        conversions = int(p["conversions"])
        conv_rate = round((conversions / clicks) * 100.0, 2) if clicks else 0.0
        li_results.append(
            {
                "platform": "linkedin",
                "utm_campaign": utm,
                "impressions": int(p["impressions"]),
                "clicks": clicks,
                "conversions": conversions,
                "conversion_rate_pct": conv_rate,
            }
        )

    li_total_clicks = sum(r["clicks"] for r in li_results)
    li_total_conv = sum(r["conversions"] for r in li_results)
    li_platform_rate = round((li_total_conv / li_total_clicks) * 100.0, 2) if li_total_clicks else 0.0

    x_total_clicks = sum(int(r.get("link_clicks", 0)) for r in x_rows)
    x_total_conv = sum(int(r.get("conversions", 0)) for r in x_rows)
    x_platform_rate = round((x_total_conv / x_total_clicks) * 100.0, 2) if x_total_clicks else 0.0

    return {
        "linkedin_posts": li_results,
        "funnel_comparison": {
            "linkedin": {
                "clicks": li_total_clicks,
                "conversions": li_total_conv,
                "conversion_rate_pct": li_platform_rate,
            },
            "x": {
                "clicks": x_total_clicks,
                "conversions": x_total_conv,
                "conversion_rate_pct": x_platform_rate,
            },
        },
    }
