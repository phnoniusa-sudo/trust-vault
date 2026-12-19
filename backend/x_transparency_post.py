#!/usr/bin/env python3
"""Prompt 25 — Friday X Transparency Auto-Post (free tier <=30/day; live posting blocked)."""
from __future__ import annotations

import sys
from typing import Any

FREE_TIER_DAILY_LIMIT = 30
FEED_URL = "https://governance.getlastsignal.com/transparency/feed.xml"


def build_post_text() -> str:
    return f"Monthly transparency update — {FEED_URL} #WalletGovernance"


def simulate_x_post(*, posts_today: int = 0, live_post: bool = False) -> dict[str, Any]:
    if live_post:
        raise PermissionError(
            "Live X posting is blocked pending explicit written chat approval."
        )
    if posts_today >= FREE_TIER_DAILY_LIMIT:
        raise ValueError(f"Free-tier daily limit ({FREE_TIER_DAILY_LIMIT}) reached")

    text = build_post_text()
    mock_id = "1869700000000000025"
    return {
        "simulated": True,
        "id": mock_id,
        "url": f"https://x.com/i/web/status/{mock_id}",
        "text": text,
        "posts_today_after": posts_today + 1,
        "within_free_limit": (posts_today + 1) <= FREE_TIER_DAILY_LIMIT,
    }


if __name__ == "__main__":
    print(simulate_x_post(posts_today=0, live_post=False))
