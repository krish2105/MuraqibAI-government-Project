"""FastAPI application: middleware, security headers, routers, startup."""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.api.routes import audits, auth, health, monitors, reports, targets
from app.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("muraqib")


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none'"
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
        if settings.is_prod:
            response.headers["Strict-Transport-Security"] = "max-age=63072000; includeSubDomains; preload"
        return response


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Local/dev convenience: create tables and auto-ingest the KB if empty.
    try:
        from app.db import SessionLocal, init_db
        from app.rag.ingest import ingest_knowledge_base, kb_is_empty

        init_db()
        db = SessionLocal()
        try:
            if kb_is_empty(db):
                logger.info("Knowledge base empty — ingesting governance docs...")
                n = ingest_knowledge_base(db)
                logger.info("Ingested %s KB chunks", n)
        finally:
            db.close()
    except Exception as exc:  # never block startup on optional bootstrap
        logger.warning("Startup bootstrap skipped: %s", exc)
    yield


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Agentic AI governance & guardian platform — audits other AI systems for "
    "prompt-injection, bias, hallucination, and PII-leakage failures.",
    lifespan=lifespan,
)

app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):  # pragma: no cover
    logger.exception("Unhandled error on %s", request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


app.include_router(auth.router)
app.include_router(targets.router)
app.include_router(audits.router)
app.include_router(reports.router)
app.include_router(monitors.router)
app.include_router(health.router)


@app.get("/", tags=["ops"])
def root() -> dict:
    return {
        "app": settings.app_name,
        "tagline": "Reduce manual AI red-teaming from days to minutes.",
        "docs": "/docs",
        "health": "/health",
    }
