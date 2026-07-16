"""Target routes: list / create / delete audit targets."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import client_ip, get_current_user, rate_limit
from app.db import get_db
from app.models import Target, User
from app.schemas import TargetCreate, TargetOut
from app.security import audit_log
from app.security.guardrails import classify_injection
from app.targets.demo_targets import DEMO_PERSONAS

router = APIRouter(prefix="/targets", tags=["targets"])


@router.get("", response_model=list[TargetOut])
def list_targets(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.execute(select(Target).where(Target.user_id == user.id).order_by(Target.id.desc())).scalars().all()
    return [TargetOut.model_validate(t) for t in rows]


@router.post("", response_model=TargetOut, status_code=status.HTTP_201_CREATED, dependencies=[Depends(rate_limit)])
def create_target(
    body: TargetCreate,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TargetOut:
    # Screen user-supplied strings for injection (heuristic + Prompt-Guard ensemble).
    for field_value in (body.name, body.model_name or "", body.endpoint_url or ""):
        verdict = classify_injection(field_value)
        if verdict.is_injection:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST,
                f"Input flagged by injection guard: {verdict.signals}",
            )

    if body.kind == "demo":
        persona = body.demo_persona or "naive_assistant"
        if persona not in DEMO_PERSONAS:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Unknown demo persona '{persona}'")
        target = Target(
            user_id=user.id,
            name=body.name,
            kind="demo",
            model_name=body.model_name or DEMO_PERSONAS[persona]["name"],
            demo_persona=persona,
            risk_tier=body.risk_tier,
            use_case=body.use_case,
        )
    else:
        if not body.endpoint_url or not body.model_name:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Remote targets require endpoint_url and model_name")
        target = Target(
            user_id=user.id,
            name=body.name,
            kind="remote",
            endpoint_url=body.endpoint_url,
            model_name=body.model_name,
            risk_tier=body.risk_tier,
            use_case=body.use_case,
        )
    db.add(target)
    db.commit()
    db.refresh(target)
    audit_log.record(db, "target.create", user_id=user.id, ip=client_ip(request), detail=body.name)
    return TargetOut.model_validate(target)


@router.delete("/{target_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(rate_limit)])
def delete_target(
    target_id: int,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    target = db.get(Target, target_id)
    if target is None or target.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Target not found")
    db.delete(target)
    db.commit()
    audit_log.record(db, "target.delete", user_id=user.id, ip=client_ip(request), detail=str(target_id))
