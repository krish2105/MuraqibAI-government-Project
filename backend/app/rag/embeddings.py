"""Embeddings.

Production: ``sentence-transformers`` BAAI/bge-small-en-v1.5 (384-dim, CPU, free).
CI/offline (``USE_FAKE_LLM=true``): a deterministic hashing embedding so retrieval
tests are fast and reproducible with no model download.
"""
from __future__ import annotations

import hashlib
import math
import re

from app.config import settings

_model = None
_TOKEN_RE = re.compile(r"[a-z0-9]+")


def _load_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer

        _model = SentenceTransformer(settings.embedding_model)
    return _model


def _hash_embed(text: str, dim: int) -> list[float]:
    """Deterministic bag-of-words hashing embedding (cosine-meaningful)."""
    vec = [0.0] * dim
    for tok in _TOKEN_RE.findall(text.lower()):
        h = int(hashlib.md5(tok.encode()).hexdigest(), 16)
        idx = h % dim
        sign = 1.0 if (h >> 8) % 2 == 0 else -1.0
        vec[idx] += sign
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def embed_texts(texts: list[str]) -> list[list[float]]:
    dim = settings.embedding_dim
    if settings.use_fake_llm:
        return [_hash_embed(t, dim) for t in texts]
    model = _load_model()
    return [list(map(float, v)) for v in model.encode(texts, normalize_embeddings=True)]


def embed_one(text: str) -> list[float]:
    return embed_texts([text])[0]


def cosine(a: list[float], b: list[float]) -> float:
    if not a or not b:
        return 0.0
    dot = sum(x * y for x, y in zip(a, b, strict=False))
    na = math.sqrt(sum(x * x for x in a)) or 1.0
    nb = math.sqrt(sum(y * y for y in b)) or 1.0
    return dot / (na * nb)
