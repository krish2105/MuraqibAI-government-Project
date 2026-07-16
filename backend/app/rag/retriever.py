"""Hybrid retrieval over the governance KB.

Pipeline: dense (cosine over embeddings, top-20) UNION sparse (BM25, top-20)
-> cross-encoder rerank (bge-reranker; skipped in fake mode) -> top-k.

Because the KB is small (hundreds of chunks) we load candidates into memory and
score in Python — fully portable across SQLite (tests) and Postgres (prod). At
larger scale the dense stage would push cosine into a pgvector ``<=>`` query.
"""
from __future__ import annotations

from dataclasses import dataclass

from rank_bm25 import BM25Okapi
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.models import KBChunk
from app.rag.embeddings import cosine, embed_one

_reranker = None


@dataclass
class RetrievedChunk:
    id: int
    text: str
    framework: str | None
    control_id: str | None
    title: str | None
    score: float

    def as_citation(self) -> dict:
        return {
            "chunk_id": self.id,
            "framework": self.framework,
            "control_id": self.control_id,
            "title": self.title,
        }


def _tokenize(text: str) -> list[str]:
    return [t for t in text.lower().split() if t]


def _load_reranker():
    global _reranker
    if _reranker is None:
        from sentence_transformers import CrossEncoder

        _reranker = CrossEncoder(settings.reranker_model)
    return _reranker


def retrieve(db: Session, query: str, k: int = 5, use_rerank: bool = True) -> list[RetrievedChunk]:
    """Hybrid retrieve top-k KB chunks for ``query``."""
    chunks = db.execute(select(KBChunk)).scalars().all()
    if not chunks:
        return []

    # --- Dense ---
    q_emb = embed_one(query)
    dense_scores = {c.id: cosine(q_emb, c.embedding) if c.embedding else 0.0 for c in chunks}

    # --- Sparse (BM25) ---
    corpus = [_tokenize(c.text) for c in chunks]
    bm25 = BM25Okapi(corpus)
    bm25_raw = bm25.get_scores(_tokenize(query))
    max_bm = max(bm25_raw) if len(bm25_raw) and max(bm25_raw) > 0 else 1.0
    sparse_scores = {c.id: bm25_raw[i] / max_bm for i, c in enumerate(chunks)}

    # --- Fuse: take top-20 from each, union, weighted sum ---
    by_id = {c.id: c for c in chunks}
    top_dense = sorted(dense_scores, key=dense_scores.get, reverse=True)[:20]
    top_sparse = sorted(sparse_scores, key=sparse_scores.get, reverse=True)[:20]
    candidate_ids = set(top_dense) | set(top_sparse)
    fused = {
        cid: 0.5 * dense_scores.get(cid, 0.0) + 0.5 * sparse_scores.get(cid, 0.0)
        for cid in candidate_ids
    }
    ranked_ids = sorted(fused, key=fused.get, reverse=True)

    # --- Cross-encoder rerank (production path) ---
    if use_rerank and not settings.use_fake_llm and len(ranked_ids) > 1:
        try:
            reranker = _load_reranker()
            pairs = [(query, by_id[cid].text) for cid in ranked_ids]
            rr = reranker.predict(pairs)
            ranked_ids = [cid for _, cid in sorted(zip(rr, ranked_ids, strict=False), reverse=True)]
            fused = {
                cid: float(score)
                for cid, score in zip(ranked_ids, sorted(rr, reverse=True), strict=False)
            }
        except Exception:
            pass  # fall back to fused order

    out = []
    for cid in ranked_ids[:k]:
        c = by_id[cid]
        out.append(
            RetrievedChunk(
                id=c.id,
                text=c.text,
                framework=c.framework,
                control_id=c.control_id,
                title=(c.meta or {}).get("title") if c.meta else None,
                score=round(float(fused.get(cid, 0.0)), 4),
            )
        )
    return out
