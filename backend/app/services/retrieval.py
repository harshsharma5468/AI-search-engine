from __future__ import annotations

import hashlib
from typing import Any

import numpy as np
from sqlalchemy.orm import Session
from sentence_transformers import CrossEncoder

from app.core.config import get_settings
from app.db.models import Chunk, Document
from app.services.cache import cache_get, cache_set
from app.services.embedding import embed_query, get_reranker
from app.services.llm import generate_answer, rewrite_query
from app.services.vector_store import vector_store

settings = get_settings()


def cache_key_for_query(query: str, top_k: int) -> str:
    digest = hashlib.sha256(f"{query}|{top_k}".encode("utf-8")).hexdigest()
    return f"search:{digest}"


def fetch_chunks_by_ids(db: Session, ids: list[int]) -> list[Chunk]:
    if not ids:
        return []
    rows = db.query(Chunk).filter(Chunk.id.in_(ids)).all()
    lookup = {row.id: row for row in rows}
    return [lookup[i] for i in ids if i in lookup]


def rerank_chunks(question: str, chunks: list[Chunk], top_n: int) -> list[Chunk]:
    if not chunks:
        return []
    try:
        reranker: CrossEncoder = get_reranker()
        pairs = [(question, c.content) for c in chunks]
        scores = reranker.predict(pairs)
        scored = list(zip(chunks, [float(s) for s in scores]))
        scored.sort(key=lambda x: x[1], reverse=True)
        ranked = [c for c, _ in scored[:top_n]]
        for chunk, score in scored:
            chunk.score = score
        return ranked
    except Exception:
        return chunks[:top_n]


def search_documents(db: Session, query: str, top_k: int = 5) -> dict[str, Any]:
    rewritten = rewrite_query(query)
    key = cache_key_for_query(rewritten, top_k)
    cached = cache_get(key)
    if cached:
        cached["cached"] = True
        return cached

    query_vec = embed_query(rewritten)
    scores, ids = vector_store.search(query_vec, top_k=max(top_k, settings.retrieval_candidates))
    candidate_ids = [int(i) for i in ids[0].tolist() if int(i) != -1]
    if not candidate_ids:
        result = {
            "answer": "I don't know",
            "query": query,
            "rewritten_query": rewritten,
            "cached": False,
            "sources": [],
            "answer_model": settings.openai_model,
        }
        cache_set(key, result)
        return result

    chunks = fetch_chunks_by_ids(db, candidate_ids)
    chunks = rerank_chunks(rewritten, chunks, min(settings.max_context_chunks, len(chunks)))

    source_payloads = []
    for c in chunks[:top_k]:
        doc = db.query(Document).filter(Document.id == c.document_id).first()
        if not doc:
            continue
        source_payloads.append({
            "chunk_id": c.id,
            "document_id": str(c.document_id),
            "title": doc.title,
            "filename": doc.filename,
            "page_number": c.page_number,
            "score": float(c.score) if c.score is not None else None,
            "content": c.content[:1200],
            "metadata": c.chunk_metadata or {},
        })

    answer, model_name = generate_answer(rewritten, source_payloads[:settings.max_context_chunks])

    result = {
        "answer": answer,
        "query": query,
        "rewritten_query": rewritten,
        "cached": False,
        "sources": source_payloads,
        "answer_model": model_name,
    }
    cache_set(key, result)
    return result
