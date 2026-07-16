"""Continuous-monitoring routes: schedule re-audits, track drift, trigger due runs."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import client_ip, get_current_user, rate_limit
from app.config import settings
from app.db import SessionLocal, get_db
from app.models import AuditRun, Monitor, Target, User
from app.schemas import MonitorCreate, MonitorOut
from app.security import audit_log
from app.workers.tasks import execute_audit

router = APIRouter(prefix="/monitors", tags=["monitors"])

_CADENCE = {"hourly": timedelta(hours=1), "daily": timedelta(days=1), "weekly": timedelta(weeks=1)}


def _now() -> datetime:
    return datetime.now(timezone.utc)


@router.get("", response_model=list[MonitorOut])
def list_monitors(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.execute(select(Monitor).where(Monitor.user_id == user.id).order_by(Monitor.id.desc())).scalars().all()
    return [MonitorOut.model_validate(m) for m in rows]


@router.post("", response_model=MonitorOut, status_code=status.HTTP_201_CREATED, dependencies=[Depends(rate_limit)])
def create_monitor(
    body: MonitorCreate,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MonitorOut:
    target = db.get(Target, body.target_id)
    if target is None or target.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Target not found")
    monitor = Monitor(
        user_id=user.id, target_id=target.id, cadence=body.cadence, mode=body.mode,
        active=True, next_due_at=_now(),  # first run is due immediately
    )
    db.add(monitor)
    db.commit()
    db.refresh(monitor)
    audit_log.record(db, "monitor.create", user_id=user.id, ip=client_ip(request), detail=f"target={target.id}")
    return MonitorOut.model_validate(monitor)


@router.delete("/{monitor_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_monitor(monitor_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> None:
    m = db.get(Monitor, monitor_id)
    if m is None or m.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Monitor not found")
    db.delete(m)
    db.commit()


def _run_monitor(db: Session, monitor: Monitor) -> dict:
    """Execute one monitored audit inline and record drift vs the previous score."""
    run = AuditRun(target_id=monitor.target_id, user_id=monitor.user_id, mode=monitor.mode, status="queued")
    db.add(run)
    db.commit()
    db.refresh(run)
    execute_audit(db, run.id)
    db.refresh(run)

    prev = monitor.last_score
    drift = None if prev is None or run.overall_score is None else round(run.overall_score - prev, 1)
    monitor.last_run_id = run.id
    monitor.last_score = run.overall_score
    monitor.last_drift = drift
    monitor.next_due_at = _now() + _CADENCE.get(monitor.cadence, timedelta(days=1))
    db.add(monitor)
    db.commit()

    alert = drift is not None and drift <= -settings.drift_alert_threshold
    return {"monitor_id": monitor.id, "run_id": run.id, "score": run.overall_score, "drift": drift, "alert": alert}


@router.post("/{monitor_id}/run")
def run_monitor_now(monitor_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    m = db.get(Monitor, monitor_id)
    if m is None or m.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Monitor not found")
    return _run_monitor(db, m)


@router.post("/run-due")
def run_due_monitors(x_cron_secret: str | None = Header(default=None)) -> dict:
    """Global cron trigger: run every active monitor whose next_due_at has passed.

    Protected by a shared secret header (X-Cron-Secret) so a GitHub Actions cron can
    call it without user auth. Disabled unless MONITOR_CRON_SECRET is configured.
    """
    if not settings.monitor_cron_secret or x_cron_secret != settings.monitor_cron_secret:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid cron secret")
    db = SessionLocal()
    results = []
    try:
        due = db.execute(
            select(Monitor).where(Monitor.active.is_(True), Monitor.next_due_at <= _now())
        ).scalars().all()
        for m in due:
            results.append(_run_monitor(db, m))
    finally:
        db.close()
    return {"ran": len(results), "results": results}
