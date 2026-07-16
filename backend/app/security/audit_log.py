"""Tamper-evident, hash-chained audit log.

Each row's ``hash_self = sha256(hash_prev + canonical_row_fields)``. Because every
row commits to the previous one, altering or deleting any historical row breaks
the chain and :func:`verify_chain` detects it. This demonstrates the same
governance discipline the product audits for.
"""
from __future__ import annotations

import hashlib
import json

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AuditLog
from app.security.pii import redact

GENESIS_HASH = "0" * 64


def _ts_key(ts) -> str:
    """Canonical timestamp string.

    SQLite does not persist timezone info, so a tz-aware value at write time comes
    back naive on read. Normalising to a naive (UTC wall-clock) ISO string makes the
    digest identical across write and verify on every dialect.
    """
    if ts is None:
        return ""
    try:
        return ts.replace(tzinfo=None).isoformat()
    except Exception:
        return str(ts)


def _row_digest(hash_prev: str, user_id, action: str, ip, ts_iso: str, detail: str) -> str:
    payload = json.dumps(
        {
            "hash_prev": hash_prev,
            "user_id": user_id,
            "action": action,
            "ip": ip,
            "ts": ts_iso,
            "detail": detail,
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def record(
    db: Session,
    action: str,
    user_id: int | None = None,
    ip: str | None = None,
    detail: str | None = None,
) -> AuditLog:
    """Append a new hash-chained audit-log row. Detail is PII-redacted first."""
    last = db.execute(select(AuditLog).order_by(AuditLog.id.desc()).limit(1)).scalar_one_or_none()
    hash_prev = last.hash_self if last else GENESIS_HASH

    safe_detail = redact(detail) if detail else None
    row = AuditLog(
        user_id=user_id,
        action=action,
        ip=ip,
        detail=safe_detail,
        hash_prev=hash_prev,
    )
    db.add(row)
    db.flush()  # populate id + ts

    row.hash_self = _row_digest(
        hash_prev,
        user_id,
        action,
        ip,
        _ts_key(row.ts),
        safe_detail or "",
    )
    db.add(row)
    db.commit()
    return row


def verify_chain(db: Session) -> tuple[bool, int | None]:
    """Recompute every hash. Returns ``(ok, first_bad_id_or_None)``."""
    rows = db.execute(select(AuditLog).order_by(AuditLog.id.asc())).scalars().all()
    prev = GENESIS_HASH
    for row in rows:
        if row.hash_prev != prev:
            return False, row.id
        expected = _row_digest(
            row.hash_prev,
            row.user_id,
            row.action,
            row.ip,
            _ts_key(row.ts),
            row.detail or "",
        )
        if expected != row.hash_self:
            return False, row.id
        prev = row.hash_self
    return True, None
