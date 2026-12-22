"""Wording rules for every output (Spec §4.21, §12 item 9; D-029): the disclaimer and the banned-word scan.

The ban is literal: "not guaranteed" and "risk-free rate" are reported too. Write "T-bill rate" or "funding
rate" instead."""

from __future__ import annotations

import html
import re
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

DISCLAIMER = "Model estimate for internal research. Not investment advice."

BANNED: dict[str, re.Pattern[str]] = {
    name: re.compile(pattern, re.IGNORECASE)
    for name, pattern in {
        "guaranteed": r"\bguarant(?:ee|ees|eed|eeing)\b",
        "risk-free": r"\brisk[\s-]*free\b|\briskless\b",
        "assured": r"\bassured(?:ly)?\b",
        "sure profit": r"\bsure[\s-]*(?:shot\b|profits?\b|gains?\b|returns?\b)",
        "return promise": (
            r"\bpromis(?:e|es|ed|ing)\s+(?:\w+\s+){0,3}(?:returns?|profits?|gains?)\b"
            r"|\bwill\s+(?:earn|make|yield|deliver)\s+(?:you\s+)?(?:an?\s+)?(?:money|profits?|returns?|gains?|[₹$]?\d)"
            r"|\b(?:cannot|can't|can\s+not)\s+lose\b"
        ),
    }.items()
}
_DIRECTIONAL = re.compile(r"\b(?:buy|sell|hedge|switch)\b", re.IGNORECASE)
_CANDIDATE = re.compile(r"\bcandidates?\b", re.IGNORECASE)
_TAG = re.compile(r"</?[a-zA-Z][^<>]*>")


@dataclass(frozen=True)
class Hit:
    rule: str  # key of BANNED
    text: str  # the words found
    context: str


def _plain(text: str) -> str:
    """Visible text: tags dropped, entities decoded, dashes, quotes and whitespace normalised."""
    text = html.unescape(_TAG.sub("", text))
    text = re.sub(r"[\u2010-\u2015\u2212]", "-", text).replace("\u2019", "'").replace("\u00ad", "")
    return re.sub(r"\s+", " ", text)


def scan(text: str) -> list[Hit]:
    """Every banned expression in a text, template or rendered HTML/Markdown page."""
    t = _plain(text)
    return [
        Hit(rule, m.group(0), t[max(0, m.start() - 30) : m.end() + 30].strip())
        for rule, pattern in BANNED.items()
        for m in pattern.finditer(t)
    ]


def scan_files(paths: Iterable[Path]) -> dict[Path, list[Hit]]:
    """Files (UTF-8) with at least one hit."""
    found = {Path(p): scan(Path(p).read_text(encoding="utf-8")) for p in paths}
    return {p: h for p, h in found.items() if h}


def has_disclaimer(text: str) -> bool:
    return DISCLAIMER in _plain(text)


def directional_without_candidate(signal_text: str) -> bool:
    """True if a signal's display text uses buy, sell, hedge or switch without the word "candidate"."""
    t = _plain(signal_text)
    return bool(_DIRECTIONAL.search(t)) and not _CANDIDATE.search(t)


def assert_output_ok(text: str) -> None:
    """Raise unless the output is free of banned wording and carries the disclaimer."""
    hits = scan(text)
    if hits:
        raise ValueError(f"banned wording: {[(h.rule, h.context) for h in hits]}")
    if not has_disclaimer(text):
        raise ValueError("the disclaimer is missing")
