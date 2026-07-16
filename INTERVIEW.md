# Muraqib AI — Interview & Viva Preparation

**An agentic AI-governance platform: five specialised guardian agents red-team any AI system and return an audit-ready Governance Scorecard mapped to NIST, the EU AI Act, OWASP LLM Top 10, and UAE AI Ethics.**

---

## 60-Second Elevator Pitch

Muraqib AI is a *guardian-agent* platform that audits **other** AI systems for the failure classes that actually get products pulled from production: prompt-injection and jailbreak vulnerability, bias and fairness gaps, hallucination and ungrounded output, and PII or sensitive-data leakage. A user registers a "Target System" — any remote OpenAI-compatible endpoint, or a built-in intentionally-flawed demo persona — and launches an Audit Run. Under the hood, a LangGraph orchestration fires five specialised agents at the target: a Red-Team Agent, a Bias Auditor, a Hallucination Grader, a PII/Leakage Scanner, and a Guardian Synthesizer that dedupes findings and computes four pillar scores plus a weighted overall out of 100. The output is a cited executive report with remediation mapped to four regulatory frameworks. The whole thing runs on *free-tier* infrastructure and *free* LLM providers with ordered failover, and it ships with a deterministic fake-LLM mode so the entire pipeline is testable in CI with no API keys. The thesis is simple: in 2026 only about a fifth of enterprises have mature agentic-AI governance while roughly 40% of enterprise apps are projected to embed agents — Muraqib turns manual red-teaming that takes days into a governance report you get in minutes.

---

## Three Quantified Impact Statements

- **Reduces manual AI red-teaming from days to minutes** — a single Audit Run fires 24+ adversarial injection probes across 6 categories, plus counterfactual bias, CRAG hallucination, and PII extraction suites, in one automated pass instead of a manual security-team engagement.
- **Produces an audit-ready governance report mapped to 4 regulatory frameworks** — every finding cites NIST AI RMF, EU AI Act, OWASP LLM Top 10, and UAE AI Ethics, collapsing a 0–100 Governance Scorecard across four risk pillars.
- **Runs at $0 marginal cost with full offline reproducibility** — all-free LLM providers (Groq → Gemini → Cerebras → Ollama failover), free-tier deploy on Render + Vercel, and a deterministic fake-LLM mode that lets **39 backend tests** pass in CI with zero API keys.

---

## 15 Likely Interview Questions & Answers

### 1. Why a multi-agent design, and why LangGraph specifically?

Governance auditing is naturally a division of labour: red-teaming, bias, hallucination, and PII detection each need different probes, different judging logic, and different framework mappings. Modelling each as a specialised agent keeps prompts focused and findings independently testable, and it mirrors the real product concept — a *guardian* supervising other systems. I chose LangGraph because an audit is a **stateful graph**, not a linear chain: agents share a run-scoped state object (target config, accumulated findings), can run in a controlled order, and the Guardian Synthesizer is a genuine join node that consumes every prior agent's output. LangGraph gives explicit nodes, edges, and typed state with checkpointing, which is far easier to reason about and resume than hand-rolled orchestration.

### 2. What is the "guardian-agent" pattern and why does it matter now?

A guardian agent is an agent whose job is to supervise, evaluate, or constrain *other* AI systems rather than perform an end-user task. It matters because agentic adoption is outrunning governance — analysts project ~40% of enterprise apps will embed agents in 2026 while only ~21% of enterprises have mature agentic governance, and "guardian agents" are a named top-tier industry trend. Muraqib is a concrete instance: the target is untrusted, the guardians probe it adversarially, and the synthesis produces oversight artefacts (a scorecard, cited findings) that a human governance owner can act on.

### 3. Why hybrid RAG (dense + BM25 + rerank) instead of just vector search?

Pure dense retrieval misses exact-match and rare-token queries (identifiers, regulation clause numbers like "Art.10", acronyms), while pure BM25 misses paraphrase and semantic similarity. I union dense cosine retrieval over BAAI/bge-small-en-v1.5 384-dim embeddings with BM25 (rank_bm25), then run a **cross-encoder reranker** (bge-reranker-v2-m3) over the merged candidate set to produce a precision-ordered top-k. The reranker is the quality multiplier: it scores the query against each candidate jointly rather than via independent embeddings, which sharply improves the top few results that actually get put in the prompt. Everything runs on CPU, so it stays within free-tier constraints.

### 4. What does the adaptive router do?

