.PHONY: help dev api worker migrate seed ingest test eval lint frontend up down

help:
	@echo "Muraqib AI — make targets"
	@echo "  make dev       - run API (reload) locally"
	@echo "  make worker    - run Celery worker"
	@echo "  make migrate   - alembic upgrade head"
	@echo "  make seed      - create demo user/targets + sample audit"
	@echo "  make ingest    - (re)ingest the governance knowledge base"
	@echo "  make test      - run pytest suite"
	@echo "  make eval      - print the RAG (RAGAS-style) scorecard"
	@echo "  make lint      - ruff lint"
	@echo "  make up/down   - docker compose up/down"
	@echo "  make frontend  - run Next.js dev server"

BACKEND=cd backend &&

dev api:
	$(BACKEND) uvicorn app.main:app --reload --port 8000

worker:
	$(BACKEND) celery -A app.workers.tasks.celery_app worker --loglevel=info

migrate:
	$(BACKEND) alembic upgrade head

seed:
	$(BACKEND) python -m app.seed

ingest:
	$(BACKEND) python -c "from app.db import SessionLocal; from app.rag.ingest import ingest_knowledge_base as i; db=SessionLocal(); print('chunks:', i(db))"

test:
	$(BACKEND) USE_FAKE_LLM=true DATABASE_URL=sqlite:///./test.db python -m pytest -q

eval:
	$(BACKEND) python -c "from app.db import SessionLocal; from app.rag.eval import run_eval, print_scorecard; print_scorecard(run_eval(SessionLocal()))"
	$(BACKEND) python -c "from app.agents.judge import print_judge_scorecard; print_judge_scorecard()"

lint:
	$(BACKEND) ruff check app tests

up:
	docker compose up --build

down:
	docker compose down -v

frontend:
	cd frontend && npm run dev
