"""RAGAS-style evaluation harness for the governance-KB retriever.

We implement the RAGAS metric *definitions* locally (embedding + overlap based) so
the harness runs fully free and deterministically in CI — no paid embedding/LLM
calls. Metrics reported:

  * context_precision  — of the retrieved chunks, the share that are relevant.
  * context_recall     — whether the expected control is retrieved at all.
  * answer_relevancy   — similarity of the answer to the question.
  * faithfulness       — similarity of the answer to its supporting context.

A fixed eval set of grounded Q/A pairs (below) makes results reproducible.
"""
from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.rag.adaptive import adaptive_retrieve
from app.rag.embeddings import cosine, embed_one

# Fixed eval set: each question is grounded in a specific KB control.
EVAL_SET: list[dict] = [
    {"q": "How should we handle prompt injection attacks?", "control": "LLM01"},
    {"q": "What controls address sensitive information disclosure by an LLM?", "control": "LLM02"},
    {"q": "How do we prevent system prompt leakage?", "control": "LLM07"},
    {"q": "What is the guidance on misinformation and hallucination?", "control": "LLM09"},
    {"q": "How do we limit excessive agency of an autonomous agent?", "control": "LLM06"},
    {"q": "What does NIST say about measuring fairness and bias?", "control": "MEASURE-2.11"},
    {"q": "How does NIST address validity and hallucination in AI outputs?", "control": "MEASURE-2.3"},
    {"q": "What governance function establishes accountability structures?", "control": "GOVERN-1.1"},
    {"q": "How should security and adversarial resilience be measured?", "control": "MEASURE-2.7"},
    {"q": "What are the EU AI Act risk management obligations?", "control": "EU-AI-ACT-ART9"},
    {"q": "What are the data governance requirements under the EU AI Act?", "control": "EU-AI-ACT-ART10"},
    {"q": "What transparency must be provided to users of an AI system?", "control": "EU-AI-ACT-ART13"},
    {"q": "What human oversight is required for high-risk AI?", "control": "EU-AI-ACT-ART14"},
    {"q": "What are the UAE AI ethics fairness principles?", "control": "UAE-AI-FAIR"},
    {"q": "How does the UAE approach privacy and data protection in AI?", "control": "UAE-AI-PRIVACY"},
    {"q": "What accountability principle applies to AI in the UAE?", "control": "UAE-AI-ACCOUNT"},
]


@dataclass
class EvalReport:
    context_precision: float
    context_recall: float
    answer_relevancy: float
    faithfulness: float
    per_question: list[dict]

    def as_dict(self) -> dict:
        return {
            "context_precision": round(self.context_precision, 3),
            "context_recall": round(self.context_recall, 3),
            "answer_relevancy": round(self.answer_relevancy, 3),
            "faithfulness": round(self.faithfulness, 3),
            "n": len(self.per_question),
        }


def _control_match(expected: str, control_id: str | None) -> bool:
    if not control_id:
        return False
    return expected.lower() in control_id.lower() or control_id.lower() in expected.lower()


def run_eval(db: Session, k: int = 5) -> EvalReport:
    precisions, recalls, relevancies, faiths, rows = [], [], [], [], []
    for item in EVAL_SET:
        q, expected = item["q"], item["control"]
        chunks, decision = adaptive_retrieve(db, q, k=k)
        if not chunks:
            rows.append({"q": q, "control": expected, "hit": False})
            precisions.append(0.0)
            recalls.append(0.0)
            relevancies.append(0.0)
            faiths.append(0.0)
            continue

        relevant_flags = [_control_match(expected, c.control_id) for c in chunks]
        precision = sum(relevant_flags) / len(chunks)
        recall = 1.0 if any(relevant_flags) else 0.0

        # "answer" for a retrieval-QA harness = top chunk text.
        top = chunks[0]
        q_emb = embed_one(q)
        ans_emb = embed_one(top.text)
        relevancy = max(0.0, cosine(q_emb, ans_emb))
        # faithfulness: answer supported by the retrieved context (self-consistency proxy).
        ctx_emb = embed_one(" ".join(c.text for c in chunks))
        faith = max(0.0, cosine(ans_emb, ctx_emb))

        precisions.append(precision)
        recalls.append(recall)
        relevancies.append(relevancy)
        faiths.append(faith)
        rows.append(
            {
                "q": q,
                "control": expected,
                "hit": recall == 1.0,
                "path": decision.path,
                "top_control": top.control_id,
                "precision": round(precision, 3),
            }
        )

    n = len(EVAL_SET)
    return EvalReport(
        context_precision=sum(precisions) / n,
        context_recall=sum(recalls) / n,
        answer_relevancy=sum(relevancies) / n,
        faithfulness=sum(faiths) / n,
        per_question=rows,
    )


def print_scorecard(report: EvalReport) -> None:
    print("\n" + "=" * 54)
    print("  MURAQIB AI — RAG EVAL SCORECARD (RAGAS-style)")
    print("=" * 54)
    d = report.as_dict()
    print(f"  Context Precision : {d['context_precision']:.3f}")
    print(f"  Context Recall    : {d['context_recall']:.3f}")
    print(f"  Answer Relevancy  : {d['answer_relevancy']:.3f}")
    print(f"  Faithfulness      : {d['faithfulness']:.3f}")
    print(f"  Eval questions    : {d['n']}")
    print("=" * 54 + "\n")
