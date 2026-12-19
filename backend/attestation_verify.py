#!/usr/bin/env python3
"""Prompt 7 — Private key leakage scanner for Trust Vault CI."""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path

SCAN_EXTENSIONS = {".dart", ".py", ".ts", ".js", ".kt", ".swift", ".c", ".h", ".yaml", ".yml"}
SKIP_DIRS = {"venv", ".venv", ".git", ".dart_tool", "build", "__pycache__", "node_modules"}

LEAK_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "debug_key_log",
        re.compile(
            r"(print|debugPrint|console\.log|logger\.(debug|info|warning|error)|logging\.(debug|info))\s*\([^)]*(private[_]?key|priv[_]?key|mnemonic|seed[_]?phrase|xprv|secret[_]?key)",
            re.IGNORECASE,
        ),
    ),
    (
        "pem_private_key_block",
        re.compile(r"-----BEGIN (RSA |EC |OPENSSH |ENCRYPTED )?PRIVATE KEY-----"),
    ),
    (
        "hardcoded_xprv",
        re.compile(r"\bxprv[1-9A-HJ-NP-Za-km-z]{20,}\b"),
    ),
]


@dataclass(frozen=True)
class LeakFinding:
    file: str
    line: int
    rule: str
    excerpt: str


def scan_path(root: Path) -> list[LeakFinding]:
    findings: list[LeakFinding] = []
    files = [root] if root.is_file() else list(root.rglob("*"))
    for path in files:
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix.lower() not in SCAN_EXTENSIONS:
            continue
        if path.name in {"attestation_verify.py", "test_prompt07_ci_attestation.py"}:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for lineno, line in enumerate(text.splitlines(), start=1):
            for rule_name, pattern in LEAK_PATTERNS:
                if pattern.search(line):
                    findings.append(
                        LeakFinding(
                            file=str(path),
                            line=lineno,
                            rule=rule_name,
                            excerpt=line.strip()[:120],
                        )
                    )
    return findings


def main(argv: list[str]) -> int:
    target = Path(argv[1]) if len(argv) > 1 else Path(".")
    findings = scan_path(target)
    if findings:
        print(f"ATTESTATION_VERIFY FAILED: {len(findings)} private-key leakage finding(s):")
        for f in findings:
            print(f"  [{f.rule}] {f.file}:{f.line} -> {f.excerpt}")
        return 1
    print(f"ATTESTATION_VERIFY PASSED: 0 private-key leakage findings in {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
