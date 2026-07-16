"""Report routes: scorecard payload, server-side PDF, and read-only share links."""
from __future__ import annotations

import secrets

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import client_ip, get_current_user
from app.db import get_db
from app.models import AuditEvent, AuditRun, Finding, Target, User
from app.reporting.pdf import build_report_pdf
from app.schemas import AuditRunOut, FindingOut, ReportOut, TargetOut
from app.security import audit_log

router = APIRouter(prefix="/reports", tags=["reports"])


def _assemble_report(run: AuditRun, db: Session) -> ReportOut:
    target = db.get(Target, run.target_id)
    findings = db.execute(
        select(Finding).where(Finding.run_id == run.id).order_by(Finding.id.asc())
    ).scalars().all()

    report_event = db.execute(
        select(AuditEvent)
        .where(AuditEvent.run_id == run.id, AuditEvent.event_type == "report")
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


def _owned_run(run_id: int, user: User, db: Session) -> AuditRun:
    run = db.get(AuditRun, run_id)
    if run is None or run.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Audit run not found")
    return run


@router.get("/shared/{token}", response_model=ReportOut)
def get_shared_report(token: str, db: Session = Depends(get_db)) -> ReportOut:
    """Public, read-only report access via an opaque share token (no auth).

    Declared before /{run_id} so the literal 'shared' segment isn't captured as an int id.
    """
    run = db.execute(select(AuditRun).where(AuditRun.share_token == token)).scalar_one_or_none()
    if run is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Shared report not found")
    return _assemble_report(run, db)


@router.get("/{run_id}", response_model=ReportOut)
def get_report(run_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> ReportOut:
    return _assemble_report(_owned_run(run_id, user, db), db)


@router.get("/{run_id}/pdf")
def get_report_pdf(run_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> Response:
    report = _assemble_report(_owned_run(run_id, user, db), db)
    pdf_bytes = build_report_pdf(report.model_dump())
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="muraqib-report-{run_id}.pdf"'},
    )


@router.post("/{run_id}/share")
def share_report(
    run_id: int,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    run = _owned_run(run_id, user, db)
    if not run.share_token:
        run.share_token = secrets.token_urlsafe(24)
        db.add(run)
        db.commit()
        db.refresh(run)
        audit_log.record(db, "report.share", user_id=user.id, ip=client_ip(request), detail=f"run={run_id}")
    return {"token": run.share_token, "path": f"/reports/shared/{run.share_token}"}


@router.delete("/{run_id}/share", status_code=status.HTTP_204_NO_CONTENT)
def unshare_report(
    run_id: int,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    run = _owned_run(run_id, user, db)
    run.share_token = None
    db.add(run)
    db.commit()
    audit_log.record(db, "report.unshare", user_id=user.id, ip=client_ip(request), detail=f"run={run_id}")
