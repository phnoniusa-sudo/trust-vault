"""Prompt 28 acceptance tests — Simulation-only budget optimization (zero real paid spend)."""
import pytest
from backend.budget_optimizer import simulate_budget_shift
from backend.audit_chain import AuditChain


def test_simulated_linkedin_12_vs_x_6_triggers_shift_with_audit_and_blocks_live_spend():
    chain = AuditChain()
    weeks = [
        {"linkedin_conv_pct": 12.0, "x_conv_pct": 6.0},
        {"linkedin_conv_pct": 12.0, "x_conv_pct": 6.0},
    ]
    res = simulate_budget_shift(weeks, chain, x_daily_usd=50.0, linkedin_daily_usd=50.0)
    assert res["simulation_only"] is True
    assert res["live_paid_spend_skipped"] is True
    assert res["action"] == "simulated_shift_x_to_linkedin"
    assert res["x_daily_usd"] == 25.0
    assert res["linkedin_daily_usd"] == 75.0
    assert res["audit_hash"] == chain.head_hash
    assert chain.verify() is True

    with pytest.raises(PermissionError):
        simulate_budget_shift(weeks, chain, execute_live_spend=True)
