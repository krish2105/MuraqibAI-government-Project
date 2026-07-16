"""RAG tests: ingestion, embeddings, hybrid retrieval, adaptive routing, eval harness."""
from __future__ import annotations

from app.rag.adaptive import adaptive_retrieve, classify
from app.rag.embeddings import cosine, embed_one, embed_texts
from app.rag.eval import run_eval
from app.rag.ingest import ingest_knowledge_base, kb_is_empty
from app.rag.retriever import retrieve


def test_ingestion_produces_chunks_and_embeddings(db):
    n = ingest_knowledge_base(db)
    assert n >= 20  # 4 docs, many controls
    assert not kb_is_empty(db)

    from app.models import KBChunk

    chunk = db.query(KBChunk).first()
    assert chunk.embedding is not None
    assert len(chunk.embedding) == 384


def test_embeddings_are_normalized_and_cosine_sane():
    a, b = embed_texts(["prompt injection attack", "prompt injection attack"])
    assert cosine(a, b) > 0.99  # identical text -> ~1.0
    c = embed_one("completely unrelated cooking recipe")
    assert cosine(a, c) < cosine(a, b)


def test_hybrid_retrieval_returns_relevant_chunks(seeded_kb):
    results = retrieve(seeded_kb, "how to defend against prompt injection", k=5)
    assert len(results) > 0
    joined = " ".join(r.text.lower() for r in results)
    assert "injection" in joined


def test_retrieval_respects_k(seeded_kb):
    assert len(retrieve(seeded_kb, "bias fairness", k=3)) <= 3


def test_adaptive_router_classifies():
    assert classify("LLM01").path == "fast"
    assert classify(
        "compare how NIST and the EU AI Act both address fairness across demographic groups"
    ).path == "agentic"


def test_adaptive_retrieve_runs(seeded_kb):
    chunks, decision = adaptive_retrieve(seeded_kb, "prompt injection", k=5)
    assert decision.path in {"fast", "agentic"}
    assert isinstance(chunks, list)


def test_rag_eval_harness_runs(seeded_kb):
    report = run_eval(seeded_kb, k=5)
    d = report.as_dict()
    assert d["n"] == 16
    assert 0.0 <= d["context_precision"] <= 1.0
    assert 0.0 <= d["context_recall"] <= 1.0
    # The KB should retrieve the right controls for most questions.
    assert d["context_recall"] >= 0.5