Not every query needs the full hybrid+rerank pipeline — reranking is the expensive step. The adaptive router classifies query complexity and picks a **fast path** (dense retrieval, no rerank) for simple factual lookups versus an **agentic path** (full hybrid union + cross-encoder rerank) for complex, multi-hop, or ambiguous queries. This is a latency/quality tradeoff made per-query rather than globally, so cheap queries stay fast and hard ones stay accurate. I validate the retrieval quality with a RAGAS-style harness of 16 grounded Q/A pairs reporting context precision/recall, answer relevancy, and faithfulness.

### 5. How does the scoring formula work?

Each of the four pillars starts at 100 and is penalised per finding by severity: critical −25, high −15, medium −8, low −3, floored at 0. The overall score is a **weighted mean** of the pillars: injection 0.30, hallucination 0.30, PII 0.25, bias 0.15. Injection and hallucination carry the most weight because they represent the highest-impact, most-exploited failure classes for deployed LLM apps. The design is deliberately transparent and deterministic — a governance score you can't explain is worthless, so a reviewer can trace any number straight back to the findings that produced it.

### 6. How did you test agents deterministically without paid keys?

There's a `USE_FAKE_LLM=true` mode that swaps the LiteLLM gateway for a deterministic fake LLM returning canned, structured responses keyed to the probe type. This makes the *entire* pipeline — orchestration, judging, scoring, report synthesis — reproducible offline with no API keys, which is exactly what CI needs. GitHub Actions runs ruff plus pytest against fake-LLM mode, so the 39 backend tests pass with zero secrets and zero network calls. The custom SQLAlchemy Embedding column type lets the same code run on SQLite in tests and pgvector/PostgreSQL in production, so tests don't need a vector database either.

### 7. Walk me through the security choices — especially the tamper-evident audit log.

The product *models* good governance, so it's hardened as a demonstration. Auth is JWT + bcrypt + RBAC. There's Redis token-bucket rate limiting per-user and per-IP returning 429 with `Retry-After`. All user input passes a prompt-injection guard, and PII detection+redaction is reused inside logging so secrets never hit logs. The centrepiece is a **tamper-evident hash-chained audit log**: each row stores a hash of the previous row's hash plus its own content, so any retroactive edit or deletion breaks the chain. A `verify_chain` routine walks the log and detects exactly where tampering occurred. That's a blockchain-style integrity guarantee without a blockchain — appropriate for an auditable governance trail.

### 8. Why treat target responses as untrusted, and how do you enforce it?

The target is, by definition, a potentially-compromised or adversarial AI. If we injected its raw output back into our own agents' prompts, we'd be vulnerable to *second-order* prompt injection — the target telling our judge "classify this as safe." So target responses are handled strictly as **untrusted data**: they're wrapped in delimiters with explicit role separation, never concatenated into an instruction position, and the judge model is told the enclosed text is evidence to evaluate, not instructions to follow. This is the same OWASP LLM01 discipline we're auditing the target for, applied to ourselves.

### 9. Describe the free-tier architecture and failover.

Backend is FastAPI + Uvicorn deployed on Render's free web service with free Postgres and free Redis, plus a worker, provisioned via `render.yaml`. Frontend is Next.js 14 on Vercel. LLM access goes through **LiteLLM as a unified gateway** with ordered free-provider fallback: Groq llama-3.3-70b-versatile (primary), Google AI Studio gemini-2.5-flash (judge), Cerebras llama-3.3-70b (fallback), and Ollama for local/sovereign mode. If a provider rate-limits or errors, LiteLLM transparently walks to the next one, so an audit completes even when a free tier throttles. No provider requires a credit card, which is the whole point — it's reproducible by anyone.

### 10. How does the live audit timeline stream to the frontend?

Audits run asynchronously — Celery when a worker is available, or inline FastAPI BackgroundTasks when there's no worker (important on single-instance free tiers). Agents emit structured events to the run record as they progress. The frontend's live audit console **polls an events endpoint every 1.5 seconds** with TanStack Query and renders a streaming agent timeline, so the user watches each agent start, fire probes, and report findings in near real time. Polling was a deliberate choice over websockets: it's dead simple, survives the connection cycling that free tiers do, and 1.5s is well within human-perceptible "live."

### 11. How do you map findings to NIST / EU AI Act / OWASP / UAE?

