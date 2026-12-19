"""Prompt 32 acceptance tests — 18% conversion creates local onramp-ux issue with funnel data."""
import json
from backend.onramp_conversion_alert import check_onramp_conversion_alert


def test_simulated_18_percent_rate_creates_local_onramp_ux_issue(tmp_path):
    funnel = [
        {"step": "purchase_menu_click", "users": 100},
        {"step": "moonpay_quote_viewed", "users": 55},
        {"step": "purchase_completed", "users": 18},
    ]
    out = tmp_path / "onramp_ux_issue.json"
    issue = check_onramp_conversion_alert(18.0, funnel, out, remote_github_create=False)
    assert issue is not None
    assert out.exists()

    saved = json.loads(out.read_text(encoding="utf-8"))
    assert saved["local_only"] is True
    assert "onramp-ux" in saved["labels"]
    assert saved["conversion_rate_pct"] == 18.0
    assert len(saved["funnel_screenshots"]) == 3
