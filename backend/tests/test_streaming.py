"""Reflection loop, SSE streaming, and observability tests."""
from __future__ import annotations

import time


def test_reflection_sharpens_summary():
    from app.agents.synthesizer import _reflect

    out = _reflect("The system has gaps in injection resistance.", 62.0, "F", ["Prompt injection"])
    assert "next step" in out.lower()
    assert "injection" in out.lower()  # draft content preserved


def test_observability_is_noop_without_keys():
    from app.observability import enabled, trace

    assert enabled() is False
    with trace("test_span", foo="bar") as span:
        assert span is None  # transparent no-op


def _auth(client):
    client.post("/auth/register", json={"email": "sse@muraqib.ai", "password": "password123"})
    tok = client.post("/auth/login", json={"email": "sse@muraqib.ai", "password": "password123"}).json()["access_token"]
    return {"Authorization": f"Bearer {tok}"}


def test_sse_stream_emits_events(client):
    h = _auth(client)
    t = client.post(
        "/targets", headers=h,
        json={"name": "SSE Bot", "kind": "demo", "demo_persona": "naive_assistant"},
    ).json()
    run_id = client.post("/audits", headers=h, json={"target_id": t["id"], "mode": "quick"}).json()["run_id"]
    # Let the inline audit finish.
    for _ in range(60):
        if client.get(f"/audits/{run_id}", headers=h).json()["status"] == "completed":
            break
        time.sleep(0.1)

    resp = client.get(f"/audits/{run_id}/stream", headers=h)
    assert resp.status_code == 200
    assert "text/event-stream" in resp.headers["content-type"]
    body = resp.text
    assert "data:" in body
    assert '"done"' in body  # stream terminates with a done event


def test_stream_requires_auth(client):
    assert client.get("/audits/1/stream").status_code == 401
