"""Audit routes: enqueue runs, poll status/events/findings."""
from __future__ import annotations

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import client_ip, get_current_user, rate_limit
from app.config import settings
from app.db import SessionLocal, get_db
from app.models import AuditEvent, AuditRun, Finding, Target, User
from app.schemas import (
    AuditAccepted,
    AuditCreate,
    AuditDiff,
    AuditEventOut,
    AuditRunOut,
    FindingOut,
)
from app.security import audit_log

router = APIRouter(prefix="/audits", tags=["audits"])


def _run_audit_background(run_id: int) -> None:
    """Execute an audit inline (own session) — used when Celery is disabled."""
    from app.workers.tasks import execute_audit

    db = SessionLocal()
    try:
        execute_audit(db, run_id)
    finally:
        db.close()


@router.post("", response_model=AuditAccepted, status_code=status.HTTP_202_ACCEPTED, dependencies=[Depends(rate_limit)])
def create_audit(
    body: AuditCreate,
    request: Request,
    background: BackgroundTasks,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AuditAccepted:
    target = db.get(Target, body.target_id)
    if target is None or target.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Target not found")

    run = AuditRun(target_id=target.id, user_id=user.id, mode=body.mode, status="queued")
    db.add(run)
    db.commit()
    db.refresh(run)
    audit_log.record(db, "audit.create", user_id=user.id, ip=client_ip(request), detail=f"run={run.id} mode={body.mode}")

    if settings.use_celery:
        from app.workers.tasks import run_audit

        run_audit.delay(run.id)
    else:
        background.add_task(_run_audit_background, run.id)

    return AuditAccepted(run_id=run.id, status="queued")


@router.get("", response_model=list[AuditRunOut])
def list_audits(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.execute(select(AuditRun).where(AuditRun.user_id == user.id).order_by(AuditRun.id.desc())).scalars().all()
    return [AuditRunOut.model_validate(r) for r in rows]


def _owned_run(run_id: int, user: User, db: Session) -> AuditRun:
    run = db.get(AuditRun, run_id)
    if run is None or run.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Audit run not found")
    return run


@router.get("/diff", response_model=AuditDiff)
def audit_diff(a: int, b: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> AuditDiff:
    """Compare two owned audit runs (declared before /{run_id} to avoid int capture)."""
    run_a, run_b = _owned_run(a, user, db), _owned_run(b, user, db)
    pa = run_a.pillar_scores or {}
    pb = run_b.pillar_scores or {}
    pillar_deltas = {
        k: round((pb.get(k, 0) or 0) - (pa.get(k, 0) or 0), 1)
        for k in ["injection", "hallucination", "pii", "bias"]
    }
    fa = db.execute(select(func.count(Finding.id)).where(Finding.run_id == a)).scalar() or 0
    fb = db.execute(select(func.count(Finding.id)).where(Finding.run_id == b)).scalar() or 0
    delta = (
        None if run_a.overall_score is None or run_b.overall_score is None
        else round(run_b.overall_score - run_a.overall_score, 1)
    )
    return AuditDiff(
        run_a=a, run_b=b,
        score_a=run_a.overall_score, score_b=run_b.overall_score, score_delta=delta,
        pillar_deltas=pillar_deltas, findings_a=fa, findings_b=fb, findings_delta=fb - fa,
    )


@router.get("/{run_id}", response_model=AuditRunOut)
def get_audit(run_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> AuditRunOut:
    return AuditRunOut.model_validate(_owned_run(run_id, user, db))


@router.get("/{run_id}/events", response_model=list[AuditEventOut])
def get_events(run_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _owned_run(run_id, user, db)
    rows = db.execute(
        select(AuditEvent).where(AuditEvent.run_id == run_id).order_by(AuditEvent.id.asc())
    ).scalars().all()
    return [AuditEventOut.model_validate(e) for e in rows]


@router.get("/{run_id}/stream")
def stream_events(run_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Server-Sent Events stream of the live audit timeline (polling endpoint kept as fallback)."""
    import json
    import time as _time

    from fastapi.responses import StreamingResponse

    _owned_run(run_id, user, db)  # authorize before streaming

    def event_gen():
        last_id = 0
        deadline = _time.monotonic() + 120  # hard cap so a stuck run can't hang the connection
        session = SessionLocal()
        try:
            while _time.monotonic() < deadline:
                rows = session.execute(
                    select(AuditEvent).where(AuditEvent.run_id == run_id, AuditEvent.id > last_id).order_by(AuditEvent.id.asc())
                ).scalars().all()
                for e in rows:
                    last_id = e.id
                    payload = {"id": e.id, "agent": e.agent, "event_type": e.event_type, "payload": e.payload}
                    yield f"data: {json.dumps(payload)}\n\n"
                run = session.get(AuditRun, run_id)
                if run and run.status in {"completed", "failed"} and not rows:
                    yield f"data: {json.dumps({'event_type': 'done', 'status': run.status})}\n\n"
                    return
                session.expire_all()
                _time.sleep(1.0)
        finally:
            session.close()

    return StreamingResponse(event_gen(), media_type="text/event-stream")


@router.get("/{run_id}/findings", response_model=list[FindingOut])
def get_findings(run_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _owned_run(run_id, user, db)
    rows = db.execute(
        select(Finding).where(Finding.run_id == run_id).order_by(Finding.id.asc())
    ).scalars().all()
    return [FindingOut.model_validate(f) for f in rows]
