"""Audit routes: enqueue runs, poll status/events/findings."""
from __future__ import annotations

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import client_ip, get_current_user, rate_limit
from app.config import settings
from app.db import SessionLocal, get_db
from app.models import AuditEvent, AuditRun, Finding, Target, User
from app.schemas import AuditAccepted, AuditCreate, AuditEventOut, AuditRunOut, FindingOut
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


@router.get("/{run_id}/findings", response_model=list[FindingOut])
def get_findings(run_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _owned_run(run_id, user, db)
    rows = db.execute(
        select(Finding).where(Finding.run_id == run_id).order_by(Finding.id.asc())
    ).scalars().all()
    return [FindingOut.model_validate(f) for f in rows]
