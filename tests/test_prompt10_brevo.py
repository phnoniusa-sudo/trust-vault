"""Prompt 10 acceptance tests — Brevo API integration (local mock)."""
import base64

from backend.policy_engine import CHAIN_POLICIES
from backend.audit_chain import AuditChain
from backend.brevo_client import BrevoReportMailer, MockBrevoTransport
from backend.detection_gap import generate_detection_gap_report


def test_brevo_mock_send_attaches_pdf_returns_message_id_and_delivers_not_spam(tmp_path):
    chain = AuditChain()
    artifact = generate_detection_gap_report(CHAIN_POLICIES, chain, tmp_path)

    transport = MockBrevoTransport()
    mailer = BrevoReportMailer(transport=transport, live_mode=False)
    result = mailer.send_detection_gap_report(
        to_email="ciso@example.com",
        to_name="Security Lead",
        pdf_path=artifact.pdf_path,
        sha3_hash=artifact.attestation_sha3,
    )

    assert result.message_id.startswith("<tv-")
    assert result.folder == "delivered"
    assert result.folder != "spam"
    assert result.live_send_executed is False
    assert artifact.attestation_sha3 in result.sha3_reference

    sent = transport.sent_payloads[0]
    assert artifact.attestation_sha3 in sent["textContent"]
    assert len(sent["attachment"]) == 1
    decoded = base64.b64decode(sent["attachment"][0]["content"])
    assert decoded.startswith(b"%PDF-")
