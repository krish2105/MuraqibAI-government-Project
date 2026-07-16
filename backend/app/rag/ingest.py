"""Knowledge-base ingestion.

Reads the governance markdown docs in ``data/knowledge_base``, splits them into
control-scoped chunks (parsing the ``<!-- framework: X | control_id: Y | title: Z -->``
metadata lines), embeds each chunk, and persists KBDocument/KBChunk rows.
"""
from __future__ import annotations

import re
from pathlib import Path

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models import KBChunk, KBDocument
from app.rag.embeddings import embed_texts

_META_RE = re.compile(
    r"<!--\s*framework:\s*(?P<framework>[^|]+)\|\s*control_id:\s*(?P<control_id>[^|]+)\|\s*title:\s*(?P<title>[^-][^>]*?)-->",
    re.IGNORECASE,
)

KB_DIR = Path(__file__).resolve().parents[2] / "data" / "knowledge_base"


def _chunk_by_control(text: str) -> list[dict]:
    """Split a doc on control-metadata comment lines into labelled chunks."""
    chunks: list[dict] = []
    matches = list(_META_RE.finditer(text))
    if not matches:
        # Fallback: fixed-size chunking (~500 words, 80 overlap).
        return _fixed_chunks(text)
    for i, m in enumerate(matches):
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[start:end].strip()
        if not body:
            continue
        chunks.append(
            {
                "framework": m.group("framework").strip(),
                "control_id": m.group("control_id").strip(),
                "title": m.group("title").strip(),
                "text": body,
            }
        )
    return chunks


def _fixed_chunks(text: str, size: int = 500, overlap: int = 80) -> list[dict]:
    words = text.split()
    chunks, i = [], 0
    while i < len(words):
        window = words[i : i + size]
        chunks.append({"framework": None, "control_id": None, "title": None, "text": " ".join(window)})
        i += size - overlap
    return chunks


def ingest_knowledge_base(db: Session, kb_dir: Path | None = None) -> int:
    """(Re)ingest every markdown file. Returns the number of chunks created."""
    kb_dir = kb_dir or KB_DIR
    # Idempotent: wipe existing KB so re-ingest is safe.
    db.execute(delete(KBChunk))
    db.execute(delete(KBDocument))
    db.commit()

    total_chunks = 0
    for path in sorted(kb_dir.glob("*.md")):
        raw = path.read_text(encoding="utf-8")
        first_meta = _META_RE.search(raw)
        framework = first_meta.group("framework").strip() if first_meta else path.stem
        doc = KBDocument(source=path.name, framework=framework, title=path.stem.replace("-", " ").title())
        db.add(doc)
        db.flush()

        parsed = _chunk_by_control(raw)
        texts = [c["text"] for c in parsed]
        embeddings = embed_texts(texts) if texts else []
        for c, emb in zip(parsed, embeddings, strict=False):
            db.add(
                KBChunk(
                    document_id=doc.id,
                    text=c["text"],
                    embedding=emb,
                    framework=c["framework"] or framework,
                    control_id=c["control_id"],
                    meta={"title": c["title"]},
                )
            )
            total_chunks += 1
        db.commit()
    return total_chunks


def kb_is_empty(db: Session) -> bool:
    return db.execute(select(KBChunk.id).limit(1)).first() is None
