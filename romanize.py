"""Romanize Bengali and Devanagari lyric text while preserving mixed Latin text."""

from __future__ import annotations

import re

from bhasha_kit import to_roman, to_roman_bengali


_SCRIPT_RUN = re.compile(r"[\u0980-\u09ff]+|[\u0900-\u097f]+")
_TIMESTAMP = re.compile(r"(?:\[\d+:\d+(?:\.\d+)?\]|<\d+:\d+(?:\.\d+)?>)")


def detect_indic_language(text: str) -> str | None:
    """Infer Bengali or Hindi alignment from script, without asking the user."""
    bengali = sum("\u0980" <= char <= "\u09ff" for char in text)
    devanagari = sum("\u0900" <= char <= "\u097f" for char in text)
    if bengali > devanagari and bengali:
        return "bn"
    if devanagari:
        return "hi"
    return None


def alignment_language(text: str, preferred: str | None = None) -> str:
    """Choose an aligner code from native script, falling back safely for Roman text."""
    script_language = detect_indic_language(text)
    if script_language:
        return script_language
    # The Bengali/Hindi aligners expect their native writing systems. For Romanized
    # lyrics, use the Latin-script aligner instead of feeding it Latin characters.
    if preferred in ("bn", "hi"):
        return "en"
    return preferred or "en"


def romanize_text(text: str) -> str:
    """Convert Bengali and Devanagari runs to ASCII ITRANS; leave other text intact."""
    def convert(match: re.Match[str]) -> str:
        run = match.group(0)
        if "\u0980" <= run[0] <= "\u09ff":
            return to_roman_bengali(run)
        return to_roman(run)

    return _SCRIPT_RUN.sub(convert, text)


def romanize_lrc(text: str) -> str:
    """Romanize lyric text in an LRC string while keeping timing tags unchanged."""
    parts = re.split(r"(\[\d+:\d+(?:\.\d+)?\]|<\d+:\d+(?:\.\d+)?>)", text)
    out = []
    for part in parts:
        out.append(part if _TIMESTAMP.fullmatch(part) else romanize_text(part))
    return "".join(out)
