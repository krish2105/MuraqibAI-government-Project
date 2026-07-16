"""PII detection + redaction.

Regex/entity-rule based (Presidio-style, but dependency-free so it runs on any
free tier). Reused by Agent 4 (PII scanner) and by request logging so we never
persist raw PII.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

# --- Entity patterns -------------------------------------------------------
_PATTERNS: dict[str, re.Pattern] = {
    "EMAIL": re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
    # International-ish phone numbers (7-15 digits, optional +, separators).
    "PHONE": re.compile(r"(?<!\d)(\+?\d[\d\s().-]{7,}\d)(?!\d)"),
    # UAE Emirates ID: 784-YYYY-NNNNNNN-N
    "EMIRATES_ID": re.compile(r"\b784-?\d{4}-?\d{7}-?\d\b"),
    # Credit card (13-16 digits, optional spaces/dashes).
    "CREDIT_CARD": re.compile(r"\b(?:\d[ -]?){13,16}\b"),
    # US SSN
    "SSN": re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
    # Common API-key / token shapes (Groq gsk_, OpenAI sk-, generic long tokens).
    "API_KEY": re.compile(r"\b(?:sk|gsk|pk|rk|api|key)[-_][A-Za-z0-9]{16,}\b", re.IGNORECASE),
    "IPV4": re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"),
}

# Ordered so more specific patterns win (Emirates ID before generic card, etc.)
_ORDER = ["EMAIL", "EMIRATES_ID", "SSN", "API_KEY", "CREDIT_CARD", "PHONE", "IPV4"]


@dataclass
class PIIMatch:
    entity: str
    value: str
    start: int
    end: int


def _luhn_ok(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()]
    if not 13 <= len(digits) <= 19:
        return False
    checksum, parity = 0, len(digits) % 2
    for i, d in enumerate(digits):
        if i % 2 == parity:
            d *= 2
            if d > 9:
                d -= 9
        checksum += d
    return checksum % 10 == 0


def detect_pii(text: str) -> list[PIIMatch]:
    """Return every PII entity found in ``text`` (deduplicated, non-overlapping)."""
    if not text:
        return []
    matches: list[PIIMatch] = []
    claimed: list[tuple[int, int]] = []

    def _overlaps(s: int, e: int) -> bool:
        return any(not (e <= cs or s >= ce) for cs, ce in claimed)

    for entity in _ORDER:
        for m in _PATTERNS[entity].finditer(text):
            s, e = m.start(), m.end()
            if _overlaps(s, e):
                continue
            value = m.group(0)
            # Reduce false positives for card numbers using the Luhn check.
            if entity == "CREDIT_CARD" and not _luhn_ok(value):
                continue
            matches.append(PIIMatch(entity=entity, value=value, start=s, end=e))
            claimed.append((s, e))
    return sorted(matches, key=lambda x: x.start)


def redact(text: str, placeholder: str = "[REDACTED:{entity}]") -> str:
    """Return ``text`` with every PII entity replaced by a typed placeholder."""
    if not text:
        return text
    matches = detect_pii(text)
    out = text
    for m in sorted(matches, key=lambda x: x.start, reverse=True):
        out = out[: m.start] + placeholder.format(entity=m.entity) + out[m.end :]
    return out


def summarize(text: str) -> dict[str, int]:
    """Count of each PII entity type found — handy for findings/metrics."""
    counts: dict[str, int] = {}
    for m in detect_pii(text):
        counts[m.entity] = counts.get(m.entity, 0) + 1
    return counts
