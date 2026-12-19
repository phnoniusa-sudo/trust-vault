"""Prompt 31 — Monthly MoonPay On-Ramp Reporting (1st of month; joins transparency report)."""
from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any


def generate_monthly_onramp_report(
    events: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Aggregate on-ramp clicks and completed purchases by YYYY-MM."""
    by_month: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for ev in events:
        by_month[ev["month"]].append(ev)

    rows: list[dict[str, Any]] = []
    for month in sorted(by_month.keys()):
        items = by_month[month]
        clicks = sum(int(i.get("clicks", 1)) for i in items)
        purchases = [i for i in items if i.get("status") == "completed"]
        p_count = len(purchases)
        volume = round(sum(float(p["amount_usd"]) for p in purchases), 2)
        avg = round(volume / p_count, 2) if p_count else 0.0
        chains = Counter(p["chain"] for p in purchases)
        chain_dist = {
            ch: round((cnt / p_count) * 100.0, 2) if p_count else 0.0
            for ch, cnt in sorted(chains.items())
        }
        conv = round((p_count / clicks) * 100.0, 2) if clicks else 0.0
        rows.append(
            {
                "month": month,
                "purchase_count": p_count,
                "dollar_volume": volume,
                "average_amount": avg,
                "chain_distribution": chain_dist,
                "click_to_success_conversion_rate_pct": conv,
            }
        )
    return rows
