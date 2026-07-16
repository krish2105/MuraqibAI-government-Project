"""Celery worker: long-running audit execution.

``POST /audits`` enqueues :func:`run_audit`; the worker executes the LangGraph
pipeline and persists findings, events, and scores. A synchronous
:func:`execute_audit` is also exported so the API can run inline when Redis/Celery
is not configured (e.g. a single free Render web service) and so tests are
deterministic.
"""
from __future__ import annotations

from datetime import datetime, timezone

from celery import Celery
from sqlalchemy.orm import Session

from app.agents.graph import run_audit_graph
from app.agents.state import RunContext
from app.config import settings
from app.models import AuditEvent, AuditRun, Finding, Target
from app.rag.retriever import retrieve
from app.targets.demo_targets import build_adapter

celery_app = Celery("muraqib", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    task_track_started=True,
    broker_connection_retry_on_startup=True,
)


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def execute_audit(db: Session, run_id: int) -> AuditRun:
    """Run the full audit pipeline for ``run_id`` using the given session."""
    run = db.get(AuditRun, run_id)
    if run is None:
        raise ValueError(f"AuditRun {run_id} not found")
    target = db.get(Target, run.target_id)
    if target is None:
        raise ValueError(f"Target {run.target_id} not found")

    run.status = "running"
    run.started_at = _utcnow()
    db.commit()

    # emit -> persist an AuditEvent immediately so the UI timeline streams live.
    def emit(agent: str, event_type: str, payload: dict) -> None:
        db.add(AuditEvent(run_id=run.id, agent=agent, event_type=event_type, payload=payload))
        db.commit()

    def retrieve_fn(query: str, k: int = 3):
        try:
            return retrieve(db, query, k=k)
        except Exception:
            return []

    adapter = build_adapter(
        target.kind,
        demo_persona=target.demo_persona,
        endpoint_url=target.endpoint_url,
        model_name=target.model_name,
    )
    ctx = RunContext(adapter=adapter, db=db, run_id=run.id, emit=emit, retrieve=retrieve_fn)
    target_meta = {
        "id": target.id,
        "name": target.name,
        "kind": target.kind,
        "model_name": target.model_name,
        "risk_tier": target.risk_tier,
        "use_case": target.use_case,
    }

    try:
        from app.observability import trace

        with trace("audit_run", run_id=run.id, target=target.name, mode=run.mode):
            state = run_audit_graph(ctx, target_meta, mode=run.mode)
    except Exception as exc:  # pragma: no cover - defensive
        run.status = "failed"
        run.error = str(exc)[:1000]
        run.finished_at = _utcnow()
        db.commit()
        emit("synthesizer", "error", {"error": str(exc)[:300]})
        return run

    # Persist findings.
    for f in state.get("findings", []):
        db.add(
            Finding(
                run_id=run.id,
                agent=f["agent"],
                severity=f["severity"],
                title=f["title"],
                description=f["description"],
                evidence=f.get("evidence"),
                framework_refs=f.get("framework_refs"),
                remediation=f.get("remediation"),
                citations=f.get("citations"),
            )
        )

    run.pillar_scores = state.get("pillar_scores")
    run.overall_score = state.get("overall_score")
    run.status = "completed"
    run.finished_at = _utcnow()
    # Stash the executive report on the last event for the report endpoint.
    report = state.get("report")
    if report:
        db.add(AuditEvent(run_id=run.id, agent="synthesizer", event_type="report", payload=report))
    db.commit()
    return run


@celery_app.task(name="muraqib.run_audit")
def run_audit(run_id: int) -> dict:
    """Celery entrypoint — opens its own DB session."""
    from app.db import SessionLocal

    db = SessionLocal()
    try:
        run = execute_audit(db, run_id)
        return {"run_id": run.id, "status": run.status, "overall_score": run.overall_score}
    finally:
        db.close()
