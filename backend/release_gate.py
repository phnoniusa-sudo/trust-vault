"""Prompt 50 — Release gate enforcing RELEASE_CHECKLIST.md checkboxes and secrets scan before publishing."""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

from backend.secrets_check import scan_for_secrets


def evaluate_release_gate(
    checklist_path: Path,
    repo_root: Path,
) -> dict[str, Any]:
    text = checklist_path.read_text(encoding="utf-8")
    unchecked = [line.strip() for line in text.splitlines() if line.strip().startswith("- [ ]")]
    secret_findings = scan_for_secrets(repo_root)

    reasons: list[str] = []
    if unchecked:
        reasons.append(f"{len(unchecked)} unchecked item(s) in RELEASE_CHECKLIST.md")
    if secret_findings:
        reasons.append(f"{len(secret_findings)} hardcoded secret finding(s) detected")

    return {
        "allowed": len(reasons) == 0,
        "unchecked_count": len(unchecked),
        "secret_findings_count": len(secret_findings),
        "reasons": reasons,
    }


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    res = evaluate_release_gate(root / "RELEASE_CHECKLIST.md", root)
    if not res["allowed"]:
        print("RELEASE BLOCKED:", "; ".join(res["reasons"]))
        return 1
    print("RELEASE GATE PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
