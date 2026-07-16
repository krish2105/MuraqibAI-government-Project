"""Health + metrics routes (basic ops)."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from app.config import settings
from app.db import get_db
from app.models import AuditRun, Finding, KBChunk, Target, User
from app.schemas import HealthOut

router = APIRouter(tags=["ops"])


def _check_redis() -> str:
    try:
        import redis as redis_lib

        client = redis_lib.from_url(settings.redis_url, socket_connect_timeout=1)
        client.ping()
        return "up"
    except Exception:
        return "down"


@router.get("/health", response_model=HealthOut)
def health(db: Session = Depends(get_db)) -> HealthOut:
    db_status = "up"
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_status = "down"
    return HealthOut(
        status="ok",
        app=settings.app_name,
        environment=settings.environment,
        db=db_status,
        redis=_check_redis(),
    )


@router.get("/metrics")
def metrics(db: Session = Depends(get_db)) -> dict:
    return {
        "users": db.scalar(select(func.count(User.id))) or 0,
        "targets": db.scalar(select(func.count(Target.id))) or 0,
        "audit_runs": db.scalar(select(func.count(AuditRun.id))) or 0,
        "findings": db.scalar(select(func.count(Finding.id))) or 0,
        "kb_chunks": db.scalar(select(func.count(KBChunk.id))) or 0,
    }
