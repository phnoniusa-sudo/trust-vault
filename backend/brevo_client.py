"""Prompt 10 — Brevo Email Integration (local mock transport; live sends blocked without written approval)."""
from __future__ import annotations

import base64
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol


class BrevoTransport(Protocol):
    def send_transactional_email(self, payload: dict[str, Any]) -> dict[str, Any]:
        ...

    def get_delivery_status(self, message_id: str) -> dict[str, Any]:
        ...


class MockBrevoTransport:
    """In-memory mock of Brevo v3 SMTP API for local development and testing."""

    def __init__(self) -> None:
        self.sent_payloads: list[dict[str, Any]] = []
        self.delivery_records: dict[str, dict[str, Any]] = {}

    def send_transactional_email(self, payload: dict[str, Any]) -> dict[str, Any]:
        msg_id = f"<tv-{uuid.uuid4().hex[:16]}@mock.brevo.local>"
        self.sent_payloads.append(payload)
        self.delivery_records[msg_id] = {
            "messageId": msg_id,
            "folder": "delivered",
            "status": "delivered",
            "spam_flagged": False,
        }
        return {"messageId": msg_id}

    def get_delivery_status(self, message_id: str) -> dict[str, Any]:
        return self.delivery_records[message_id]


@dataclass(frozen=True)
class BrevoSendResult:
    message_id: str
    folder: str
    status: str
    sha3_reference: str
    attachment_name: str
    live_send_executed: bool = False


class BrevoReportMailer:
    """Attaches Detection Gap PDF with one-line SHA3 verification reference via Brevo API."""

    def __init__(self, transport: BrevoTransport | None = None, live_mode: bool = False) -> None:
        if live_mode:
            raise PermissionError(
                "Live Brevo email sends are blocked pending explicit written chat approval."
            )
        self._transport: BrevoTransport = transport or MockBrevoTransport()

    def send_detection_gap_report(
        self,
        *,
        to_email: str,
        to_name: str,
        pdf_path: Path,
        sha3_hash: str,
        sender_email: str = "compliance@getlastsignal.com",
        sender_name: str = "Trust Vault Governance",
    ) -> BrevoSendResult:
        pdf_bytes = pdf_path.read_bytes()
        encoded_pdf = base64.b64encode(pdf_bytes).decode("ascii")
        sha3_line = f"SHA3-256 Verification Reference: {sha3_hash}"

        payload = {
            "sender": {"email": sender_email, "name": sender_name},
            "to": [{"email": to_email, "name": to_name}],
            "subject": "Trust Vault — Executive Detection Gap Report",
            "textContent": (
                "Attached is your Trust Vault Executive Detection Gap Report.\n\n"
                f"{sha3_line}\n"
            ),
            "attachment": [
                {
                    "name": pdf_path.name,
                    "content": encoded_pdf,
                }
            ],
            "tags": ["trust-vault", "detection-gap"],
        }
        resp = self._transport.send_transactional_email(payload)
        msg_id = resp["messageId"]
        tracking = self._transport.get_delivery_status(msg_id)
        return BrevoSendResult(
            message_id=msg_id,
            folder=tracking["folder"],
            status=tracking["status"],
            sha3_reference=sha3_line,
            attachment_name=pdf_path.name,
            live_send_executed=False,
        )
