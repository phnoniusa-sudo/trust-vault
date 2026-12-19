"""Prompt 21 acceptance tests — 44 queued, 12 would send, 32 untouched, 0 actually sent."""
import pytest
from backend.outreach_wave1 import plan_wave_one


def test_wave1_queue_selects_12_of_44_leaves_32_untouched_and_sends_zero():
    contacts = [{"id": f"c-{i:02d}", "email": f"lead{i:02d}@example.com", "script": "liminal"} for i in range(1, 45)]
    plan = plan_wave_one(contacts, wave_size=12, live_send=False)
    assert plan["total_queued"] == 44
    assert plan["would_send_count"] == 12
    assert plan["untouched_count"] == 32
    assert plan["live_sent_count"] == 0

    with pytest.raises(PermissionError):
        plan_wave_one(contacts, wave_size=12, live_send=True)
