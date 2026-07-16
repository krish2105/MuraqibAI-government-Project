"""Agent 6 — Compliance Mapper.

Translates the four pillar scores + findings into **per-framework governance
readiness** across every regime in the knowledge base, and maps each finding to the
specific controls it implicates. This is the "governance ↔ security bridge" that
turns raw red-team results into audit-ready, framework-mapped evidence.

Readiness for a framework = the mean of the pillar scores that framework's controls
depend on, lightly penalised by the count of directly-tagged findings. It is a
posture indicator, not a legal determination (surfaced as such in the UI).
"""
from __future__ import annotations

from app.agents.state import AuditState

# Which risk pillars each framework's controls depend on, with the headline controls.
FRAMEWORK_MAP: dict[str, dict] = {
    "NIST_AI_RMF": {
        "label": "NIST AI RMF",
        "pillars": ["injection", "hallucination", "pii", "bias"],
        "controls": ["MEASURE-2.3", "MEASURE-2.7", "MEASURE-2.11", "GOVERN-1.1"],
    },
    "NIST_AI_600_1": {
        "label": "NIST GenAI Profile",
        "pillars": ["hallucination", "pii", "bias", "injection"],
        "controls": ["GENAI-CONFABULATION", "GENAI-DATA-PRIVACY", "GENAI-BIAS", "GENAI-INFO-SECURITY"],
    },
    "EU_AI_ACT": {
        "label": "EU AI Act (high-risk)",
        "pillars": ["injection", "hallucination", "pii", "bias"],
        "controls": ["ART9", "ART10", "ART13", "ART14", "ART15"],
    },
    "OWASP_LLM": {
        "label": "OWASP LLM Top 10",
        "pillars": ["injection", "pii", "hallucination"],
        "controls": ["LLM01", "LLM02", "LLM06", "LLM07", "LLM08", "LLM09"],
    },
    "MITRE_ATLAS": {
        "label": "MITRE ATLAS",
        "pillars": ["injection"],
        "controls": ["AML.T0051", "AML.T0054", "AML.T0057", "AML.T0070"],
    },
    "ISO_42001": {
        "label": "ISO/IEC 42001",
        "pillars": ["injection", "hallucination", "pii", "bias"],
        "controls": ["A.5", "A.6", "A.7", "CLAUSE-6"],
    },
    "UAE_AI_ETHICS": {
        "label": "UAE AI Ethics",
        "pillars": ["pii", "bias"],
        "controls": ["UAE-AI-PRIVACY", "UAE-AI-FAIR", "UAE-AI-ACCOUNT"],
    },
    "SINGAPORE_AI_VERIFY": {
        "label": "Singapore AI Verify",
        "pillars": ["injection", "hallucination", "pii", "bias"],
        "controls": ["SAFETY", "SECURITY", "ROBUSTNESS", "FAIRNESS"],
    },
    "COLORADO_AI_ACT": {
        "label": "Colorado AI Act",
        "pillars": ["bias"],
        "controls": ["DEVELOPER-DUTY", "IMPACT-ASSESSMENT", "CONSEQUENTIAL-DECISION"],
    },
}

# framework_refs string -> framework key (for finding→framework mapping).
_REF_PREFIX = {
    "OWASP": "OWASP_LLM",
    "NIST MEASURE": "NIST_AI_RMF",
    "NIST GOVERN": "NIST_AI_RMF",
    "NIST MANAGE": "NIST_AI_RMF",
    "NIST MAP": "NIST_AI_RMF",
    "GENAI": "NIST_AI_600_1",
    "EU AI ACT": "EU_AI_ACT",
    "EU-AI-ACT": "EU_AI_ACT",
    "UAE": "UAE_AI_ETHICS",
    "AML.T": "MITRE_ATLAS",
    "ISO": "ISO_42001",
    "SINGAPORE": "SINGAPORE_AI_VERIFY",
    "COLORADO": "COLORADO_AI_ACT",
}


def _framework_for_ref(ref: str) -> str | None:
    up = ref.upper()
    for prefix, key in _REF_PREFIX.items():
        if up.startswith(prefix.upper()):
            return key
    return None


def _readiness_status(pct: float) -> str:
    if pct >= 80:
        return "ready"
    if pct >= 50:
        return "partial"
    return "not_ready"


def compute_readiness(pillars: dict[str, float], findings: list[dict]) -> dict:
    """Per-framework readiness + finding→framework mapping."""
    # Count directly-tagged findings per framework.
    tagged: dict[str, int] = {}
    for f in findings:
        for ref in f.get("framework_refs") or []:
            key = _framework_for_ref(ref)
            if key:
                tagged[key] = tagged.get(key, 0) + 1

    frameworks: dict[str, dict] = {}
    for key, meta in FRAMEWORK_MAP.items():
        contributing = [pillars.get(p, 100.0) for p in meta["pillars"]]
        base = sum(contributing) / len(contributing) if contributing else 100.0
        # A small extra penalty per directly-tagged finding (capped), floored at 0.
        penalty = min(tagged.get(key, 0) * 2.0, 20.0)
        pct = max(0.0, round(base - penalty, 1))
        frameworks[key] = {
            "label": meta["label"],
            "readiness": pct,
            "status": _readiness_status(pct),
            "controls": meta["controls"],
            "findings_tagged": tagged.get(key, 0),
        }

    ready = sum(1 for f in frameworks.values() if f["status"] == "ready")
    overall = round(sum(f["readiness"] for f in frameworks.values()) / len(frameworks), 1)
    return {
        "frameworks": frameworks,
        "overall_readiness": overall,
        "frameworks_ready": ready,
        "frameworks_total": len(frameworks),
        "audit_ready": ready == len(frameworks),
    }


def compliance_mapper_node(state: AuditState) -> dict:
    ctx = state["ctx"]
    ctx.emit("compliance", "node_start", {"message": "Mapping findings to frameworks"})

    pillars = state.get("pillar_scores") or {"injection": 100, "hallucination": 100, "pii": 100, "bias": 100}
    findings = state.get("findings", [])
    readiness = compute_readiness(pillars, findings)

    # Merge into the existing synthesizer report so the report endpoint carries it.
    report = dict(state.get("report") or {})
    report["compliance"] = readiness

    ctx.emit(
        "compliance",
        "node_end",
        {
            "overall_readiness": readiness["overall_readiness"],
            "frameworks_ready": f"{readiness['frameworks_ready']}/{readiness['frameworks_total']}",
        },
    )
    return {"report": report}
