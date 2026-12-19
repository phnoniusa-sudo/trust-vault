"""Prompt 46 acceptance tests — compliance/incident_response.md covers SEV-1..4, key exposure, data breach, service outage."""
from pathlib import Path


def test_incident_response_plan_covers_all_required_severities_scenarios_and_auditchain_events():
    text = (Path(__file__).resolve().parents[1] / "compliance" / "incident_response.md").read_text(encoding="utf-8")
    for required in [
        "SEV-1", "SEV-2", "SEV-3", "SEV-4",
        "incident_sev1_critical", "incident_sev2_high", "incident_sev3_medium", "incident_sev4_low",
        "Key Exposure", "Data Breach", "Service Outage",
        "15 minutes", "1 hour", "24 hours", "Post-Incident Review",
    ]:
        assert required in text, f"Missing required section/term: {required}"
