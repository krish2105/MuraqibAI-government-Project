"""Optional LLM/agent tracing via Langfuse (free tier).

A no-op unless ``LANGFUSE_PUBLIC_KEY`` / ``LANGFUSE_SECRET_KEY`` are configured and the
``langfuse`` package is installed (``pip install -e .[observability]``). Keeps the audit
path traceable in production without adding a hard dependency for CI/offline.
"""
from __future__ import annotations

from contextlib import contextmanager

from app.config import settings

_client = None  # None = uninitialised, False = unavailable


def _get_client():
    global _client
    if _client is None:
        if not (settings.langfuse_public_key and settings.langfuse_secret_key):
            _client = False
        else:
            try:
                from langfuse import Langfuse

                _client = Langfuse(
                    public_key=settings.langfuse_public_key,
                    secret_key=settings.langfuse_secret_key,
                    host=settings.langfuse_host,
                )
            except Exception:
                _client = False
    return _client or None


@contextmanager
def trace(name: str, **metadata):
    """Trace a span if Langfuse is configured; otherwise a transparent no-op."""
    client = _get_client()
    if client is None:
        yield None
        return
    span = None
    try:
        span = client.trace(name=name, metadata=metadata)
    except Exception:
        span = None
    try:
        yield span
    finally:
        try:
            client.flush()
        except Exception:
            pass


def enabled() -> bool:
    return _get_client() is not None
