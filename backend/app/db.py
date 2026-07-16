"""Database engine, session factory, and a portable vector column type.

We support two dialects:
  * PostgreSQL + pgvector  -> production (Render free Postgres)
  * SQLite                 -> the deterministic test suite / offline dev

The :class:`Embedding` type stores a fixed-length float vector as a native
``pgvector`` column on Postgres and as JSON text on SQLite, so the exact same
models and retrieval code run in CI and in production.
"""
from __future__ import annotations

import json
from collections.abc import Generator

from sqlalchemy import Text, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.types import TypeDecorator, UserDefinedType

from app.config import settings


def _make_engine(url: str):
    connect_args = {}
    if url.startswith("sqlite"):
        connect_args = {"check_same_thread": False}
    return create_engine(url, pool_pre_ping=True, future=True, connect_args=connect_args)


engine = _make_engine(settings.database_url)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


class Base(DeclarativeBase):
    pass


class _PGVector(UserDefinedType):
    """Minimal pgvector column emitted only on the Postgres dialect."""

    cache_ok = True

    def __init__(self, dim: int) -> None:
        self.dim = dim

    def get_col_spec(self, **kw) -> str:  # noqa: D401
        return f"vector({self.dim})"

    def bind_processor(self, dialect):
        def process(value):
            if value is None:
                return None
            return "[" + ",".join(str(float(x)) for x in value) + "]"

        return process

    def result_processor(self, dialect, coltype):
        def process(value):
            if value is None:
                return None
            if isinstance(value, str):
                return [float(x) for x in value.strip("[]").split(",") if x]
            return list(value)

        return process


class Embedding(TypeDecorator):
    """Fixed-length float vector; pgvector on Postgres, JSON text on SQLite."""

    impl = Text
    cache_ok = True

    def __init__(self, dim: int = settings.embedding_dim, *args, **kw):
        self.dim = dim
        super().__init__(*args, **kw)

    def load_dialect_impl(self, dialect):
        if dialect.name == "postgresql":
            return dialect.type_descriptor(_PGVector(self.dim))
        return dialect.type_descriptor(Text())

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        if dialect.name == "postgresql":
            return list(value)
        return json.dumps(list(value))

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        if dialect.name == "postgresql":
            return list(value)
        return json.loads(value)


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency — yields a scoped session and always closes it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create all tables (used by tests / seed / local first run)."""
    from app import models  # noqa: F401  (register models on the metadata)

    Base.metadata.create_all(bind=engine)
