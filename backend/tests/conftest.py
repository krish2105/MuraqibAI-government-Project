"""Test fixtures: an ephemeral SQLite DB + a deterministic fake LLM.

Real LLM providers are NEVER called in CI — ``USE_FAKE_LLM=true`` is forced before
any app module is imported, so the whole agent pipeline runs offline & deterministically.
"""
from __future__ import annotations

import os

# Force deterministic offline mode BEFORE importing app modules.
os.environ["USE_FAKE_LLM"] = "true"
os.environ["DATABASE_URL"] = "sqlite:///./test_muraqib.db"
os.environ["JWT_SECRET"] = "test-secret"
os.environ["RATE_LIMIT_PER_MINUTE"] = "1000"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402


@pytest.fixture(scope="session")
def _engine():
    import app.db as db_module

    # StaticPool + a single shared connection so every session sees the same
    # in-memory database (otherwise each connection gets its own empty DB).
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        future=True,
    )
    # Point the app at the in-memory engine.
    db_module.engine = engine
    db_module.SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)

    import app.models  # noqa: F401
    from app.db import Base

    Base.metadata.create_all(bind=engine)
    return engine


@pytest.fixture()
def db(_engine):
    import app.db as db_module

    session = db_module.SessionLocal()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture()
def seeded_kb(db):
    from app.rag.ingest import ingest_knowledge_base

    ingest_knowledge_base(db)
    return db


@pytest.fixture()
def client(_engine):
    import app.db as db_module
    from app.db import get_db
    from app.main import app

    def _override_get_db():
        session = db_module.SessionLocal()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture()
def auth_headers(client):
    email = "tester@muraqib.ai"
    client.post("/auth/register", json={"email": email, "password": "password123"})
    resp = client.post("/auth/login", json={"email": email, "password": "password123"})
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
