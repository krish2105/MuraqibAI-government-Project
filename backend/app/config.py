"""Central configuration via pydantic-settings.

Every tunable comes from an environment variable (see ``.env.example``).
Nothing sensitive is ever hardcoded — secrets are read from the environment only.
"""
from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    # --- App ---
    app_name: str = "Muraqib AI"
    environment: str = Field(default="development")
    debug: bool = Field(default=True)

    # --- LLM providers (all free, no credit card) ---
    groq_api_key: str = Field(default="")
    gemini_api_key: str = Field(default="")
    cerebras_api_key: str = Field(default="")
    ollama_base_url: str = Field(default="http://localhost:11434")

    # LiteLLM ordered fallback list
    llm_primary: str = Field(default="groq/llama-3.3-70b-versatile")
    llm_judge: str = Field(default="gemini/gemini-2.5-flash")
    llm_fallback: str = Field(default="cerebras/llama-3.3-70b")
    # Content-moderation guardrail (Llama Guard on Groq). Free tier.
    llm_guard: str = Field(default="groq/meta-llama/llama-guard-4-12b")

    # Local Prompt-Guard-2 injection classifier (transformers, CPU). Off by default
    # so CI/offline stays dependency-light; the heuristic guard is the fallback.
    enable_local_guardrails: bool = Field(default=False)
    prompt_guard_model: str = Field(default="meta-llama/Llama-Prompt-Guard-2-86M")

    # When true, the LLM gateway returns deterministic canned output (CI / offline).
    use_fake_llm: bool = Field(default=False)

    # --- Infra ---
    database_url: str = Field(
        default="postgresql+psycopg://muraqib:muraqib@localhost:5432/muraqib"
    )
    redis_url: str = Field(default="redis://localhost:6379/0")
    # When true, audits are dispatched to a Celery worker; otherwise run inline
    # via FastAPI BackgroundTasks (works with no worker — great for demo/free tier).
    use_celery: bool = Field(default=False)

    # --- Security ---
    jwt_secret: str = Field(default="change-me-in-prod")
    jwt_algorithm: str = Field(default="HS256")
    access_token_minutes: int = Field(default=60)
    rate_limit_per_minute: int = Field(default=30)
    cors_origins: str = Field(default="http://localhost:3000")

    # --- Continuous monitoring ---
    monitor_cron_secret: str = Field(default="")  # shared secret for the run-due cron trigger
    drift_alert_threshold: float = Field(default=10.0)  # score-drop points that raise a drift alert

    # --- Observability (optional, free) ---
    langfuse_public_key: str = Field(default="")
    langfuse_secret_key: str = Field(default="")
    langfuse_host: str = Field(default="https://cloud.langfuse.com")

    # --- RAG ---
    embedding_model: str = Field(default="BAAI/bge-small-en-v1.5")
    reranker_model: str = Field(default="BAAI/bge-reranker-v2-m3")
    embedding_dim: int = Field(default=384)

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def is_prod(self) -> bool:
        return self.environment.lower() in {"production", "prod"}


@lru_cache
def get_settings() -> Settings:
    """Cached singleton — import ``settings`` everywhere."""
    return Settings()


settings = get_settings()
