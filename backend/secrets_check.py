#!/usr/bin/env python3
"""Prompt 36 — Pre-commit secrets scanner detecting Alchemy, Infura, Brevo, Stripe, MoonPay, and MaxMind keys."""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path

SKIP_DIRS = {"venv", ".venv", ".git", ".dart_tool", "build", "__pycache__", "node_modules"}
SCAN_EXTS = {".py", ".dart", ".yml", ".yaml", ".json", ".md", ".ts", ".js", ".env", ".sh"}

SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("alchemy_api_key", re.compile(r"(alchemy\.com/v2/[A-Za-z0-9_-]{20,}|ALCHEMY_API_KEY\s*=\s*['\"][A-Za-z0-9_-]{16,}['\"])", re.IGNORECASE)),
    ("infura_project_key", re.compile(r"(infura\.io/v3/[a-fA-F0-9]{32}|INFURA_API_KEY\s*=\s*['\"][a-fA-F0-9]{32}['\"])", re.IGNORECASE)),
    ("brevo_api_key", re.compile(r"xkeysib-[a-fA-F0-9]{32,}-[A-Za-z0-9]{8,}")),
    ("stripe_secret_key", re.compile(r"\b(sk_live_|sk_test_|rk_live_)[A-Za-z0-9]{20,}\b")),
    ("moonpay_secret_key", re.compile(r"MOONPAY_(SECRET|API)_KEY\s*=\s*['\"](sk_|pk_)[A-Za-z0-9_]{16,}['\"]", re.IGNORECASE)),
    ("maxmind_license_key", re.compile(r"MAXMIND_LICENSE_KEY\s*=\s*['\"][A-Za-z0-9_]{16,}['\"]", re.IGNORECASE)),
]


@dataclass(frozen=True)
class SecretFinding:
    file: str
    line: int
    provider: str


def scan_for_secrets(root: Path) -> list[SecretFinding]:
    findings: list[SecretFinding] = []
    targets = [root] if root.is_file() else list(root.rglob("*"))
    for p in targets:
        if not p.is_file() or any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.suffix.lower() not in SCAN_EXTS:
            continue
        if p.name in {"secrets_check.py", "test_prompt36_secrets_check.py"}:
            continue
        text = p.read_text(encoding="utf-8", errors="ignore")
        for lineno, line in enumerate(text.splitlines(), start=1):
            for provider, pat in SECRET_PATTERNS:
                if pat.search(line):
                    findings.append(SecretFinding(file=str(p), line=lineno, provider=provider))
    return findings


def main(argv: list[str]) -> int:
    target = Path(argv[1]) if len(argv) > 1 else Path(".")
    findings = scan_for_secrets(target)
    if findings:
        print(f"SECRETS_CHECK BLOCKED COMMIT: {len(findings)} hardcoded secret(s) detected:")
        for f in findings:
            print(f"  [{f.provider}] {f.file}:{f.line}")
        return 1
    print(f"SECRETS_CHECK PASSED: 0 hardcoded secrets in {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
