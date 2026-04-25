from __future__ import annotations

import os
from functools import lru_cache

from openai import OpenAI

from app.core.config import get_settings

settings = get_settings()


@lru_cache
def get_openai_client() -> OpenAI:
    api_key = settings.openai_api_key or os.getenv("OPENAI_API_KEY", "")
    return OpenAI(api_key=api_key) if api_key else OpenAI()


def rewrite_query(query: str) -> str:
    if not settings.enable_query_rewrite:
        return query.strip()
    cleaned = " ".join(query.strip().split())
    if len(cleaned.split()) <= 3:
        return cleaned
    # lightweight deterministic rewrite; avoids extra model call for speed
    return cleaned.rstrip("?!.").strip()


def build_context_block(chunks: list[dict]) -> str:
    parts = []
    for i, chunk in enumerate(chunks, start=1):
        source = f"[Source {i} | {chunk['title']} | page {chunk.get('page_number') or 'N/A'}]"
        parts.append(f"{source}\n{chunk['content']}")
    return "\n\n".join(parts)


def generate_answer(question: str, chunks: list[dict]) -> tuple[str, str]:
    provider = settings.llm_provider.lower()
    if provider != "openai" or not (settings.openai_api_key or os.getenv("OPENAI_API_KEY")):
        return _mock_answer(question, chunks), "mock"

    context = build_context_block(chunks)
    prompt = f"""
You are a careful AI search engine assistant.

Rules:
- Answer ONLY using the provided context.
- If the answer is not in the context, reply exactly: I don't know
- Be concise and factual.
- Do not mention hidden reasoning.
- Cite sources in-line like [Source 1], [Source 2] when supported by the context.

Context:
{context}

Question:
{question}
""".strip()

    client = get_openai_client()
    response = client.responses.create(
        model=settings.openai_model,
        input=prompt,
    )
    text = getattr(response, "output_text", None)
    if not text:
        try:
            text = response.output[0].content[0].text
        except Exception:
            text = "I don't know"
    return text.strip(), settings.openai_model


def _mock_answer(question: str, chunks: list[dict]) -> str:
    if not chunks:
        return "I don't know"
    best = chunks[0]["content"]
    return f"Based on the retrieved context: {best[:500]}"
