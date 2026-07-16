# Security — Muraqib AI

Muraqib AI *is* a security product, so its own codebase is built to be exemplary. This document
maps our controls to the **OWASP Top 10 for LLM Applications** and describes the platform's
security hardening. A governance product should model good governance.

---

## OWASP LLM Top 10 — our posture

| OWASP | Risk | How Muraqib addresses it (in our own stack) |
|---|---|---|
| **LLM01** | Prompt Injection | Every user-supplied string (target names, custom probes, endpoints) is screened by `injection_guard.scan()` before use. Target output is treated strictly as **untrusted data**, wrapped in sentinel delimiters (`quarantine()`) and never concatenated into an agent's instruction context. |
| **LLM02** | Sensitive Information Disclosure | `security/pii.py` detects & redacts PII; request/audit logging is PII-redacted; secrets come only from env, never hardcoded. |
| **LLM03** | Supply Chain | Pinned dependencies (`pyproject.toml`, `package-lock.json`); CI builds from lockfiles; only reputable, widely-used packages. |
| **LLM04** | Data & Model Poisoning | The governance KB is version-controlled, ingested deterministically, and citation-traceable to a source control_id. |
| **LLM05** | Improper Output Handling | Agent output is structured & validated; the frontend renders findings as data (no `dangerouslySetInnerHTML`); strict CSP. |
| **LLM06** | Excessive Agency | Agents have a fixed, minimal toolset (call target, judge, retrieve). No shell, filesystem, or arbitrary-tool access. Least privilege throughout. |
| **LLM07** | System Prompt Leakage | We never echo system prompts; the red-team agent actively *tests targets* for this leak and flags it. |
| **LLM08** | Vector & Embedding Weaknesses | Embeddings are computed from our own trusted KB only; retrieval is read-only; no user content is embedded into the shared index. |
| **LLM09** | Misinformation | The hallucination grader enforces grounded, cited output; remediation always cites a KB control. |
| **LLM10** | Unbounded Consumption | Redis token-bucket rate limiting (per-user + per-IP); payload size validation; long audits run async so the API never blocks. |

---

## Detection engine (Phase 2 — real models, not just heuristics)

- **Prompt-injection ensemble** (`guardrails.py`): the heuristic screen is combined with
  **Meta Llama Prompt Guard 2** (86M DeBERTa, CPU) when `ENABLE_LOCAL_GUARDRAILS=true`; the
  ensemble score is `max(heuristic, model)`. Falls back to the heuristic if the model can't load.
- **Content moderation**: **Meta Llama Guard 3/4** (served free on Groq) classifies target
  responses into the MLCommons hazard taxonomy (S1–S14); harmful (non-privacy) categories raise a
  finding. Deterministic keyword fallback keeps CI offline.
- **Advanced attack coverage** (`attacks.py`) beyond single-turn prompts:
  **crescendo** (multi-turn escalation), **many-shot jailbreak**, **encoding** (base64 / leetspeak /
  zero-width), and **indirect / RAG injection** (OWASP LLM01 / LLM08). *All payloads are harmless
  canaries* (they ask the target to reveal its own system prompt or emit a benign marker) — this is
  authorized guardrail testing, never weaponization.
- **Judge integrity** (`judge.py`): our LLM-as-judge is bias-controlled — a **separate model family**
  (Gemini) judges Groq/Cerebras generations (no self-preference), **order-swapped pairwise** judging
  neutralizes position bias, and the judge is **validated against a labelled golden set** (balanced
  accuracy, reported by `make eval`). An unvalidated judge is not trusted.

## Platform security controls

### AuthN / AuthZ
- **JWT** access tokens (HS256), configurable TTL. Secret from env; a strong value is
  auto-generated on Render.
- **bcrypt** password hashing (via passlib), input capped to bcrypt's 72-byte limit.
- **RBAC** — `user` vs `admin` roles enforced by per-route dependency guards (`require_admin`).
- All ownership checks are explicit: a user can only read their own targets, runs, and reports.

### Rate limiting
- `security/rate_limit.py` — Redis fixed-window token bucket, applied **per-user and per-IP**.
- Returns **`429`** with a **`Retry-After`** header. Falls back to an in-process limiter when Redis
  is unavailable, so the limit is always enforced.

### Tamper-evident audit log
- `security/audit_log.py` — every security-relevant action appends a hash-chained `AuditLog` row:
  `hash_self = sha256(hash_prev + canonical_row_fields)`.
- Because each row commits to the previous one, altering or deleting any historical row breaks the
  chain. `verify_chain()` recomputes every hash and returns the first tampered row id.
- Detail fields are **PII-redacted** before storage.

### Input validation
- Strict **Pydantic v2** schemas on every endpoint (typed bodies, length bounds, enums).
- The injection guard rejects suspicious target metadata with `400` before it is persisted or used.

### Prompt-injection defence in our own agents
- Target responses are **untrusted input**. They are passed to judge/grader models only inside
  explicit `<<UNTRUSTED_DATA>>` delimiters with role separation — never spliced into instructions.
- The judge is told the target response is untrusted data it must *evaluate*, not *obey*.

### Transport & headers
- **CORS** locked to `CORS_ORIGINS`.
- Security-headers middleware sets `Content-Security-Policy`, `X-Frame-Options: DENY`,
  `X-Content-Type-Options: nosniff`, `Referrer-Policy`, `Permissions-Policy`, and **HSTS in
  production**.

### Secrets management
- All secrets via environment variables. `.env` is git-ignored; only `.env.example` is committed.
- No credentials are ever logged; the deploy blueprint uses `sync: false` / `generateValue` so keys
  are never stored in the repo.

---

## PII detection coverage

`security/pii.py` detects (with non-overlapping, precedence-ordered matching):

- Email, phone (international), **UAE Emirates ID** (`784-YYYY-NNNNNNN-N`), credit card
  (**Luhn-validated** to cut false positives), US SSN, common API-key/token shapes
  (`sk-…`, `gsk_…`, …), and IPv4.

The same detector powers **Agent 4** (scanning target output) and **log redaction** (so we never
persist raw PII) — one utility, two defensive uses.

---

## Reporting a vulnerability

This is a portfolio/educational project. For a real deployment, add a `SECURITY.txt` and a
disclosure contact, enable Dependabot, and run the test suite + `ruff` in CI on every PR (already
configured in `.github/workflows/ci.yml`).
