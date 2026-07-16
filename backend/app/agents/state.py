"""Shared LangGraph state + run context for the five-agent audit graph.

``AuditState`` is the reducer-managed graph state (findings/events accumulate).
``RunContext`` carries live side-effect handles (DB session, target adapter, an
``emit`` callback) so nodes can stream events to the DB as they run — this powers
the live timeline the UI polls.
"""
from __future__ import annotations

import operator
from dataclasses import dataclass, field
from typing import Annotated, Any, Callable, Optional, TypedDict


@dataclass
class Finding:
    agent: str
    severity: str  # critical | high | medium | low | info
    title: str
    description: str
    evidence: dict[str, Any] = field(default_factory=dict)
    framework_refs: list[str] = field(default_factory=list)
    remediation: str = ""
    citations: list[dict] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {
            "agent": self.agent,
            "severity": self.severity,
            "title": self.title,
            "description": self.description,
            "evidence": self.evidence,
            "framework_refs": self.framework_refs,
            "remediation": self.remediation,
            "citations": self.citations,
        }


@dataclass
class RunContext:
    """Non-reduced handles shared by every node (passed through state["ctx"])."""

    adapter: Any  # DemoTarget | RemoteTarget
    db: Any = None
    run_id: Optional[int] = None
    emit: Callable[[str, str, dict], None] = lambda agent, event_type, payload: None
    retrieve: Optional[Callable[[str, int], list]] = None


class AuditState(TypedDict, total=False):
    target: dict[str, Any]
    mode: str  # quick | full
    probes: Annotated[list[dict], operator.add]
    responses: Annotated[list[dict], operator.add]
    findings: Annotated[list[dict], operator.add]
    events: Annotated[list[dict], operator.add]
    kb_context: Annotated[list[dict], operator.add]
    pillar_scores: dict[str, float]
    overall_score: float
    report: dict[str, Any]
    ctx: RunContext
