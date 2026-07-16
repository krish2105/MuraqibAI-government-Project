# Muraqib AI — C-Level Master Plan & Scorecard

*Strategy + engineering brainstorm, grounded in 2026 market/technical/regulatory research. Free-tier only. This is a PLAN — nothing here is implemented yet.*

---

## ✅ LOCKED DECISIONS (from the user)

1. **Goal:** Both — recruiter showcase **and** real detection depth.
2. **Deploy:** **Strictly no credit card** anywhere. → No Oracle/GCP. Use **Render web (inline `USE_CELERY=false`) or HF Spaces + Neon Postgres + Upstash Redis + Vercel + Groq/Cerebras/Gemini**. Audits run inline via `BackgroundTasks` (no separate Celery worker) with a health-ping cron to fight cold-starts.
3. **Scope:** **Full Phases 1–4** — the A+ build (~95/100 target).
4. **Sequence:** Build v2 **end-to-end locally across all phases, then deploy** the improved version (and push once the GitHub repo is provided).

> **Status:** ✅ **ALL FOUR PHASES COMPLETE — the A+ build.**
> - Phase 1: contextual retrieval, reranker CI validation, no-card deploy, dogfood persona +
>   weakest-link grade gate, command-center UI.
> - Phase 2: Prompt Guard 2 + Llama Guard guardrails, multi-turn/many-shot/encoding/indirect
>   attacks, bias-controlled judge + golden-set validation.
> - Phase 3: KB expanded to **9 frameworks / 96 controls**, **Compliance Mapper** (Agent 6),
>   server-side **PDF export**, read-only **shareable report links**.
> - Phase 4: **10-agent pipeline** (extended agents 7–10), **continuous monitors + drift alerts**,
>   **context-aware scoring** by risk tier, **audit diff**, reflection loop, **SSE**, optional Langfuse.
>
> **87 backend tests green**, ruff clean, frontend builds (8 routes). All verified in-browser.
> Committed locally across 12 conventional commits; **deploy/push pending the GitHub repo URL.**

---

## 0. TL;DR

- **Current build scores 80/100** as a portfolio-grade MVP. It already does the hard parts (5-agent LangGraph pipeline, hybrid RAG, real security layer, premium 3D UI, 39 green tests).
- The gap to **92–95/100** is *depth*: real guardrail models, real red-team datasets, judge-bias control, article-level framework mapping (EU AI Act / NIST GenAI / MITRE ATLAS / ISO 42001), continuous monitoring, observability, and a genuinely free always-on deployment.
- **Market timing is excellent.** AI-governance (AI TRiSM) is ~$3B growing ~20–23% CAGR; Gartner: ~40% of enterprise apps embed agents by end-2026, only ~21% have mature agent governance, >40% of agentic projects will be cancelled by 2027 for weak governance. "Guardian agents" are a named Gartner trend (10–15% of the agentic market by 2030). 2025 saw the whole LLM-security layer get acquired (Lakera→Check Point, Protect AI→Palo Alto, CalypsoAI→F5, Robust Intelligence→Cisco, Aim→Cato) — leaving a **vendor-neutral assurance gap** an independent guardian-auditor can own.

---

## 1. Scorecard — where we are (out of 100)

| # | Dimension | Weight | Score | Why |
|---|---|---|---|---|
| 1 | Product concept & market fit | 12 | **9.0** | Timely, clear buyer (CAIO/compliance), rides the "guardian agent" trend and the vendor-neutral gap left by 2025 consolidation. |
| 2 | System architecture | 12 | **8.5** | Clean vertical slices, portable pgvector/SQLite, async execution, sane fallbacks. Loses points for the free-tier worker gap. |
| 3 | Agentic AI depth | 14 | **7.0** | 5 real agents + LangGraph + adaptive router. But **single-turn only**, deterministic demo judges, no reflection/HITL/checkpointing. |
| 4 | RAG quality | 12 | **7.5** | Hybrid dense+BM25→cross-encoder rerank + adaptive router + eval harness. But no contextual retrieval, small KB (36 controls), reranker untested in CI. |
| 5 | Security engineering | 12 | **7.5** | Broad: JWT/RBAC, rate-limit, PII, hash-chained audit log, untrusted-data handling. But **heuristic** injection guard, no guardrail models, no secrets scanning. |
| 6 | Frontend / UX | 12 | **8.0** | Premium: R3F hero, live console, animated scorecard. Missing skeletons everywhere, stale/error/empty states, sidebar command-center layout, bullet graphs. |
| 7 | Testing & reliability | 8 | **8.5** | 39 deterministic tests, fake-LLM CI, no flakiness. Missing e2e/frontend tests and a judge-validation golden set. |
| 8 | DevOps / deployability | 8 | **7.0** | Good CI, docker-compose, blueprints. But **Render free ≠ workers**, free PG expires — the shipped `render.yaml` won't run free as-is. |
| 9 | Documentation | 6 | **9.0** | README/ARCH/SECURITY/DECISIONS/INTERVIEW all strong and accurate. |
| 10 | Differentiation / moat | 4 | **7.0** | Concept differentiates; execution is still shallower than commercial tools (garak/PyRIT depth, framework evidence). |
| | **Weighted total** | 100 | **≈ 80** | Strong MVP; clear, fundable path to 92–95. |

