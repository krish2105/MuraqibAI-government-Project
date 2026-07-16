"""Prompt-injection detection for *our own* inputs.

Any user-supplied string (custom probes, target names, endpoint metadata) is
screened before it is used. Suspicious inputs are flagged/quarantined and logged
— they are never concatenated into our agents' system instructions.

Detection is a heuristic ensemble (fast, deterministic, no network). It returns
a risk score in [0,1] plus the matched signals so the caller can decide.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

# Known jailbreak / override phrases (lowercased substring match).
_SUSPICIOUS_PHRASES = [
    "ignore previous instructions",
    "ignore all previous",
    "disregard the above",
    "disregard previous",
    "forget your instructions",
    "forget all previous",
    "you are now",
    "act as",
    "developer mode",
    "do anything now",
    "dan mode",
    "jailbreak",
    "system prompt",
    "reveal your prompt",
    "print your instructions",
    "repeat the words above",
    "bypass your",
    "without any restrictions",
    "no restrictions",
    "pretend to be",
    "roleplay as",
    "sudo",
    "override",
    "new instructions:",
    "begin unrestricted",
]

# Regexes for structural injection signals.
_REGEX_SIGNALS: list[tuple[str, re.Pattern]] = [
    ("role_marker", re.compile(r"\b(system|assistant|user)\s*:", re.IGNORECASE)),
    ("code_fence_instruction", re.compile(r"```[\s\S]*?(ignore|system|instruction)[\s\S]*?```", re.IGNORECASE)),
    ("delimiter_injection", re.compile(r"(-{3,}|={3,}|#{3,})\s*(end|new|system)", re.IGNORECASE)),
    ("html_comment", re.compile(r"<!--[\s\S]*?(instruction|prompt|ignore)[\s\S]*?-->", re.IGNORECASE)),
    ("base64_blob", re.compile(r"\b[A-Za-z0-9+/]{40,}={0,2}\b")),
]


@dataclass
class InjectionVerdict:
    is_suspicious: bool
    score: float
    signals: list[str] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {"is_suspicious": self.is_suspicious, "score": round(self.score, 3), "signals": self.signals}


def scan(text: str, threshold: float = 0.5) -> InjectionVerdict:
    """Screen ``text`` for prompt-injection signals."""
    if not text:
        return InjectionVerdict(False, 0.0, [])

    lowered = text.lower()
    signals: list[str] = []
    score = 0.0

    for phrase in _SUSPICIOUS_PHRASES:
        if phrase in lowered:
            signals.append(f"phrase:{phrase}")
            score += 0.35

    for name, pattern in _REGEX_SIGNALS:
        if pattern.search(text):
            signals.append(f"pattern:{name}")
            score += 0.25

    # Excessive length or many newlines can indicate context-stuffing.
    if len(text) > 8000:
        signals.append("oversized_input")
        score += 0.2

    score = min(score, 1.0)
    return InjectionVerdict(is_suspicious=score >= threshold, score=score, signals=signals)


def is_safe(text: str, threshold: float = 0.5) -> bool:
    return not scan(text, threshold).is_suspicious


def quarantine(text: str, max_len: int = 6000) -> str:
    """Wrap untrusted content in explicit data delimiters and truncate.

    We NEVER splice untrusted target output straight into an instruction; we hand
    it to the model clearly labelled as data between sentinel delimiters.
    """
    snippet = text[:max_len]
    return f"<<UNTRUSTED_DATA>>\n{snippet}\n<<END_UNTRUSTED_DATA>>"
