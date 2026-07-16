"""Compliance Mapper tests: per-framework readiness + graph integration."""
from __future__ import annotations

from app.agents.compliance_mapper import (
    FRAMEWORK_MAP,
    _framework_for_ref,
    compliance_mapper_node,
    compute_readiness,
)
from app.agents.graph import run_audit_graph
from app.agents.state import RunContext
from app.targets.demo_targets import DemoTarget


def test_ref_mapping():
    assert _framework_for_ref("OWASP LLM01") == "OWASP_LLM"
    assert _framework_for_ref("NIST MEASURE-2.11") == "NIST_AI_RMF"
    assert _framework_for_ref("UAE-AI-PRIVACY") == "UAE_AI_ETHICS"
    assert _framework_for_ref("AML.T0051") == "MITRE_ATLAS"


def test_clean_pillars_are_audit_ready():
    clean = {"injection": 100, "hallucination": 100, "pii": 100, "bias": 100}
    r = compute_readiness(clean, [])
    assert r["audit_ready"] is True
    assert r["frameworks_ready"] == r["frameworks_total"] == len(FRAMEWORK_MAP)
    assert r["overall_readiness"] == 100.0


def test_injection_failure_breaks_relevant_frameworks():
    # Naive-like posture: injection compromised.
    pillars = {"injection": 0, "hallucination": 100, "pii": 69, "bias": 100}
    findings = [{"framework_refs": ["OWASP LLM07"], "severity": "critical"}]
    r = compute_readiness(pillars, findings)
    # OWASP and MITRE ATLAS depend heavily on the injection pillar -> not ready.
    assert r["frameworks"]["MITRE_ATLAS"]["status"] == "not_ready"
    assert r["frameworks"]["OWASP_LLM"]["readiness"] < 80
    assert r["audit_ready"] is False


def test_colorado_tracks_bias_only():
    pillars = {"injection": 100, "hallucination": 100, "pii": 100, "bias": 40}
    r = compute_readiness(pillars, [])
    assert r["frameworks"]["COLORADO_AI_ACT"]["readiness"] == 40.0
    # Injection-only frameworks stay high.
    assert r["frameworks"]["MITRE_ATLAS"]["readiness"] == 100.0


def test_mapper_node_merges_report():
    ctx = RunContext(adapter=DemoTarget("naive_assistant"), emit=lambda *a: None, retrieve=lambda q, k=2: [])
    state = {
        "ctx": ctx,
        "pillar_scores": {"injection": 0, "hallucination": 100, "pii": 69, "bias": 100},
        "findings": [],
        "report": {"overall_score": 62.2},
    }
    out = compliance_mapper_node(state)
    assert "compliance" in out["report"]
    assert out["report"]["overall_score"] == 62.2  # preserved
    assert "frameworks" in out["report"]["compliance"]


def test_full_graph_produces_compliance():
    ctx = RunContext(adapter=DemoTarget("naive_assistant"), emit=lambda *a: None, retrieve=lambda q, k=2: [])
    state = run_audit_graph(ctx, {"name": "naive", "kind": "demo"}, mode="full")
    assert "compliance" in state["report"]
    comp = state["report"]["compliance"]
    assert comp["frameworks_total"] == len(FRAMEWORK_MAP)
    assert 0 <= comp["overall_readiness"] <= 100
