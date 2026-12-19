"""Prompt 41 acceptance tests — English ARB localization and zero Persian/Farsi characters in repo."""
import json
import re
from pathlib import Path

SKIP_DIRS = {"venv", ".venv", ".git", ".dart_tool", "build", "__pycache__", "node_modules"}
SKIP_FILES = {"PROMPTS-35-44.txt", "PROMPTS-43-50-later.txt", "PROMPT-0.txt", "PROMPT-S1.txt"}


def test_english_arb_exists_and_zero_persian_characters_in_code_and_deliverables():
    arb = json.loads((Path(__file__).resolve().parents[1] / "trust_vault_core" / "lib" / "l10n" / "app_en.arb").read_text(encoding="utf-8"))
    assert arb["@@locale"] == "en"
    assert "HELD" in arb["farsiAppendixPolicy"]

    persian_re = re.compile(r"[\u0600-\u06FF]")
    matches = []
    for p in Path(__file__).resolve().parents[1].rglob("*"):
        if not p.is_file() or any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.name in SKIP_FILES:
            continue
        if p.suffix.lower() in {".py", ".dart", ".md", ".json", ".yml", ".yaml", ".arb", ".html", ".c", ".h"}:
            txt = p.read_text(encoding="utf-8", errors="ignore")
            if persian_re.search(txt):
                matches.append(str(p))
    assert matches == [], f"Unexpected Persian characters found in: {matches}"
