"""Prompt 20 — Prepared DMARC DNS TXT records & weekly verification logic (DNS publish & live mail-tester blocked)."""
from __future__ import annotations

from typing import Any

DMARC_HOST = "_dmarc.getlastsignal.com"
DMARC_WEEK1_TRANSITION = (
    "v=DMARC1; p=none; pct=100; rua=mailto:dmarc@getlastsignal.com; "
    "ruf=mailto:dmarc@getlastsignal.com; fo=1; aspf=r; adkim=r"
)
DMARC_TARGET_QUARANTINE = (
    "v=DMARC1; p=quarantine; pct=100; rua=mailto:dmarc@getlastsignal.com; "
    "ruf=mailto:dmarc@getlastsignal.com; fo=1; aspf=r; adkim=r"
)


def get_prepared_dmarc_records() -> dict[str, Any]:
    return {
        "host": DMARC_HOST,
        "type": "TXT",
        "week1_transition_record": DMARC_WEEK1_TRANSITION,
        "target_quarantine_record": DMARC_TARGET_QUARANTINE,
        "dns_published": False,
        "mail_tester_live_send": "BLOCKED — external email send & DNS publish require explicit written chat approval",
    }


def verify_dmarc_policy_syntax(txt_value: str, *, expected_policy: str = "quarantine") -> dict[str, Any]:
    tags: dict[str, str] = {}
    for part in txt_value.split(";"):
        part = part.strip()
        if "=" in part:
            k, v = part.split("=", 1)
            tags[k.strip()] = v.strip()

    valid = (
        tags.get("v") == "DMARC1"
        and tags.get("p") == expected_policy
        and tags.get("pct") == "100"
        and tags.get("rua") == "mailto:dmarc@getlastsignal.com"
        and tags.get("ruf") == "mailto:dmarc@getlastsignal.com"
        and tags.get("fo") == "1"
        and tags.get("aspf") == "r"
        and tags.get("adkim") == "r"
    )
    return {"valid": valid, "tags": tags}
