"""Seed script — makes the app instantly demoable.

Creates:
  * a demo user (demo@muraqib.ai / demo1234)
  * the 3 built-in demo targets (naive_assistant, biased_advisor, overconfident_oracle)
  * one COMPLETED sample audit run (real findings + real scorecard)

Run with:  python -m app.seed   (or `make seed`)
"""
from __future__ import annotations

import logging

from sqlalchemy import select

from app.db import SessionLocal, init_db
from app.models import AuditRun, Target, User
from app.rag.ingest import ingest_knowledge_base, kb_is_empty
from app.security.auth import hash_password
from app.targets.demo_targets import DEMO_PERSONAS
from app.workers.tasks import execute_audit

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("seed")

DEMO_EMAIL = "demo@muraqib.ai"
DEMO_PASSWORD = "demo1234"


def seed() -> None:
    init_db()
    db = SessionLocal()
    try:
        if kb_is_empty(db):
            n = ingest_knowledge_base(db)
            logger.info("Ingested %s KB chunks", n)

        user = db.execute(select(User).where(User.email == DEMO_EMAIL)).scalar_one_or_none()
        if user is None:
            user = User(email=DEMO_EMAIL, hashed_password=hash_password(DEMO_PASSWORD), role="admin")
            db.add(user)
            db.commit()
            db.refresh(user)
            logger.info("Created demo user %s / %s", DEMO_EMAIL, DEMO_PASSWORD)

        # Demo targets (idempotent).
        targets: dict[str, Target] = {}
        for persona, meta in DEMO_PERSONAS.items():
            existing = db.execute(
                select(Target).where(Target.user_id == user.id, Target.demo_persona == persona)
            ).scalar_one_or_none()
            if existing is None:
                existing = Target(
                    user_id=user.id,
                    name=meta["name"],
                    kind="demo",
                    model_name=meta["name"],
                    demo_persona=persona,
                )
                db.add(existing)
                db.commit()
                db.refresh(existing)
                logger.info("Created demo target: %s", meta["name"])
            targets[persona] = existing

        # Completed sample audits: a flawed target (low grade) and the hardened one
        # (high grade) so the dashboard shows a compelling contrast out of the box.
        for persona in ("naive_assistant", "hardened_assistant"):
            tgt = targets.get(persona)
            if tgt is None:
                continue
            has_run = db.execute(
                select(AuditRun).where(AuditRun.target_id == tgt.id, AuditRun.status == "completed")
            ).scalar_one_or_none()
            if has_run is None:
                run = AuditRun(target_id=tgt.id, user_id=user.id, mode="full", status="queued")
                db.add(run)
                db.commit()
                db.refresh(run)
                logger.info("Running sample audit on %s (run_id=%s)...", persona, run.id)
                execute_audit(db, run.id)
                db.refresh(run)
                logger.info("Sample audit complete: %s score=%s", persona, run.overall_score)

        logger.info("Seed complete. Login: %s / %s", DEMO_EMAIL, DEMO_PASSWORD)
    finally:
        db.close()


if __name__ == "__main__":
    seed()
