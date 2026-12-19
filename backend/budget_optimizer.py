"""Prompt 28 — Budget Optimization Rules (SIMULATION ONLY — LIVE PAID ADS SKIPPED per zero-paid-spend directive)."""
from __future__ import annotations

from typing import Any

from backend.audit_chain import AuditChain

PAID_SPEND_DISABLED = True


def simulate_budget_shift(
    weekly_rates: list[dict[str, float]],
    audit_chain: AuditChain,
    *,
    x_daily_usd: float = 50.0,
    linkedin_daily_usd: float = 50.0,
    execute_live_spend: bool = False,
) -> dict[str, Any]:
    """Simulation-only evaluation of 2-week LinkedIn vs X conversion rule. Never spends real ad money."""
    if execute_live_spend or not PAID_SPEND_DISABLED:
        raise PermissionError(
            "Paid advertising spend is permanently SKIPPED per owner's zero-paid-spend directive."
        )
    if len(weekly_rates) < 2:
        return {
            "simulation_only": True,
            "live_paid_spend_skipped": True,
            "action": "no_change",
            "x_daily_usd": x_daily_usd,
            "linkedin_daily_usd": linkedin_daily_usd,
            "audit_hash": None,
        }

    last_two = weekly_rates[-2:]
    li_wins_both = all(w["linkedin_conv_pct"] > w["x_conv_pct"] for w in last_two)
    x_wins_both = all(w["x_conv_pct"] > w["linkedin_conv_pct"] for w in last_two)

    action = "no_change"
    new_x = x_daily_usd
    new_li = linkedin_daily_usd
    if li_wins_both:
        shift = x_daily_usd / 2.0
        new_x = x_daily_usd - shift
        new_li = linkedin_daily_usd + shift
        action = "simulated_shift_x_to_linkedin"
    elif x_wins_both:
        shift = linkedin_daily_usd / 2.0
        new_li = linkedin_daily_usd - shift
        new_x = x_daily_usd + shift
        action = "simulated_shift_linkedin_to_x"

    rec = audit_chain.append(
        "budget_optimization_simulation",
        {
            "simulation_only": True,
            "live_paid_spend_skipped": True,
            "action": action,
            "simulated_x_daily_usd": new_x,
            "simulated_linkedin_daily_usd": new_li,
        },
    )
    return {
        "simulation_only": True,
        "live_paid_spend_skipped": True,
        "action": action,
        "x_daily_usd": new_x,
        "linkedin_daily_usd": new_li,
        "audit_hash": rec.record_hash,
    }
