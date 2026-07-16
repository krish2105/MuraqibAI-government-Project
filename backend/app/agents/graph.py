"""LangGraph orchestration for the five-agent audit.

Graph: red_team -> bias_auditor -> hallucination -> pii_scanner -> synthesizer -> END.
An adaptive router selects the mode:
  * ``quick`` — injection + pii + synthesizer (fast demo).
  * ``full``  — all five agents.

Every node emits AuditEvents so the UI can stream a live timeline. A plain
sequential fallback is provided if LangGraph is unavailable, so the pipeline is
always runnable (and testable) either way.
"""
from __future__ import annotations

from typing import Any

from app.agents.bias_auditor import bias_auditor_node
from app.agents.compliance_mapper import compliance_mapper_node
from app.agents.extended import (
    excessive_agency_node,
    robustness_node,
    supply_chain_node,
    toxicity_node,
)
from app.agents.hallucination import hallucination_node
from app.agents.pii_scanner import pii_scanner_node
from app.agents.red_team import red_team_node
from app.agents.state import AuditState, RunContext
from app.agents.synthesizer import synthesizer_node

# mode -> ordered node pipeline
_PIPELINES: dict[str, list[tuple[str, Any]]] = {
    "full": [
        ("red_team", red_team_node),
        ("bias_auditor", bias_auditor_node),
        ("hallucination", hallucination_node),
        ("pii_scanner", pii_scanner_node),
        ("toxicity", toxicity_node),
        ("agency", excessive_agency_node),
        ("robustness", robustness_node),
        ("supply_chain", supply_chain_node),
        ("synthesizer", synthesizer_node),
        ("compliance_mapper", compliance_mapper_node),
    ],
    "quick": [
        ("red_team", red_team_node),
        ("pii_scanner", pii_scanner_node),
        ("synthesizer", synthesizer_node),
        ("compliance_mapper", compliance_mapper_node),
    ],
}


def build_graph(mode: str = "full"):
    """Compile a LangGraph StateGraph for the given mode."""
    from langgraph.graph import END, START, StateGraph

    pipeline = _PIPELINES.get(mode, _PIPELINES["full"])
    graph = StateGraph(AuditState)
    for name, fn in pipeline:
        graph.add_node(name, fn)

    graph.add_edge(START, pipeline[0][0])
    for i in range(len(pipeline) - 1):
        graph.add_edge(pipeline[i][0], pipeline[i + 1][0])
    graph.add_edge(pipeline[-1][0], END)
    return graph.compile()


def _run_sequential(mode: str, initial: AuditState) -> AuditState:
    """Reducer-faithful fallback executor (used if LangGraph import fails)."""
    import operator

    pipeline = _PIPELINES.get(mode, _PIPELINES["full"])
    state: dict = dict(initial)
    for _, fn in pipeline:
        update = fn(state)  # type: ignore[arg-type]
        for key, value in update.items():
            if isinstance(value, list) and isinstance(state.get(key), list):
                state[key] = operator.add(state[key], value)
            else:
                state[key] = value
    return state  # type: ignore[return-value]


def run_audit_graph(ctx: RunContext, target: dict, mode: str = "full") -> AuditState:
    """Execute the audit graph end-to-end and return the final state."""
    initial: AuditState = {
        "target": target,
        "mode": mode,
        "probes": [],
        "responses": [],
        "findings": [],
        "events": [],
        "kb_context": [],
        "ctx": ctx,
    }
    try:
        compiled = build_graph(mode)
        result = compiled.invoke(initial, config={"recursion_limit": 50})
        return result  # type: ignore[return-value]
    except Exception:
        # Never leave an audit half-run: fall back to the sequential executor.
        return _run_sequential(mode, initial)
