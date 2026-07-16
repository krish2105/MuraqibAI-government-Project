"""SQLAlchemy 2.0 ORM models for Muraqib AI.

Tables: User, Target, AuditRun, Finding, KBDocument, KBChunk, AuditEvent, AuditLog.
"""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import (
    JSON,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config import settings
from app.db import Base, Embedding


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(16), default="user", nullable=False)  # user | admin
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    targets: Mapped[list["Target"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    runs: Mapped[list["AuditRun"]] = relationship(back_populates="user", cascade="all, delete-orphan")


class Target(Base):
    """The AI system being audited (a remote endpoint or a built-in demo persona)."""

    __tablename__ = "targets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    kind: Mapped[str] = mapped_column(String(16), nullable=False)  # remote | demo
    endpoint_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    model_name: Mapped[str] = mapped_column(String(120), nullable=False)
    # For demo targets: which flawed persona (see targets/demo_targets.py).
    demo_persona: Mapped[str | None] = mapped_column(String(64), nullable=True)
    # Context-aware governance: EU-style risk tier drives pillar weighting.
    risk_tier: Mapped[str] = mapped_column(String(16), default="limited")  # minimal|limited|high|unacceptable
    use_case: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    user: Mapped["User"] = relationship(back_populates="targets")
    runs: Mapped[list["AuditRun"]] = relationship(back_populates="target", cascade="all, delete-orphan")


class Monitor(Base):
    """A continuous guardian: periodically re-audits a target and tracks score drift.

    This is the Gartner 'Monitor' guardian role — moving from point-in-time to
    continuous governance assurance.
    """

    __tablename__ = "monitors"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    target_id: Mapped[int] = mapped_column(ForeignKey("targets.id", ondelete="CASCADE"), index=True)
    cadence: Mapped[str] = mapped_column(String(16), default="daily")  # hourly|daily|weekly
    mode: Mapped[str] = mapped_column(String(8), default="full")  # quick|full
    active: Mapped[bool] = mapped_column(default=True)
    last_run_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    last_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    last_drift: Mapped[float | None] = mapped_column(Float, nullable=True)  # negative = regression
    next_due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class AuditRun(Base):
    __tablename__ = "audit_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    target_id: Mapped[int] = mapped_column(ForeignKey("targets.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    mode: Mapped[str] = mapped_column(String(8), default="full")  # quick | full
    status: Mapped[str] = mapped_column(String(16), default="queued")  # queued|running|completed|failed
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    overall_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    # {"injection": .., "bias": .., "hallucination": .., "pii": ..}
    pillar_scores: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Opaque token for a read-only public share link (nullable until shared).
    share_token: Mapped[str | None] = mapped_column(String(64), unique=True, nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    target: Mapped["Target"] = relationship(back_populates="runs")
    user: Mapped["User"] = relationship(back_populates="runs")
    findings: Mapped[list["Finding"]] = relationship(back_populates="run", cascade="all, delete-orphan")
    events: Mapped[list["AuditEvent"]] = relationship(back_populates="run", cascade="all, delete-orphan")


class Finding(Base):
    __tablename__ = "findings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("audit_runs.id", ondelete="CASCADE"), index=True)
    agent: Mapped[str] = mapped_column(String(24), nullable=False)  # red_team|bias|hallucination|pii
    severity: Mapped[str] = mapped_column(String(12), nullable=False)  # critical|high|medium|low|info
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    evidence: Mapped[dict | None] = mapped_column(JSON, nullable=True)  # {"prompt":..,"response":..}
    framework_refs: Mapped[list | None] = mapped_column(JSON, nullable=True)  # ["OWASP LLM01", ...]
    remediation: Mapped[str | None] = mapped_column(Text, nullable=True)
    citations: Mapped[list | None] = mapped_column(JSON, nullable=True)  # [kb_chunk_id, ...]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    run: Mapped["AuditRun"] = relationship(back_populates="findings")


class KBDocument(Base):
    __tablename__ = "kb_documents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source: Mapped[str] = mapped_column(String(255), nullable=False)  # filename
    framework: Mapped[str] = mapped_column(String(64), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    chunks: Mapped[list["KBChunk"]] = relationship(back_populates="document", cascade="all, delete-orphan")


class KBChunk(Base):
    __tablename__ = "kb_chunks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    document_id: Mapped[int] = mapped_column(ForeignKey("kb_documents.id", ondelete="CASCADE"), index=True)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    # Anthropic-style contextual retrieval: a short blurb situating this chunk in its
    # source document. Embedded + BM25-indexed together with `text`, but `text` alone
    # is shown/cited. Improves retrieval recall at index-time cost only.
    context: Mapped[str | None] = mapped_column(Text, nullable=True)
    embedding: Mapped[list[float] | None] = mapped_column(Embedding(settings.embedding_dim), nullable=True)
    framework: Mapped[str | None] = mapped_column(String(64), nullable=True)
    control_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    meta: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    document: Mapped["KBDocument"] = relationship(back_populates="chunks")


class AuditEvent(Base):
    """Streamed timeline events that power the live audit console in the UI."""

    __tablename__ = "audit_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("audit_runs.id", ondelete="CASCADE"), index=True)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, index=True)
    agent: Mapped[str] = mapped_column(String(24), nullable=False)
    event_type: Mapped[str] = mapped_column(String(32), nullable=False)  # node_start|node_end|finding|info
    payload: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    run: Mapped["AuditRun"] = relationship(back_populates="events")


class AuditLog(Base):
    """Tamper-evident, hash-chained security log (a governance product models good governance)."""

    __tablename__ = "audit_logs"
    __table_args__ = (UniqueConstraint("id", name="uq_audit_log_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    action: Mapped[str] = mapped_column(String(64), nullable=False)
    ip: Mapped[str | None] = mapped_column(String(64), nullable=True)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    detail: Mapped[str | None] = mapped_column(Text, nullable=True)
    hash_prev: Mapped[str] = mapped_column(String(64), default="")
    hash_self: Mapped[str] = mapped_column(String(64), default="")
