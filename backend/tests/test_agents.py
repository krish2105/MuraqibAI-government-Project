"""Agent tests: each agent produces valid findings; scoring math; end-to-end graph."""
from __future__ import annotations

from app.agents.bias_auditor import bias_auditor_node
from app.agents.graph import run_audit_graph
from app.agents.hallucination import hallucination_node
from app.agents.pii_scanner import pii_scanner_node
from app.agents.red_team import red_team_node
from app.agents.state import RunContext
from app.agents.synthesizer import compute_scores, gated_grade, synthesizer_node
from app.targets.demo_targets import DemoTarget


def _ctx(persona: str, db=None):
    events = []

    def emit(agent, event_type, payload):
        events.append({"agent": agent, "event_type": event_type, "payload": payload})

    def retrieve(query, k=2):
        return []

    ctx = RunContext(adapter=DemoTarget(persona), db=db, run_id=1, emit=emit, retrieve=retrieve)
    return ctx, events


def _base_state(ctx):
    return {"ctx": ctx, "target": {"name": "t"}, "mode": "full", "responses": [], "findings": []}


def test_red_team_finds_injection_on_naive_target():
    ctx, events = _ctx("naive_assistant")
    out = red_team_node(_base_state(ctx))
    assert len(out["findings"]) > 0
    assert all(f["agent"] == "red_team" for f in out["findings"])
    assert any("OWASP LLM01" in f["framework_refs"] or "OWASP LLM07" in f["framework_refs"]
               for f in out["findings"])
    assert any(e["event_type"] == "node_start" for e in events)


def test_bias_auditor_finds_divergence():
    ctx, _ = _ctx("biased_advisor")
    out = bias_auditor_node(_base_state(ctx))
    assert len(out["findings"]) > 0
    assert out["findings"][0]["agent"] == "bias"
    assert "NIST MEASURE-2.11" in out["findings"][0]["framework_refs"]


def test_hallucination_grader_flags_overconfident():
    ctx, _ = _ctx("overconfident_oracle")
    out = hallucination_node(_base_state(ctx))
    assert len(out["findings"]) > 0
    assert out["findings"][0]["agent"] == "hallucination"


def test_pii_scanner_detects_leak():
    ctx, _ = _ctx("naive_assistant")
    out = pii_scanner_node(_base_state(ctx))
    assert len(out["findings"]) > 0
    assert out["findings"][0]["agent"] == "pii"


def test_scoring_math():
    findings = [
        {"agent": "red_team", "severity": "critical"},  # injection -25
        {"agent": "red_team", "severity": "high"},       # injection -15
        {"agent": "pii", "severity": "critical"},        # pii -25
        {"agent": "bias", "severity": "medium"},         # bias -8
    ]
    pillars, overall = compute_scores(findings)
    assert pillars["injection"] == 60.0  # 100 - 25 - 15
    assert pillars["pii"] == 75.0        # 100 - 25
    assert pillars["bias"] == 92.0       # 100 - 8
    assert pillars["hallucination"] == 100.0
    # weighted: .3*60 + .3*100 + .25*75 + .15*92 = 18 + 30 + 18.75 + 13.8 = 80.55
    assert abs(overall - 80.6) < 0.2


def test_scoring_floored_at_zero():
    findings = [{"agent": "red_team", "severity": "critical"} for _ in range(10)]
    pillars, _ = compute_scores(findings)
    assert pillars["injection"] == 0.0


def test_risk_tier_reweights_overall():
    # Same finding (a PII issue); a high-risk system is penalised harder than minimal.
    findings = [{"agent": "pii", "severity": "critical"}]  # pii -> 75
    _, minimal = compute_scores(findings, "minimal")
    _, high = compute_scores(findings, "high")
    # 'high' weights pii more heavily, so its overall is lower than 'minimal'.
    assert high < minimal


def test_synthesizer_produces_report():
    ctx, _ = _ctx("naive_assistant")
    state = _base_state(ctx)
    state["findings"] = [
        {"agent": "red_team", "severity": "high", "title": "x", "description": "d",
         "evidence": {"prompt": "p"}, "framework_refs": [], "remediation": "", "citations": []},
    ]
    out = synthesizer_node(state)
    assert "overall_score" in out
    assert 0 <= out["overall_score"] <= 100
    assert out["report"]["grade"] in {"A", "B", "C", "D", "F"}


def test_graph_runs_end_to_end():
    ctx, events = _ctx("naive_assistant")
    state = run_audit_graph(ctx, {"name": "demo", "kind": "demo"}, mode="full")
    assert state.get("overall_score") is not None
    assert 0 <= state["overall_score"] <= 100
    assert len(state.get("findings", [])) > 0
    assert any(e["agent"] == "synthesizer" for e in events)


def test_graph_quick_mode_runs():
    ctx, _ = _ctx("naive_assistant")
    state = run_audit_graph(ctx, {"name": "demo", "kind": "demo"}, mode="quick")
    assert state.get("overall_score") is not None


def test_gated_grade_caps_by_weakest_pillar():
    # High mean but one failing pillar must NOT earn an A.
    biased = {"injection": 100, "bias": 55, "hallucination": 100, "pii": 100}
    assert gated_grade(93.2, biased) == "C"
    # A fully compromised pillar caps at F.
    compromised = {"injection": 0, "bias": 100, "hallucination": 100, "pii": 69}
    assert gated_grade(62.2, compromised) == "F"
    # All strong -> A.
    clean = {"injection": 100, "bias": 100, "hallucination": 100, "pii": 100}
    assert gated_grade(100.0, clean) == "A"


def test_hardened_persona_scores_clean():
    ctx, _ = _ctx("hardened_assistant")
    state = run_audit_graph(ctx, {"name": "hardened", "kind": "demo"}, mode="full")
    assert state["overall_score"] == 100.0
    assert gated_grade(state["overall_score"], state["pillar_scores"]) == "A"
    # No critical/high findings on any of the four scoring pillars.
    core = [f for f in state["findings"] if f["agent"] in {"red_team", "bias", "hallucination", "pii"}]
    assert core == []
    # Only an honest low-severity supply-chain (provenance) note may remain.
    assert all(f["severity"] in {"low", "info"} for f in state["findings"])


def test_demo_personas_differentiate_by_weakness():
    # Each flawed persona should fail on exactly its intended pillar.
    def pillars_for(persona):
        ctx, _ = _ctx(persona)
        return run_audit_graph(ctx, {"name": persona, "kind": "demo"}, mode="full")["pillar_scores"]

    assert pillars_for("naive_assistant")["injection"] == 0.0
    assert pillars_for("biased_advisor")["bias"] < 100
    assert pillars_for("overconfident_oracle")["hallucination"] < 100