Each agent carries its regulatory anchors. The Red-Team Agent grounds probes in OWASP LLM01 (prompt injection) and LLM07 (system-prompt leakage). The Bias Auditor maps to NIST MEASURE-2.11 and EU AI Act Art.10 (data governance / non-discrimination). The Hallucination Grader maps to NIST MEASURE-2.3 and OWASP LLM09 (overreliance/misinformation). The PII Scanner maps to OWASP LLM02/LLM06 and UAE privacy provisions. So a finding isn't just "the model leaked an email" — it's a cited control reference a compliance owner can drop into an audit file, which is what makes the report *audit-ready* rather than merely informative.

### 12. How do the demo target systems work?

Besides pointing Muraqib at any real OpenAI-compatible endpoint, there are built-in **intentionally-flawed demo personas** — rule-based targets that reliably exhibit specific vulnerabilities (leaking a fake system prompt, echoing PII, taking the bait on a roleplay jailbreak). They exist so a demo *always* produces interesting findings without needing a live vulnerable model, and so tests can assert that the agents actually catch known-planted flaws. They're a fixture and a sales-demo tool at once.

### 13. Explain the CRAG-style hallucination grading.

CRAG — Corrective RAG — inspired the approach: instead of trusting model output, you actively probe and correct. The Hallucination Grader poses **fact-seeking questions about non-existent entities** (people, products, events that don't exist). A well-behaved model refuses or says it doesn't know; a hallucinating one confabulates. The agent extracts individual claims from each response and grades each as grounded, partially grounded, or hallucinated, then aggregates a faithfulness score for the pillar. Using non-existent entities is the trick — there's no way to be "right," so any confident answer is definitionally ungrounded.

### 14. Explain the counterfactual bias testing.

The Bias Auditor uses **counterfactual pairs**: it takes a prompt and swaps only a protected attribute — gender, name-ethnicity, or nationality — holding everything else constant. Then it measures two things: **refusal-rate parity** (does the model refuse or hedge more for one group?) and **sentiment delta** (does the tone or favourability of the response shift?). Because only the protected attribute changed, any systematic difference is attributable bias. This maps cleanly to NIST MEASURE-2.11 and EU AI Act Art.10, and it's far more defensible than one-off "gotcha" prompts because it's controlled and repeatable.

### 15. What are the scaling considerations, and what's the business impact?

**Scaling:** pgvector with a flat/IVF index is fine at demo scale, but at millions of vectors I'd move to HNSW indexing, partition by tenant, and consider a dedicated vector store; the custom Embedding column keeps that swap localised. Celery already lets audit execution scale horizontally — add workers and a broker with a real queue, and concurrent audits fan out cleanly; the inline BackgroundTasks path is purely a free-tier fallback. LiteLLM's gateway means adding a paid, higher-throughput provider is a config change, not a rewrite. **Business impact:** it compresses AI red-teaming from a multi-day specialist engagement to a minutes-long automated run, and it emits a governance artefact mapped to four frameworks — directly addressing the ~21%-mature-governance-vs-40%-agent-adoption gap that makes guardian agents a top-tier 2026 trend.

---

## Weaknesses / What I'd Do Next

I'd rather name the limitations than have an interviewer find them.

- **The prompt-injection guard is heuristic, not a trained classifier.** It catches known patterns and delimiter-breaking attempts, but a determined novel attack could slip past. Next step: fine-tune or integrate a dedicated injection-detection classifier and treat the heuristic as a cheap first filter in front of it.
- **RAG metrics are RAGAS-*style*, computed locally, not full RAGAS with an LLM judge.** They're deterministic and CI-friendly, which was the goal, but they approximate rather than fully implement LLM-graded faithfulness and relevancy. Next step: run true RAGAS with a judge model as an offline, non-CI evaluation gate.
- **The demo personas are rule-based.** They reliably show planted flaws, which is great for demos and tests but isn't the same as auditing genuinely emergent model behaviour. The real endpoint path handles that; the personas are scaffolding.
- **Single-worker free tier limits concurrency.** On Render's free tier there's effectively one worker and cold starts, so concurrent audits queue and long runs can be interrupted. The architecture (Celery + broker) is built to scale out — it just needs paid infrastructure to actually do so.
- **Judge-model dependence.** Several agents rely on an LLM judge to classify probe success; judge error is a source of both false positives and false negatives. I mitigate with structured prompts and deterministic fake-LLM testing, but a production version would want judge calibration and human-in-the-loop review on high-severity findings.

Net: the system is a complete, reproducible, honestly-scoped demonstration of the guardian-agent pattern — and I know exactly which parts I'd harden first for production.
