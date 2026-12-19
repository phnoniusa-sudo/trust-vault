"""Prompt 19 acceptance tests — Calendar payloads for Jan 24 & Jan 31, 2027 (America/Chicago)."""
from backend.calendar_automation import save_calendar_payloads


def test_calendar_payloads_have_correct_dates_timezone_and_five_section_brief(tmp_path):
    out = tmp_path / "calendar_events.json"
    events = save_calendar_payloads(out)
    assert out.exists()
    assert len(events) == 2

    reminder, review = events
    assert reminder["start"]["dateTime"] == "2027-01-24T09:00:00-06:00"
    assert reminder["start"]["timeZone"] == "America/Chicago"
    assert review["start"]["dateTime"] == "2027-01-31T09:00:00-06:00"
    assert review["start"]["timeZone"] == "America/Chicago"
    assert review["one_time_execution"] is True
    assert review["live_created"] is False
    assert len(review["brief_sections"]) == 5
    for kw in ["SOC 2", "First-Wave Outreach", "Spam Rate", "Pricing Calculator", "Go / No-Go"]:
        assert kw in review["description"]
