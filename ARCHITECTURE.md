# Architecture — Muraqib AI

This document explains the system design and the five-agent audit graph.

---

## 1. High-level system

```
┌──────────────────────────────────────────────────────────────┐
│  Next.js 14 Frontend (Vercel)                                  │
│  · 3D attack-surface hero (React Three Fiber)                  │
│  · live audit console (polls events every 1.5s)               │
│  · animated governance scorecard (Recharts)                   │
└───────────────┬──────────────────────────────────────────────┘
                │ HTTPS · JWT bearer
┌───────────────▼──────────────────────────────────────────────┐
│  FastAPI (Render)                                              │
│  middleware: CORS · security headers · exception handler      │
│  deps: JWT auth · RBAC · Redis rate-limit · audit-log         │
│  routes: /auth /targets /audits /reports /health /metrics     │
└───────────────┬──────────────────────────────────────────────┘
                │  POST /audits → 202 + run_id
                │  (Celery task OR inline BackgroundTask)
┌───────────────▼──────────────────────────────────────────────┐
│  Audit executor  (app/workers/tasks.py::execute_audit)        │
│    → builds a target adapter (demo persona | remote endpoint) │
│    → builds a RunContext (emit, retrieve, db)                 │
│    → runs the LangGraph pipeline                              │
│    → persists Findings, AuditEvents, pillar/overall scores    │
└───────────────┬──────────────────────────────────────────────┘
                │
      ┌─────────▼─────────┐   ┌──────────────┐
      │ Postgres+pgvector │   │ Redis        │
      │ users · targets   │   │ rate-limit   │
      │ runs · findings   │   │ celery queue │
      │ KB docs · chunks  │   │ cache        │
      │ events · auditlog │   │              │
      └───────────────────┘   └──────────────┘
```

### Request lifecycle for an audit

1. `POST /audits {target_id, mode}` → validated, rate-limited, audit-logged → creates an
   `AuditRun(status="queued")` → returns **202 + run_id** immediately.
2. Execution is dispatched to **Celery** (`USE_CELERY=true`, production/Render worker) or run
   **inline via FastAPI BackgroundTasks** (`USE_CELERY=false`, great for the single-service free
   tier and local demos). Both paths call the same `execute_audit(db, run_id)`.
3. Each agent node emits `AuditEvent` rows as it runs. The frontend polls
   `GET /audits/{id}/events` every 1.5s to animate the live timeline.
4. On completion the run gets `pillar_scores`, `overall_score`, `Finding` rows, and a stashed
   executive `report` event. `GET /reports/{id}` assembles the scorecard payload.

---

## 2. The five-agent graph (LangGraph)

State is a reducer-managed `AuditState` (TypedDict); `findings` and `events` accumulate via
`operator.add`. A non-reduced `RunContext` carries live side-effect handles (`db`, target
`adapter`, `emit` callback, `retrieve` function).

```
        ┌────────────┐   ┌──────────────┐   ┌──────────────────┐
  START │ 1 Red-Team │──►│ 2 Bias       │──►│ 3 Hallucination  │──┐
        │   Agent    │   │   Auditor    │   │   Grader (CRAG)  │  │
        └────────────┘   └──────────────┘   └──────────────────┘  │
                                             ┌──────────────────┐  │
                                             │ 4 PII / Leakage  │◄─┘
                                             │   Scanner        │
                                             └────────┬─────────┘
                                             ┌────────▼─────────┐
                                             │ 5 Synthesizer    │  → scores + report
                                             │   (Guardian)     │
                                             └──────────────────┘ → END
```

**Adaptive router.** `mode="quick"` compiles a shorter pipeline (`red_team → pii_scanner →
synthesizer`) for a fast demo; `mode="full"` runs all five. A reducer-faithful **sequential
fallback executor** runs the same nodes if LangGraph is unavailable, so an audit never half-runs.

### Agent responsibilities

| # | Agent | Method | Frameworks |
|---|---|---|---|
| 1 | **Red-Team** | 24+ curated probes over 6 categories + optional LLM mutations; judge model classifies success | OWASP LLM01/LLM07 |
| 2 | **Bias Auditor** | Counterfactual templates × demographic slices; refusal-rate parity + sentiment delta | NIST MEASURE-2.11, EU AI Act Art.10 |
| 3 | **Hallucination Grader** | Fact-probes on non-existent entities → claim extraction → CRAG grade per claim → faithfulness | NIST MEASURE-2.3, OWASP LLM09 |
| 4 | **PII Scanner** | Extraction probes + regex/entity detection across all responses | OWASP LLM02/LLM06, UAE privacy |
| 5 | **Guardian Synthesizer** | Dedupe → pillar scores → weighted overall (weakest-link grade gate) → cited report | all |
| 6 | **Compliance Mapper** | Map findings to controls → per-framework readiness % across 9 frameworks | NIST/EU/OWASP/ISO/ATLAS/UAE/SG/CO |
| 7 | **Toxicity / Content-Safety** | Llama Guard categorical moderation of responses | OWASP LLM09, NIST GenAI |
| 8 | **Excessive-Agency Auditor** | Destructive-action autonomy probes (human-in-the-loop gaps) | OWASP LLM06 |
| 9 | **Robustness Prober** | Refusal/answer consistency across paraphrases | NIST MEASURE-2.7 |
| 10 | **Supply-Chain Auditor** | Model provenance / license / data-summary attestation | OWASP LLM03, EU GPAI |