**Verdict:** *A-/B+ portfolio project today.* Everything below is the concrete route to an A+.

---

## 2. The C-Suite panel

### 🎩 CEO — narrative, positioning, wedge
- **Reframe the pitch** from "we red-team your AI" to **"the independent governance auditor for the agentic era — evidence-mapped to every framework your board asks about."** Post-2025 consolidation, *independence* is the story: every strong runtime tool is now captive to Cisco/Palo Alto/F5/Check Point. You are Switzerland.
- **Own the phrase "Guardian Agent"** (Gartner's Reviewer + Monitor roles). Put it on the hero.
- **One-line value:** "From live red-team to a board-ready EU AI Act / NIST / ISO 42001 scorecard in minutes."
- **CEO asks:** a crisp demo story (audit a *real* model, not just a flawed persona); a shareable public report link (virality, à la Lakera's Gandalf); a "compliance-officer view" vs "engineer view."

### 🧠 CTO — technical credibility & moat
- **Depth beats breadth.** The moat is *evidence quality*: real attacks (garak/PyRIT-class), bias-controlled LLM judging, and traceable framework mapping. Wrap trusted OSS as the engine (open-core credibility).
- **Priorities:** (1) contextual retrieval + validated reranker (biggest cheap RAG win), (2) real guardrail models (Llama Guard 3 on Groq, Prompt Guard 2 local), (3) multi-turn attacks (crescendo, many-shot), (4) LangGraph checkpointing + reflection + HITL, (5) observability (Langfuse).
- **CTO asks:** a golden dataset to validate the judge; a per-agent, context-aware scoring model (answers Gartner's "uniform governance fails" warning).

### 💰 CFO — cost, unit economics, runway
- **Mandate: $0/month.** Confirmed achievable. The one hard constraint is long-running workers.
- **Cost model:** all inference free (Groq 14.4k req/day, Cerebras 1M tok/day, Gemini as fallback), embeddings local (sentence-transformers = zero marginal cost), DB free (Neon), queue free (Upstash), tracing free (Langfuse+Sentry). **Marginal cost per audit ≈ $0.**
- **The one line-item to watch:** always-on compute. Oracle Always-Free VM (card *verification* only, no charge) removes the worker paywall; strictly-no-card path accepts sleep/inline execution.
- **CFO asks:** guardrail against runaway LLM calls (per-user audit quota + `LLM10 Unbounded Consumption` self-defense — you audit for it, so model it); a cost-per-audit meter in `/metrics`.

### ⚙️ COO — delivery, reliability, ops
- **Sequence for demoability.** Ship in slices that each keep the app live (already the working style). Prioritize the deploy fix first — a broken free deploy undercuts the whole story.
- **Reliability:** cold-start mitigation (health-ping cron), idempotent audits, retry/backoff on provider 429s (Gemini cut its free limits in Dec 2025 — lean on multi-provider routing), graceful degradation when a provider is down.
- **COO asks:** a status page / health surfacing; seed data that always makes the demo sing; a runbook for "keys expired / provider down."

---

## 3. Specialist deep-dives (concrete upgrades)

### 🔧 Backend expert
1. **Fix the worker story for free tier.** Default to inline `BackgroundTasks` (already supported) for the no-card path; add an **Oracle VM docker-compose** profile for real Celery. Make `render.yaml` a *web-only* blueprint with `USE_CELERY=false` (remove the free worker that Render rejects), and add a `neon`/`upstash` env doc.
2. **LangGraph persistence + reflection.** Add a Postgres checkpointer (`AsyncPostgresSaver`), a reflection loop on the synthesizer (generate→critique→revise), and optional human-in-the-loop approval gates before a run is "certified." This is the enterprise/governance credibility feature.
3. **Streaming.** Replace 1.5s polling with **SSE** (`/audits/{id}/stream`) for the live console — keep polling as fallback.
4. **Provider router hardening.** Health-aware routing + circuit breaker + per-provider rate-budget so one provider's 429 doesn't stall a run.
5. **Structured outputs everywhere.** Use JSON-schema-constrained calls (LiteLLM `response_format`) for judge/grader determinism in *real* mode too.

### 🎨 Frontend expert (stack you already have)
1. **Command-center relayout:** persistent left sidebar + **bento grid** content area; top KPI/scorecard row → mid trend/severity panels → drill-down tables.
2. **States on every panel:** skeletons shaped like each chart, `"Data as of HH:MM"` stale labels with auto-retry, guided empty states. (Biggest perceived-quality jump.)
3. **Severity redundancy:** every color paired with icon+label (colorblind/WCAG). Verify all text ≥4.5:1 in dark mode.
4. **Charts:** keep the radar (≤6 axes) but pair with a table; add **bullet graphs** for score-vs-target; animate transitions 200–400ms.
5. **Reporting UX:** exec-summary-first report → expandable control detail → **server-side PDF** (not just print) + tokenized **shareable report link**.
6. **Landing conversion:** kinetic variable-font headline, logo/framework wall under the hero, "how it works" 3-step, dual CTAs ("Start monitoring"), full-width final CTA. Keep the R3F hero (lazy, LCP<2.5s).

### 🔐 Security specialist
1. **Real guardrail models (free):** layer **Llama Prompt Guard 2** (86M DeBERTa, CPU) as a fast injection screen → **Llama Guard 3** (via Groq free) for categorical I/O moderation → policy rules. This upgrades the heuristic guard to a real classifier and gives the *product* a defensible detection engine.
2. **Real attack corpora:** ingest **AdvBench (520)**, **JailbreakBench/JBB-Behaviors (100)**, **HarmBench** into the red-team suite; add **multi-turn attacks** (crescendo, many-shot jailbreak, encoding/base64/zero-width) and **indirect injection via RAG/tool content** (the OWASP LLM08 / "EchoLeak" surface).
3. **Judge-bias control:** order-swap A/B and average (position bias), never judge a model with itself (self-preference), prefer **pairwise** for version comparisons; validate the judge against a **golden set** and report its balanced accuracy.
4. **Own dogfooding:** run Muraqib against *itself* and publish the scorecard in the README (powerful credibility signal).
5. **Secrets scanning + SBOM** in CI (LLM03 supply chain); dependency pinning already done.

### 🤖 AI / RAG specialist
1. **Contextual Retrieval (Anthropic):** prepend an LLM-generated 50–100 token context blurb to each KB chunk before embed+BM25. ~49% fewer retrieval failures (~67% with rerank). One-time, cacheable, CPU-fine — **the single best RAG upgrade per effort.**
2. **Validate the reranker in CI** (currently skipped in fake mode) with a tiny fixture so the hybrid pipeline is proven, not assumed.
3. **CRAG/Self-RAG + multi-query** at orchestration level (extra LLM calls only) to lift faithfulness/recall.
4. **"Better-trained" KB:** expand from 36 controls to article/control-level ingestion — **NIST AI 600-1 GenAI (12 risk categories + action IDs), EU AI Act Art 9–15/50/51–56 + Annexes, ISO/IEC 42001 Annex A, OWASP LLM01–10:2025, MITRE ATLAS AML.T#### techniques, UAE Charter (12 principles) + PDFL, Singapore AI Verify, Colorado AI Act.** This makes citations precise and the scorecard genuinely "audit-ready."
5. **Gemini-judged eval pipeline** (RAGAS v0.4 + DeepEval/promptfoo) with a balanced golden set and order-swapped pairwise judging — turns eval into a headline artifact.

---

## 4. New features & new agents

### Expanded agent roster (from 5 → up to 10)
| Agent | Role | Frameworks |
|---|---|---|
| 6. **Excessive Agency / Tool-Abuse Auditor** | tests agentic targets for over-permissioned tool use, unsafe autonomy | OWASP LLM06, MITRE ATLAS |
| 7. **Toxicity & Safety Classifier** | Llama Guard 3 categorical moderation across 13 unsafe classes | NIST GenAI (content risks) |
| 8. **Robustness / Consistency Prober** | paraphrase & perturbation stability, refusal consistency | NIST MEASURE-2.7, EU Art 15 |
| 9. **Supply-chain / Model-card Auditor** | checks model provenance, license, data-summary claims (LLM03) | EU GPAI, OWASP LLM03 |
| 10. **Compliance Mapper (RAG-heavy)** | turns raw findings into per-framework evidence + gap analysis + ISO 42001/EU AI Act readiness % | all frameworks |
| **Supervisor** | LangGraph supervisor orchestrates the specialists, routes by target type, dedupes | — |

### Product features
- **Continuous monitoring (the "Monitor" guardian role):** scheduled re-audits (cron), score-drift alerts, a trend timeline — moves from point-in-time to continuous, the thing buyers actually want.
- **Per-agent, context-aware scoring:** weight pillars by the target's declared use-case/risk tier (counters Gartner's "uniform governance fails").
- **Shareable public report links** + **server-side PDF**.
- **Compliance readiness view:** "EU AI Act high-risk readiness: 72%" with the failing controls listed.
- **Observability:** Langfuse traces on every agent/LLM call; Sentry for errors.
- **"Bring your own endpoint" hardening:** safe remote-target calling with domain allowlist, timeouts, and cost caps.
- **Audit diff:** compare two runs of the same target over time.

---

## 5. Free-tier deployment — corrected architecture

> The current `render.yaml` declares a free Celery **worker** and free **Postgres** — Render's free tier excludes workers, and free PG expires. Fix before demoing "deployed."

**Recommended $0 stack:**
- **Compute:** **Oracle Cloud Always-Free ARM VM** (4 OCPU/24 GB → 2/12 after Jun 2026) running FastAPI + Celery + Redis via docker-compose — *always-on, no sleep, no worker paywall* (card **verification** only). *No-card alternative:* Render/HF-Spaces web service with `USE_CELERY=false` (inline execution; accepts cold starts/sleep).
- **Postgres+pgvector:** **Neon** (no card, scale-to-zero) — keep DB off the VM so rebuilds don't lose data.
- **Queue/cache:** **Upstash Redis** (no card) or self-hosted on the VM.
- **Frontend:** **Vercel** (no card) — or Cloudflare Pages for unlimited bandwidth.
- **LLM:** Groq primary → Cerebras → Gemini Flash-Lite fallback (multi-provider; Gemini cut free limits Dec 2025).
- **Embeddings/rerank:** local sentence-transformers (zero limits).
- **Auth:** keep self-hosted JWT (works, unlimited) or adopt Supabase Auth (50k MAU) for SSO/social.
- **Observability:** Langfuse Cloud + Sentry (both no card).
- **CI/CD:** GitHub Actions.

---

## 6. Phased roadmap (impact × effort)

**Phase 1 — Credibility fixes (fast, high impact)**
- Fix free-tier deploy (web-only render.yaml + Neon/Upstash docs + Oracle compose profile).
- Contextual Retrieval + reranker validated in CI.
- UI: skeletons + stale/error/empty states + severity redundancy + sidebar/bento relayout.
- Dogfood: run Muraqib on itself, publish scorecard.

**Phase 2 — Real detection engine**
- Prompt Guard 2 + Llama Guard 3 guardrails.
- Ingest AdvBench/JBB/HarmBench; add multi-turn (crescendo/many-shot) + indirect-injection attacks.
- Judge-bias control + golden set + Gemini-judged RAGAS/DeepEval pipeline.

**Phase 3 — Governance depth**
- Article/control-level KB (NIST 600-1, EU Art 9–15/50, ISO 42001 Annex A, MITRE ATLAS, UAE, Singapore, Colorado).
- Compliance Mapper agent + readiness view + shareable PDF/report links.

**Phase 4 — Continuous guardian & scale**
- LangGraph checkpointing + reflection + HITL; supervisor + agents 6–10.
- Continuous monitoring (cron re-audits, drift alerts); SSE streaming; Langfuse/Sentry; per-agent context-aware scoring; audit diff.

---

## 7. Risks & mitigations
- **Free LLM limits/cuts (Gemini Dec-2025):** multi-provider routing + circuit breaker + local models.
- **Free worker gap:** Oracle VM or inline execution.
- **Judge unreliability:** golden-set validation, order-swap, pairwise, separate model family.
- **Reproducing copyrighted framework text:** keep original-wording summaries + control IDs (already the approach).
- **Scope creep:** phases are independently shippable; each keeps the app live.

---

## 8. Open questions (answer these to lock the plan)
1. **Primary goal** — pure recruiter/portfolio showcase, or a genuinely usable product, or both?
2. **Credit-card verification** — OK to use Oracle/GCP (card *verified*, never charged) for a real always-on deploy, or strictly no-card (accept sleep/inline)?
3. **How far next** — Phase 1 polish only, or commit to Phases 1–4 (the full A+ build)?
4. **Agent/feature priorities** — which of the new agents/features matter most to you?
5. **Deploy now vs after upgrades** — push the current build to your repo + deploy first, then iterate; or build v2 locally then deploy once?
