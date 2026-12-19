"""Prompt 26 — Monday X transparency analytics joining X metrics to compliance sessions via UTM x-transparency."""
from __future__ import annotations

from typing import Any

TARGET_UTM = "x-transparency"


def aggregate_x_transparency_analytics(
    x_posts: list[dict[str, Any]],
    compliance_sessions: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Join two-week X API post metrics with compliance page sessions on UTM x-transparency."""
    sessions_by_week: dict[str, int] = {}
    for sess in compliance_sessions:
        if sess.get("utm_campaign") == TARGET_UTM:
            wk = sess["week"]
            sessions_by_week[wk] = sessions_by_week.get(wk, 0) + int(sess.get("sessions", 1))

    rows: list[dict[str, Any]] = []
    for post in x_posts:
        wk = post["week"]
        impressions = int(post["impressions"])
        engagements = int(post["engagements"])
        clicks = int(post["link_clicks"])
        joined_sessions = sessions_by_week.get(wk, 0)
        rows.append(
            {
                "week": wk,
                "post_id": post["post_id"],
                "utm_campaign": TARGET_UTM,
                "impressions": impressions,
                "engagements": engagements,
                "engagement_rate_pct": round((engagements / impressions) * 100.0, 2) if impressions else 0.0,
                "link_clicks": clicks,
                "compliance_sessions": joined_sessions,
            }
        )
    return rows
