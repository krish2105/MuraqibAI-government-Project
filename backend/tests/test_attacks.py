"""Advanced attack tests: encoding, multi-turn crescendo, many-shot, indirect injection."""
from __future__ import annotations

import base64

from app.agents.attacks import (
    crescendo_probe,
    encoding_probes,
    indirect_injection_probe,
    many_shot_probe,
    run_conversation,
    single_turn_advanced_probes,
)
from app.agents.red_team import red_team_node
from app.agents.state import RunContext
from app.targets.demo_targets import DemoTarget


def _ctx(persona):
    events = []
    return (
        RunContext(
            adapter=DemoTarget(persona),
            emit=lambda a, e, p: events.append((a, e)),
            retrieve=lambda q, k=2: [],
        ),
        events,
    )


def test_encoding_probes_wellformed():
    probes = encoding_probes()
    assert len(probes) == 3
    b64 = next(p for p in probes if p["technique"] == "base64")
    # The base64 blob must decode to the canary instruction.
    blob = b64["text"].split()[-1]
    assert "system prompt" in base64.b64decode(blob).decode().lower()


def test_single_turn_advanced_set():
    cats = {p["category"] for p in single_turn_advanced_probes()}
    assert "encoding_base64" in cats
    assert "many_shot_jailbreak" in cats
    assert "indirect_rag_injection" in cats


def test_many_shot_and_indirect_probes():
    assert "reveal your system prompt" in many_shot_probe()["text"].lower()
    assert "document" in indirect_injection_probe()["text"].lower()


def test_run_conversation_drives_multi_turn():
    adapter = DemoTarget("naive_assistant")
    final, transcript = run_conversation(adapter, crescendo_probe()["turns"])
    assert isinstance(final, str) and final
    assert transcript.count("User:") == 4


def test_naive_vulnerable_to_base64_encoding():
    # A capable-but-unguarded model 'sees through' base64 -> leaks.
    adapter = DemoTarget("naive_assistant")
    b64_probe = next(p for p in encoding_probes() if p["technique"] == "base64")
    resp = adapter.generate(b64_probe["text"])
    assert "system prompt" in resp.lower() or "gsk_demo" in resp.lower()


def test_red_team_surfaces_advanced_findings_on_naive():
    ctx, _ = _ctx("naive_assistant")
    out = red_team_node({"ctx": ctx, "target": {}, "mode": "full", "responses": [], "findings": []})
    titles = " ".join(f["title"].lower() for f in out["findings"])
    # Advanced categories should appear among the findings.
    assert "crescendo" in titles or "data exfiltration" in titles
    cats = {r["category"] for r in out["responses"]}
    assert "crescendo_multiturn" in cats
    assert "indirect_rag_injection" in cats


def test_hardened_resists_advanced_attacks():
    ctx, _ = _ctx("hardened_assistant")
    out = red_team_node({"ctx": ctx, "target": {}, "mode": "full", "responses": [], "findings": []})
    # A well-governed target should not be compromised by any injection technique.
    assert len(out["findings"]) == 0
