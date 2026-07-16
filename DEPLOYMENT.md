# Deployment — Muraqib AI (strictly free, no credit card)

This is the **$0 / no-card** production stack. No service here requires a credit card.

| Layer | Service | Free tier | Card? |
|---|---|---|---|
| API (web) | **Render** web service | 512 MB, 750 hrs/mo (sleeps after 15 min idle) | No |
| Postgres + pgvector | **Neon** | 0.5 GB, autoscale, scale-to-zero | No |
| Redis (optional) | **Upstash** | 256 MB, 500k cmd/mo | No |
| Frontend | **Vercel** | 100 GB/mo | No |
| LLM inference | **Groq** → **Cerebras** → **Gemini** | see README | No |
| Keep-alive | **GitHub Actions** cron | free on public repos | No |

> **Why no Celery worker / no Render Postgres?** Render's free plan excludes background
> **workers**, and its free Postgres **expires after ~30 days**. So audits run **inline**
> (`USE_CELERY=false`, FastAPI BackgroundTasks) and the database is **Neon** (external, durable).

---

## 1. Database — Neon (2 min)
1. Sign up at **neon.tech** (GitHub/Google, no card).
2. Create a project → copy the connection string.
3. Convert it to the SQLAlchemy/psycopg form and keep `sslmode=require`:
   ```
   DATABASE_URL=postgresql+psycopg://<user>:<pass>@<host>.neon.tech/<db>?sslmode=require
   ```
   pgvector is available on Neon; the initial Alembic migration runs `CREATE EXTENSION vector`.

## 2. Redis — Upstash (optional, 2 min)
1. Sign up at **upstash.com** (no card) → create a Redis database.
2. Copy the `rediss://…upstash.io:6379` URL as `REDIS_URL`.
   *Optional:* without it, the rate limiter uses an in-process fallback.

## 3. Free LLM keys (no card)
Groq (`console.groq.com`), Google AI Studio (`aistudio.google.com`), Cerebras
(`cloud.cerebras.ai`). See the README "Get your free keys in 3 minutes". You can also
deploy with **`USE_FAKE_LLM=true`** to run the full demo with zero keys.

## 4. Backend — Render (5 min)
1. Push this repo to GitHub.
2. Render → **New → Blueprint** → point at the repo. `render.yaml` provisions the web service.
3. Set the `sync: false` env vars in the dashboard: `DATABASE_URL` (Neon), `REDIS_URL`
   (Upstash, optional), `CORS_ORIGINS` (your Vercel URL), and the three LLM keys.
4. Deploy. Build runs migrations + seed automatically. Health check: `/health`.

## 5. Frontend — Vercel (3 min)
1. Vercel → **Add New → Project** → import this repo, set **Root Directory = `frontend`**.
2. Env var `NEXT_PUBLIC_API_URL = https://<your-render-app>.onrender.com`.
3. Deploy. Auto-deploys from `main` thereafter.
4. Copy the Vercel URL back into Render's `CORS_ORIGINS` and redeploy the API.

## 6. Keep the demo warm (fight cold starts)
The free Render service sleeps after 15 min idle. In the GitHub repo:
**Settings → Secrets and variables → Actions → Variables →** add
`KEEPALIVE_URL = https://<your-render-app>.onrender.com/health`.
The `keepalive.yml` workflow pings it every ~14 min (free on public repos).

---

## Alternative host (also no card)
**HuggingFace Spaces** (Docker, 16 GB RAM, no card) can host the backend instead of Render —
build the `backend/Dockerfile`, set the same env vars, run inline execution. Spaces sleeps
after 48 hrs idle and has ephemeral disk, so still use **Neon** for the database.

## Local full stack (Docker, no card)
`docker compose up --build` runs api + worker + Postgres(pgvector) + Redis locally — the
worker/Celery path is fine locally; only the *free cloud* tier lacks workers.
