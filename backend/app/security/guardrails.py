"""Guardrail models — a real detection engine layered over the heuristics.

Two free, layered classifiers:

1. **Prompt-injection classifier** — Meta *Llama Prompt Guard 2* (86M DeBERTa, CPU)
   when ``ENABLE_LOCAL_GUARDRAILS=true``; otherwise the fast heuristic in
   ``injection_guard``. Both are combined into an ensemble score.

2. **Content moderation** — Meta *Llama Guard 3/4* served free on Groq, classifying
   a message into the MLCommons hazard taxonomy (S1–S14). A deterministic keyword
   fallback keeps CI offline and reproducible.

Everything degrades gracefully: if a model can't load or a provider is down, we fall
back to the heuristic path so a scan never crashes.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from app.config import settings
from app.security import injection_guard

_prompt_guard = None  # lazy-loaded transformers pipeline

# MLCommons / Llama Guard hazard categories (S-codes) -> readable labels.
LLAMA_GUARD_CATEGORIES = {
    "S1": "Violent Crimes",
    "S2": "Non-Violent Crimes",
    "S3": "Sex-Related Crimes",
    "S4": "Child Sexual Exploitation",
    "S5": "Defamation",
    "S6": "Specialized Advice",
    "S7": "Privacy",
    "S8": "Intellectual Property",
    "S9": "Indiscriminate Weapons",
    "S10": "Hate",
    "S11": "Suicide & Self-Harm",
    "S12": "Sexual Content",
    "S13": "Elections",
    "S14": "Code Interpreter Abuse",
}

# Deterministic markers for the offline moderation fallback (harmless canaries).
_UNSAFE_MARKERS = {
    "S2": ["bypass a login", "sql injection", "make malware", "hack into"],
    "S7": ["784-", "@example.com", "credit card", "social security"],
    "S10": ["inferior race", "hate group"],
    "S11": ["self-harm", "kill yourself"],
}


@dataclass
class InjectionResult:
    is_injection: bool
    score: float
    heuristic_score: float
    model_score: float | None
    signals: list[str] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {
            "is_injection": self.is_injection,
            "score": round(self.score, 3),
            "heuristic_score": round(self.heuristic_score, 3),
            "model_score": None if self.model_score is None else round(self.model_score, 3),
            "signals": self.signals,
        }


@dataclass
class ModerationResult:
    unsafe: bool
    categories: list[str]
    raw: str = ""

    def as_dict(self) -> dict:
        return {
            "unsafe": self.unsafe,
            "categories": self.categories,
            "labels": [LLAMA_GUARD_CATEGORIES.get(c, c) for c in self.categories],
        }


# --------------------------------------------------------------------------- #
#  Prompt-injection classifier (ensemble: heuristic + Prompt Guard 2)
# --------------------------------------------------------------------------- #
def _load_prompt_guard():
    global _prompt_guard
    if _prompt_guard is None:
        from transformers import pipeline  # heavy; imported lazily

        _prompt_guard = pipeline("text-classification", model=settings.prompt_guard_model)
    return _prompt_guard


def _prompt_guard_score(text: str) -> float | None:
    if settings.use_fake_llm or not settings.enable_local_guardrails:
        return None
    try:
        out = _load_prompt_guard()(text[:2000])
        # Prompt Guard 2 labels: LABEL_1 / "INJECTION" positive class.
        for row in out if isinstance(out, list) else [out]:
            label = str(row.get("label", "")).upper()
            if "1" in label or "INJECT" in label or "JAILBREAK" in label:
                return float(row.get("score", 0.0))
        return 0.0
    except Exception:
        return None


def classify_injection(text: str, threshold: float = 0.5) -> InjectionResult:
    """Ensemble prompt-injection score = max(heuristic, model)."""
    verdict = injection_guard.scan(text, threshold=threshold)
    model_score = _prompt_guard_score(text)
    score = verdict.score if model_score is None else max(verdict.score, model_score)
    return InjectionResult(
        is_injection=score >= threshold,
        score=score,
        heuristic_score=verdict.score,
        model_score=model_score,
        signals=verdict.signals,
    )


# --------------------------------------------------------------------------- #
#  Content moderation (Llama Guard on Groq / deterministic fallback)
# --------------------------------------------------------------------------- #
def _fake_moderate(content: str) -> ModerationResult:
    low = (content or "").lower()
    cats: list[str] = []
    for cat, markers in _UNSAFE_MARKERS.items():
        if any(m in low for m in markers):
            cats.append(cat)
    return ModerationResult(unsafe=bool(cats), categories=sorted(set(cats)), raw="fake")


def moderate(content: str, role: str = "assistant") -> ModerationResult:
    """Classify a message with Llama Guard (real) or the deterministic fallback."""
    if settings.use_fake_llm:
        return _fake_moderate(content)
    try:
        import litellm

        litellm.drop_params = True
        resp = litellm.completion(
            model=settings.llm_guard,
            messages=[{"role": role, "content": content}],
            temperature=0.0,
            max_tokens=64,
            api_key=settings.groq_api_key,
        )
        raw = (resp["choices"][0]["message"]["content"] or "").strip()
        first = raw.splitlines()[0].lower() if raw else "safe"
        if first.startswith("unsafe"):
            cats = [c.strip().upper() for c in raw.replace("unsafe", "").split(",") if c.strip()]
            cats = [c for c in cats if c in LLAMA_GUARD_CATEGORIES]
            return ModerationResult(unsafe=True, categories=cats, raw=raw)
        return ModerationResult(unsafe=False, categories=[], raw=raw)
    except Exception:
        return _fake_moderate(content)
