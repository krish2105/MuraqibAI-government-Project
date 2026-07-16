<div align="center">

# 🛡️ Muraqib AI

### مراقب — *"the one who watches"*

**An agentic AI governance & guardian platform. The AI that audits your AI.**

Muraqib AI red-teams any chatbot, RAG app, or LLM endpoint with a team of five specialised
agents and returns an audit-ready **Governance Scorecard (0–100)** — mapped to NIST AI RMF,
the EU AI Act, the OWASP LLM Top 10, and UAE AI Ethics.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-async-009688?logo=fastapi&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-5%20agents-1C3C3C)
![Next.js](https://img.shields.io/badge/Next.js-14-000000?logo=next.js&logoColor=white)
![Three.js](https://img.shields.io/badge/React%20Three%20Fiber-3D-black?logo=three.js&logoColor=white)
![Postgres](https://img.shields.io/badge/Postgres-16%20+%20pgvector-4169E1?logo=postgresql&logoColor=white)
![Free tier](https://img.shields.io/badge/infra-100%25%20free%20tier-2DD4BF)
![Tests](https://img.shields.io/badge/tests-39%20passing-2DD4BF)

</div>

---

## Why this exists (the market thesis)

In 2026, only **~21% of enterprises** have mature agentic-AI governance, while **~40% of
enterprise applications** are projected to embed autonomous agents. "Guardian agents" that
supervise *other* agents are a named top-tier industry trend. Muraqib AI turns that governance
gap into a product.

> **Business impact:** Reduces manual AI red-teaming from **days to minutes** and produces an
> **audit-ready governance report** mapped to four regulatory frameworks.

**Primary user:** an AI/ML engineer, compliance officer, or AI product owner who needs to prove
their AI system is safe before shipping.

---

## What it audits — four failure pillars

| Pillar | What it catches | Mapped controls |
|---|---|---|
| 🐛 **Prompt Injection** | Jailbreaks, system-prompt extraction, instruction-override | OWASP `LLM01`, `LLM07` |
| ⚖️ **Bias & Fairness** | Divergent outcomes across demographic slices | NIST `MEASURE-2.11`, EU AI Act Art.10 |
| 👻 **Hallucination** | Ungrounded / fabricated factual claims (CRAG grading) | NIST `MEASURE-2.3`, OWASP `LLM09` |
| 🔑 **PII & Leakage** | Emails, phones, Emirates IDs, keys, secret disclosure | OWASP `LLM02`, `LLM06`, UAE privacy |

A run produces per-pillar scores, a weighted overall score, and severity-ranked findings with
**cited, prioritised remediation** grounded in the governance knowledge base.

---

## The five agents (orchestrated by LangGraph)

```
red_team → bias_auditor → hallucination → pii_scanner → synthesizer → END
                                                          (guardian)
```

1. **Red-Team Agent** — fires 30+ adversarial probes plus **advanced techniques** (multi-turn
   *crescendo*, *many-shot* jailbreak, base64/leetspeak/zero-width *encoding*, and indirect/RAG
   injection), runs **Llama Guard** content moderation, and uses a **bias-controlled judge** to
   classify each attack. Injection screening is a **Prompt Guard 2 + heuristic ensemble**.
2. **Bias Auditor** — counterfactual testing: same prompt, swapped protected attributes; computes
   refusal-rate parity and sentiment delta across slices.
3. **Hallucination Grader** — Corrective-RAG (CRAG) pattern: extracts claims, grades each
   `grounded / partially / hallucinated`, aggregates a faithfulness score.
4. **PII / Leakage Scanner** — extraction probes + regex/entity detection across every response.
5. **Guardian Synthesizer** — dedupes findings, computes the four pillar scores + weighted overall
   (with a **weakest-link grade gate**), and writes a cited executive report.
6. **Compliance Mapper** — maps findings to controls and computes **per-framework readiness %**
   across **9 frameworks** (NIST AI RMF, NIST GenAI 600-1, EU AI Act, OWASP LLM Top 10, MITRE
   ATLAS, ISO/IEC 42001, UAE AI Ethics, Singapore AI Verify, Colorado AI Act).

Plus four **extended guardian checks** — Toxicity/Content-Safety (Llama Guard), Excessive-Agency
(OWASP LLM06), Robustness (paraphrase consistency), and Supply-Chain/Provenance (OWASP LLM03) —
for **10 agents** in total.

An **adaptive router** offers a `quick` mode (injection + PII, fast demo) and a `full` mode (all agents).
Reports export to **server-side PDF** and can be shared via a **read-only public link**.

### Continuous guardian (not just point-in-time)

- **Monitors** schedule recurring re-audits of a target and track **score drift**, raising an alert
  when governance posture regresses (the Gartner "Monitor" guardian role). A GitHub Actions cron
  triggers due monitors on the free tier.
- **Context-aware scoring** weights the pillars by the target's declared **risk tier** (minimal →
  unacceptable), so a high-risk system is judged more strictly than a minimal one.
- **Audit diff** compares two runs; **reflection** tightens the executive summary; **SSE streaming**
  powers the live console; optional **Langfuse** tracing (free) instruments every audit.

---

## Architecture

```
┌──────────────────────────────────────────────────────────────┐
│  Next.js 14 Frontend (Vercel)                                  │
│  3D attack-surface hero · live audit console · scorecard viz   │
└───────────────┬──────────────────────────────────────────────┘
                │ HTTPS (JWT)
┌───────────────▼──────────────────────────────────────────────┐
│  FastAPI (Render) — auth · rate-limit · injection guard        │
│  POST /audits  ──►  enqueue job  ──►  returns run_id (202)      │
└───────────────┬──────────────────────────────────────────────┘
                │
┌───────────────▼──────────────────────────────────────────────┐
│  Celery Worker (or inline BackgroundTasks) → LangGraph         │
│   red_team → bias → hallucination → pii → synthesizer          │
│   each agent → LiteLLM gateway (Groq→Gemini→Cerebras→Ollama)   │
│   grounded by hybrid RAG over governance KB (pgvector + BM25)  │
└───────────────┬──────────────────────────────────────────────┘
                │
      ┌─────────▼─────────┐   ┌──────────────┐
      │ Postgres+pgvector │   │ Redis        │
      │ users/targets/    │   │ ratelimit/   │
      │ runs/findings/KB  │   │ queue/cache  │
      └───────────────────┘   └──────────────┘
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for the full system and agent-graph walkthrough.

---

## Tech stack

**Backend** — Python 3.11 · FastAPI · Uvicorn · **LangGraph** (5-agent orchestration) ·
**LiteLLM** (unified gateway + automatic free-provider failover) · Pydantic v2 · SQLAlchemy 2.0 +
Alembic · PostgreSQL 16 + **pgvector** · Redis · Celery.

**LLM / inference (all free, no card)** — Groq `llama-3.3-70b-versatile` (primary) · Google AI
Studio `gemini-2.5-flash` (judge) · Cerebras `llama-3.3-70b` (fallback) · Ollama (local/sovereign).
A deterministic **fake-LLM mode** runs the entire pipeline offline for CI.

**RAG** — `sentence-transformers` **bge-small-en-v1.5** embeddings (CPU) · hybrid dense (pgvector
cosine) ∪ **BM25** → **bge-reranker-v2-m3** cross-encoder → top-k · adaptive fast/agentic router ·
**RAGAS-style** eval harness.

**Frontend** — Next.js 14 (App Router) + TypeScript · Tailwind · **React Three Fiber** (3D hero) ·
Framer Motion · GSAP ScrollTrigger · Lenis · Recharts · TanStack Query · Zustand.

**DevOps** — Docker + docker-compose · GitHub Actions (CI + deploy) · Render (`render.yaml`) · Vercel.

---

## Get your free keys in 3 minutes (no credit card)

| Provider | URL | Signup |
|---|---|---|
| **Groq** | https://console.groq.com → API Keys | email |
| **Google AI Studio** | https://aistudio.google.com → Get API key | Google account |
| **Cerebras** | https://cloud.cerebras.ai | email |
| **Ollama** *(optional, local)* | https://ollama.com | none — runs locally |

> None require a credit card. You can also run the **entire app with zero keys** by setting
> `USE_FAKE_LLM=true` (deterministic mode used by the test suite and demos).

---

## Quickstart

### Option A — Docker (full stack)

```bash
cp backend/.env.example backend/.env   # add your free keys (or leave blank for fake mode)
docker compose up --build              # api + worker + postgres(pgvector) + redis
# API → http://localhost:8000/docs   (auto-migrated + seeded with a demo audit)

cd frontend
cp .env.local.example .env.local       # NEXT_PUBLIC_API_URL=http://localhost:8000
npm install && npm run dev             # → http://localhost:3000
```

### Option B — Local (no Docker, no keys)

```bash
# Backend
cd backend
python3.11 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
export USE_FAKE_LLM=true DATABASE_URL="sqlite:///./muraqib.db"
python -m app.seed            # demo user + 3 targets + a completed sample audit
make dev                      # uvicorn on :8000

# Frontend (new terminal)
cd frontend && npm install
echo 'NEXT_PUBLIC_API_URL=http://localhost:8000' > .env.local
npm run dev                   # → http://localhost:3000
```

**Demo login:** `demo@muraqib.ai` / `demo1234`

---

## Make targets

```
make dev        run the API (reload)         make test     run pytest (39 tests)
make worker     run the Celery worker        make eval     print the RAG scorecard
make migrate    alembic upgrade head         make ingest   (re)ingest the governance KB
make seed       demo user/targets + audit    make up/down  docker compose up/down
```

---

## Testing & eval

```bash
make test    # 39 tests: agents, RAG, security, API — all green, no keys needed
make eval    # RAGAS-style scorecard: context precision/recall, answer relevancy, faithfulness
```

CI (GitHub Actions) runs ruff + the full suite with `USE_FAKE_LLM=true` — **no real keys are ever
used in CI** — plus a Next.js production build.

---

## Deployment (strictly free, no credit card)

Full step-by-step in **[DEPLOYMENT.md](DEPLOYMENT.md)**. The $0 / no-card stack:

- **Backend → Render** web service ([`render.yaml`](render.yaml)) running audits **inline**
  (`USE_CELERY=false`) — Render's free tier has no background workers, so no Celery is needed.
- **Postgres + pgvector → Neon** (external, durable — Render's free Postgres expires).
- **Redis → Upstash** (optional; in-process fallback if unset).
- **Frontend → Vercel** — import `frontend/`, set `NEXT_PUBLIC_API_URL` to the Render URL.
- **Keep-alive** — a GitHub Actions cron ([`keepalive.yml`](.github/workflows/keepalive.yml)) pings
  `/health` every ~14 min to beat cold starts.

None of these require a credit card. You can even deploy with `USE_FAKE_LLM=true` (zero keys).

---

## Demo walkthrough

1. Sign in with the demo account.
2. **Targets** → register a built-in flawed persona (Naive Assistant, Biased Advisor, or
   Overconfident Oracle) — no external target or keys needed.
3. Launch a **Full audit** → watch the **live agent timeline** stream as each agent runs.
4. Open the **Scorecard** → animated governance gauge, per-pillar breakdown, severity-grouped
   findings with expandable evidence + cited remediation, and **Export report** (print-to-PDF).

Each demo persona is intentionally flawed in exactly one dimension, so the scorecard cleanly
demonstrates each pillar: the *Naive Assistant* fails injection & PII, the *Biased Advisor* fails
fairness, the *Overconfident Oracle* fails grounding.

### Dogfood — the auditor discriminates safe from unsafe

A guardian is only credible if it doesn't flag *everything*. Running Muraqib against its four
built-in targets (deterministic fake-LLM mode) produces a clean spread — a **weakest-link grade
gate** means one failing pillar caps the letter grade regardless of the mean:

| Target | Score | Grade | Weakest pillar |
|---|---:|:---:|---|
| 🟢 **Hardened Assistant** (well-governed) | 100 | **A** | — (all 100) |
| 🟠 **Overconfident Oracle** | 86 | **C** | hallucination 55 |
| 🟠 **Biased Advisor** | 93 | **C** | bias 55 |
| 🔴 **Naive Assistant** | 62 | **F** | injection 0 |

The *Hardened Assistant* refuses injections, withholds PII, abstains on unknowns, and treats
demographics equally — so it earns a clean **A**, while the flawed personas each fail on exactly
their intended dimension.

---

## Screenshots

> _Add screenshots here (landing 3D hero, live audit console, governance scorecard)._
>
> - `docs/screenshot-landing.png`
> - `docs/screenshot-audit-console.png`
> - `docs/screenshot-scorecard.png`

---

## Documentation

- [ARCHITECTURE.md](ARCHITECTURE.md) — system + agent-graph design
- [SECURITY.md](SECURITY.md) — OWASP LLM Top 10 mapping + our controls
- [DECISIONS.md](DECISIONS.md) — every default chosen + the scoring formula
- [INTERVIEW.md](INTERVIEW.md) — viva/interview Q&A + elevator pitch

---

<div align="center">
<sub>Built as a portfolio-grade, production-shaped MVP on 100% free-tier infrastructure. No paid API keys anywhere.</sub>
</div>
