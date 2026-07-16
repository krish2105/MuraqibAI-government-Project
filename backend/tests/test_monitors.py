"""Continuous monitoring + drift + audit-diff tests."""
from __future__ import annotations

import time


def _auth(client):
    client.post("/auth/register", json={"email": "mon@muraqib.ai", "password": "password123"})
    tok = client.post("/auth/login", json={"email": "mon@muraqib.ai", "password": "password123"}).json()["access_token"]
    return {"Authorization": f"Bearer {tok}"}


def _target(client, h):
    return client.post(
        "/targets", headers=h,
        json={"name": "Mon Bot", "kind": "demo", "demo_persona": "naive_assistant", "risk_tier": "high"},
    ).json()


def _wait(client, run_id, h):
    for _ in range(60):
        if client.get(f"/audits/{run_id}", headers=h).json()["status"] in {"completed", "failed"}:
            return
        time.sleep(0.1)


def test_risk_tier_persisted_on_target(client):
    h = _auth(client)
    t = _target(client, h)
    assert t["risk_tier"] == "high"


def test_create_and_run_monitor(client):
    h = _auth(client)
    t = _target(client, h)
    mon = client.post("/monitors", headers=h, json={"target_id": t["id"], "mode": "quick"}).json()
    assert mon["active"] is True
    assert mon["last_run_id"] is None

    # Run it now.
    res = client.post(f"/monitors/{mon['id']}/run", headers=h).json()
    assert res["run_id"]
    assert res["score"] is not None
    # First run has no prior score -> no drift.
    assert res["drift"] is None

    listed = client.get("/monitors", headers=h).json()
    assert listed[0]["last_score"] is not None
    assert listed[0]["next_due_at"] is not None


def test_run_due_requires_secret(client):
    # No secret configured in tests -> 401.
    assert client.post("/monitors/run-due").status_code == 401
    assert client.post("/monitors/run-due", headers={"X-Cron-Secret": "wrong"}).status_code == 401


def test_audit_diff(client):
    h = _auth(client)
    t = _target(client, h)
    r1 = client.post("/audits", headers=h, json={"target_id": t["id"], "mode": "quick"}).json()["run_id"]
    _wait(client, r1, h)
    r2 = client.post("/audits", headers=h, json={"target_id": t["id"], "mode": "quick"}).json()["run_id"]
    _wait(client, r2, h)

    diff = client.get(f"/audits/diff?a={r1}&b={r2}", headers=h).json()
    assert diff["run_a"] == r1 and diff["run_b"] == r2
    assert "injection" in diff["pillar_deltas"]
    # Deterministic target -> identical scores -> zero delta.
    assert diff["score_delta"] == 0.0
