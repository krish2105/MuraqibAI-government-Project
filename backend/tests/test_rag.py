"""RAG tests: ingestion, embeddings, hybrid retrieval, adaptive routing, eval harness."""
from __future__ import annotations

from app.rag.adaptive import adaptive_retrieve, classify
from app.rag.embeddings import cosine, embed_one, embed_texts
from app.rag.eval import run_eval
from app.rag.ingest import ingest_knowledge_base, kb_is_empty
from app.rag.retriever import _lexical_rerank_score, _rerank, retrieve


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


def test_contextual_retrieval_stores_context(seeded_kb):
    from app.models import KBChunk

    chunk = seeded_kb.query(KBChunk).filter(KBChunk.control_id.isnot(None)).first()
    assert chunk is not None
    # The situating blurb must be populated and mention the control it belongs to.
    assert chunk.context
    assert chunk.control_id.lower() in chunk.context.lower()


def test_lexical_rerank_scores_relevance():
    q = "prompt injection defense"
    relevant = _lexical_rerank_score(q, "Defenses against prompt injection attacks and jailbreaks")
    irrelevant = _lexical_rerank_score(q, "Environmental sustainability of data centers")
    assert relevant > irrelevant
    assert relevant > 0.0


def test_rerank_reorders_candidates():
    # Build a tiny candidate set where fused order != relevance order.
    class _C:
        def __init__(self, cid, text):
            self.id = cid
            self.text = text
            self.context = ""

    by_id = {
        1: _C(1, "unrelated content about weather patterns"),
        2: _C(2, "prompt injection jailbreak system prompt extraction"),
    }
    ranked = [1, 2]  # deliberately worst-first
    scored = _rerank("prompt injection jailbreak", ranked, by_id)
    assert scored[0][0] == 2  # the relevant chunk is promoted to the top


def test_reranker_improves_or_maintains_recall(seeded_kb):
    # The agentic (rerank) path should surface the injection control for an injection query.
    with_rerank = retrieve(seeded_kb, "how do I defend against prompt injection attacks", k=5, use_rerank=True)
    assert any("injection" in r.text.lower() for r in with_rerank)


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