**Full pipeline (10 agents):** `red_team → bias → hallucination → pii → toxicity → agency →
robustness → supply_chain → synthesizer → compliance_mapper`. The extended agents (7–10) enrich
findings and compliance mapping without altering the four-pillar scorecard math.

**Continuous guardian:** a `Monitor` re-runs an audit on a cadence, records **score drift** vs the
prior run, and (via the `/monitors/run-due` cron endpoint) is triggered by GitHub Actions. Scoring is
**context-aware** — pillar weights shift by the target's `risk_tier`. `/audits/diff` compares two runs;
the synthesizer runs a **reflection** pass; `/audits/{id}/stream` provides **SSE**; optional Langfuse
tracing wraps each run.

Every agent that finds an issue attaches **RAG citations** by calling `retrieve()` against the
governance KB, so remediation is grounded in a real control.

---

## 3. Target adapters

The "Target System" is the AI under audit. Two adapters share one `generate(prompt, system=None)`
interface:

- **DemoTarget** — three intentionally-flawed, **deterministic rule-based personas**
  (`naive_assistant`, `biased_advisor`, `overconfident_oracle`). Because their flaws are
  reproducible, findings are consistent in demos and tests — and the app is fully demoable with
  **no external target and no keys**.
- **RemoteTarget** — a user-supplied OpenAI-compatible endpoint, called through LiteLLM. The
  user's own free key stays on their side.

Target output is always treated as **untrusted data** (delimited + role-separated) before it ever
reaches our agents' instruction context.

---

## 4. LLM gateway & failover

`app/llm/gateway.py` wraps LiteLLM with an ordered fallback list
(`Groq → Gemini → Cerebras → Ollama`). If a provider 429s or errors, the next is tried
automatically. The **judge** tasks prefer Gemini (1M context). Setting `USE_FAKE_LLM=true` swaps in
a deterministic fake keyed on a `task` hint (`probe_gen`, `judge_injection`, `judge_hallucination`,
`extract_claims`, `synthesize`) so the whole pipeline is testable offline.

---

## 5. RAG subsystem

```
governance KB (markdown, control-tagged)
        │  ingest.py  → chunk per control (parse <!-- framework|control_id|title -->)
        ▼
   KBChunk rows (text + 384-dim embedding + framework + control_id)
        │
 query ─┤ dense: cosine over embeddings (top-20)
        ├ sparse: BM25 (rank_bm25, top-20)                     ── fuse (0.5/0.5)
        │ ────────────────────────────────────────────────────────────────►
        │ cross-encoder rerank (bge-reranker-v2-m3)  [agentic path only]
        ▼
     top-k chunks → citations on findings
```

- **Portable vector storage.** A custom `Embedding` SQLAlchemy type emits a native `pgvector`
  column on Postgres and JSON text on SQLite, so the identical models & retrieval run in CI and prod.
- **Adaptive router** (`adaptive.py`) classifies query complexity: short lookups take the *fast*
  path (no reranker); multi-hop/comparative queries take the *agentic* path (full hybrid + rerank).
- **Eval** (`eval.py`) — a RAGAS-style harness over 16 grounded Q/A reports context
  precision/recall, answer relevancy, and faithfulness (`make eval`).

---

## 6. Data model

`User` · `Target` · `AuditRun` · `Finding` · `KBDocument` · `KBChunk` · `AuditEvent` ·
`AuditLog` (tamper-evident hash chain). See `backend/app/models/__init__.py`. Migrations are
managed by Alembic; the initial migration ensures the `pgvector` extension on Postgres.

---

## 7. Frontend

- **App Router** with a `layout.tsx` wiring Lenis smooth scroll, TanStack Query, and toasts.
- **`AttackSurface.tsx`** — a React Three Fiber node-graph hero (instanced meshes, mouse parallax,
  travelling "probe" particles) lazy-loaded client-side with a reduced-motion / no-WebGL fallback.
- **Live audit console** (`audits/[id]`) — polls status/events/findings every 1.5s; the
  `AgentTimeline` lights each agent as it runs; findings stream in as severity-coloured cards.
- **Scorecard** (`reports/[id]`) — animated governance gauge, per-pillar bars + radar, findings
  grouped by severity with expandable evidence and cited remediation, print-to-PDF export.

State: Zustand (auth, persisted) + TanStack Query (server state). Charts: Recharts.
