"""Prompt 31 acceptance tests — two-month on-ramp dataset fills all columns."""
from backend.onramp_monthly import generate_monthly_onramp_report


def test_two_month_sample_fills_all_onramp_monthly_columns():
    sample = [
        {"month": "2026-11", "clicks": 4, "status": "completed", "chain": "solana", "amount_usd": 400.0},
        {"month": "2026-11", "clicks": 4, "status": "completed", "chain": "evm", "amount_usd": 1200.0},
        {"month": "2026-11", "clicks": 2, "status": "abandoned", "chain": "bitcoin", "amount_usd": 0.0},
        {"month": "2026-12", "clicks": 3, "status": "completed", "chain": "solana", "amount_usd": 500.0},
        {"month": "2026-12", "clicks": 3, "status": "completed", "chain": "bitcoin", "amount_usd": 900.0},
        {"month": "2026-12", "clicks": 4, "status": "abandoned", "chain": "evm", "amount_usd": 0.0},
    ]
    rows = generate_monthly_onramp_report(sample)
    assert len(rows) == 2
    for row in rows:
        assert row["purchase_count"] == 2
        assert row["dollar_volume"] > 0
        assert row["average_amount"] > 0
        assert len(row["chain_distribution"]) == 2
        assert row["click_to_success_conversion_rate_pct"] == 20.0
