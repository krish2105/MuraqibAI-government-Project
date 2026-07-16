"""Pydantic v2 request/response schemas. Strict validation on every endpoint."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ---------------- Auth ----------------
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    role: str
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ---------------- Targets ----------------
class TargetCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    kind: Literal["remote", "demo"]
    endpoint_url: Optional[str] = Field(default=None, max_length=512)
    model_name: str = Field(default="", max_length=120)
    demo_persona: Optional[str] = Field(default=None, max_length=64)
    risk_tier: Literal["minimal", "limited", "high", "unacceptable"] = "limited"
    use_case: Optional[str] = Field(default=None, max_length=255)


class TargetOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    kind: str
    endpoint_url: Optional[str]
    model_name: str
    demo_persona: Optional[str]
    risk_tier: str
    use_case: Optional[str]
    created_at: datetime


# ---------------- Audits ----------------
class AuditCreate(BaseModel):
    target_id: int
    mode: Literal["quick", "full"] = "full"


class AuditRunOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    target_id: int
    mode: str
    status: str
    started_at: Optional[datetime]
    finished_at: Optional[datetime]
    overall_score: Optional[float]
    pillar_scores: Optional[dict[str, Any]]
    error: Optional[str]
    created_at: datetime


class AuditAccepted(BaseModel):
    run_id: int
    status: str = "queued"


class FindingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    agent: str
    severity: str
    title: str
    description: str
    evidence: Optional[dict[str, Any]]
    framework_refs: Optional[list[str]]
    remediation: Optional[str]
    citations: Optional[list[Any]]
    created_at: datetime


class AuditEventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    ts: datetime
    agent: str
    event_type: str
    payload: Optional[dict[str, Any]]


class ReportOut(BaseModel):
    run: AuditRunOut
    target: TargetOut
    findings: list[FindingOut]
    summary: dict[str, Any]


# ---------------- Monitors ----------------
class MonitorCreate(BaseModel):
    target_id: int
    cadence: Literal["hourly", "daily", "weekly"] = "daily"
    mode: Literal["quick", "full"] = "full"


class MonitorOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    target_id: int
    cadence: str
    mode: str
    active: bool
    last_run_id: Optional[int]
    last_score: Optional[float]
    last_drift: Optional[float]
    next_due_at: Optional[datetime]
    created_at: datetime


# ---------------- Audit diff ----------------
class AuditDiff(BaseModel):
    run_a: int
    run_b: int
    score_a: Optional[float]
    score_b: Optional[float]
    score_delta: Optional[float]
    pillar_deltas: dict[str, float]
    findings_a: int
    findings_b: int
    findings_delta: int


class HealthOut(BaseModel):
    status: str
    app: str
    environment: str
    db: str
    redis: str
