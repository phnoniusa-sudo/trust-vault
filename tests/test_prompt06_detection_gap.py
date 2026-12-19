"""Prompt 6 acceptance tests — English-only HTML/PDF Detection Gap Report."""
import re

from backend.policy_engine import CHAIN_POLICIES
from backend.audit_chain import AuditChain
from backend.detection_gap import generate_detection_gap_report


def test_detection_gap_report_english_pdf_and_auditchain_hash_match(tmp_path):
    chain = AuditChain()
    artifact = generate_detection_gap_report(CHAIN_POLICIES, chain, tmp_path)

    assert artifact.html_path.exists()
    assert artifact.pdf_path.exists()

    pdf_bytes = artifact.pdf_path.read_bytes()
    assert pdf_bytes.startswith(b"%PDF-")
    assert len(pdf_bytes) > 1000

    html_text = artifact.html_path.read_text(encoding="utf-8")
    # English only: zero Persian/Arabic Unicode block characters
    assert not re.search(r"[\u0600-\u06FF]", html_text)
    assert "MITRE ATT&amp;CK" in html_text
    assert "<svg" in html_text
    assert artifact.attestation_sha3 in html_text
    assert artifact.audit_chain_hash in html_text

    # AuditChain record matches the exact report SHA3 hash
    rec = chain.records[artifact.audit_chain_index]
    assert rec["payload"]["report_sha3"] == artifact.attestation_sha3
    assert rec["record_hash"] == artifact.audit_chain_hash
    assert chain.verify() is True
