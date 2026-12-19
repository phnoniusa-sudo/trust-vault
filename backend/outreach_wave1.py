"""Prompt 21 — First Outreach Wave Queue Logic (dry-run only; live sending blocked)."""
from __future__ import annotations

from typing import Any


def plan_wave_one(
    contacts: list[dict[str, Any]],
    *,
    wave_size: int = 12,
    live_send: bool = False,
) -> dict[str, Any]:
    if live_send:
        raise PermissionError(
            "Live outreach email sending is blocked pending explicit written chat approval."
        )
    wave_selected = [{**c, "status": "would_send_wave1"} for c in contacts[:wave_size]]
    untouched = [{**c, "status": "untouched_queued"} for c in contacts[wave_size:]]
    return {
        "total_queued": len(contacts),
        "would_send_count": len(wave_selected),
        "untouched_count": len(untouched),
        "live_sent_count": 0,
        "wave_selected": wave_selected,
        "untouched": untouched,
    }
