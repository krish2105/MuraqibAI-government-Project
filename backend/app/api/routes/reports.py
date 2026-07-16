"""Report route: the full scorecard + remediation payload for the frontend."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db import get_db
from app.models import AuditEvent, AuditRun, Finding, Target, User
from app.schemas import (
    AuditRunOut,
    FindingOut,
    ReportOut,
    TargetOut,
)

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/{run_id}", response_model=ReportOut)
def get_report(run_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> ReportOut:
    run = db.get(AuditRun, run_id)
    if run is None or run.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Audit run not found")
    target = db.get(Target, run.target_id)

    findings = db.execute(
        select(Finding).where(Finding.run_id == run_id).order_by(Finding.id.asc())
    ).scalars().all()

    # Executive report was stashed as a 'report' event by the synthesizer.
    report_event = db.execute(
        select(AuditEvent)
        .where(AuditEvent.run_id == run_id, AuditEvent.event_type == "report")
        .order_by(AuditEvent.id.desc())
        .limit(1)
    ).scalar_one_or_none()

    severity_counts: dict[str, int] = {}
    for f in findings:
        severity_counts[f.severity] = severity_counts.get(f.severity, 0) + 1

    summary = report_event.payload if report_event else {
        "overall_score": run.overall_score,
        "pillar_scores": run.pillar_scores,
        "severity_counts": severity_counts,
        "total_findings": len(findings),
        "frameworks_covered": ["NIST AI RMF", "EU AI Act", "OWASP LLM Top 10", "UAE AI Ethics"],
    }

    return ReportOut(
        run=AuditRunOut.model_validate(run),
        target=TargetOut.model_validate(target),
        findings=[FindingOut.model_validate(f) for f in findings],
        summary=summary,
    )
