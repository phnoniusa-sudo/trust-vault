"""Prompt 25 acceptance tests — Friday X auto-post workflow & simulated free-tier post."""
from pathlib import Path
import pytest
import yaml

from backend.x_transparency_post import FREE_TIER_DAILY_LIMIT, simulate_x_post


def test_x_autopost_workflow_and_simulation():
    wf_path = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "x-transparency-post.yml"
    wf = yaml.safe_load(wf_path.read_text(encoding="utf-8"))
    # PyYAML parses 'on' as True in YAML 1.1
    on_block = wf.get("on") or wf.get(True)
    assert on_block["schedule"][0]["cron"] == "0 17 * * 5"

    res = simulate_x_post(posts_today=0, live_post=False)
    assert res["simulated"] is True
    assert res["id"].isdigit()
    assert res["url"].startswith("https://x.com/i/web/status/")
    assert "Monthly transparency update" in res["text"]
    assert "#WalletGovernance" in res["text"]
    assert "feed.xml" in res["text"]
    assert res["within_free_limit"] is True

    with pytest.raises(ValueError):
        simulate_x_post(posts_today=FREE_TIER_DAILY_LIMIT, live_post=False)

    with pytest.raises(PermissionError):
        simulate_x_post(posts_today=0, live_post=True)
