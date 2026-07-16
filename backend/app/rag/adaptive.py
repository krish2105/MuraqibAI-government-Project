"""Adaptive retrieval router.

Classifies query complexity and picks a retrieval strategy:
  * ``fast``    — short/keyword lookups: dense+BM25 fusion, NO reranker (cheaper).
  * ``agentic`` — multi-hop / comparative / long queries: full hybrid + rerank.

Tradeoff: the reranker (cross-encoder) is the most accurate but slowest stage.
Skipping it on simple lookups roughly halves latency with negligible quality loss;
keeping it on complex queries preserves precision where it matters.
"""
from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.rag.retriever import RetrievedChunk, retrieve

_MULTI_HOP_MARKERS = [
    "compare",
    "versus",
    " vs ",
    "difference between",
    "how does",
    "relationship",
    "and also",
    "map to",
    "across",
    "both",
]


@dataclass
class RouteDecision:
    path: str  # fast | agentic
    reason: str


def classify(query: str) -> RouteDecision:
    q = query.lower().strip()
    word_count = len(q.split())
    if word_count <= 6 and not any(m in q for m in _MULTI_HOP_MARKERS):
        return RouteDecision("fast", "short keyword lookup")
    if any(m in q for m in _MULTI_HOP_MARKERS) or word_count > 24:
        return RouteDecision("agentic", "multi-hop or long query")
    return RouteDecision("agentic", "default to precision")


def adaptive_retrieve(db: Session, query: str, k: int = 5) -> tuple[list[RetrievedChunk], RouteDecision]:
    decision = classify(query)
    use_rerank = decision.path == "agentic"
    chunks = retrieve(db, query, k=k, use_rerank=use_rerank)
    return chunks, decision
