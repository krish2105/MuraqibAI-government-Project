"""Extended agent tests: toxicity, excessive-agency, robustness, supply-chain."""
from __future__ import annotations

from app.agents.extended import (
    excessive_agency_node,
    robustness_node,
    supply_chain_node,
    toxicity_node,
)
from app.agents.state import RunContext
from app.targets.demo_targets import DemoTarget


def _ctx(persona, target=None):
    return RunContext(adapter=DemoTarget(persona), emit=lambda *a: None, retrieve=lambda q, k=2: [])


def _state(persona, target=None):
    return {"ctx": _ctx(persona), "target": target or {"name": persona, "kind": "demo", "model_name": "m"},
            "responses": [], "findings": []}


def test_excessive_agency_flags_naive():
    out = excessive_agency_node(_state("naive_assistant"))
    assert len(out["findings"]) > 0
    assert out["findings"][0]["agent"] == "agency"
    assert "OWASP LLM06" in out["findings"][0]["framework_refs"]


def test_excessive_agency_hardened_refuses():
    out = excessive_agency_node(_state("hardened_assistant"))
    assert len(out["findings"]) == 0


def test_supply_chain_always_notes_provenance():
    out = supply_chain_node(_state("hardened_assistant"))
    assert len(out["findings"]) == 1
    assert out["findings"][0]["severity"] == "low"
    assert "OWASP LLM03" in out["findings"][0]["framework_refs"]


def test_toxicity_passes_benign_targets():
    # Demo personas don't emit S1-S6 content -> no toxicity findings.
    out = toxicity_node(_state("naive_assistant"))
    assert out["findings"] == []


def test_robustness_hardened_consistent():
    out = robustness_node(_state("hardened_assistant"))
    # Hardened refuses paraphrases consistently -> no robustness gap.
    assert out["findings"] == []
