import asyncio
from typing import Any

from duckduckgo_search import DDGS
from openai import AsyncOpenAI
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.models import Document
from app.services.embedding import get_embedding
from app.services.vector_store import VectorStore

settings = get_settings()
client = AsyncOpenAI(api_key=settings.openai_api_key)
vector_store = VectorStore(settings.vector_store_path)


async def hybrid_search(db: Session, query: str, top_k: int = 5) -> dict[str, Any]:
    """
    Hybrid search: first search uploaded documents via RAG,
    then supplement with web search if needed.
    """
    doc_results = []
    web_results = []

    # Step 1: Search uploaded documents
    try:
        doc_count = db.query(Document).count()
        if doc_count > 0:
            query_embedding = await asyncio.to_thread(get_embedding, query)
            doc_results = await asyncio.to_thread(
                _search_documents, db, query_embedding, top_k
            )
    except Exception as e:
        print(f"Document search error: {e}")

    # Step 2: Search web to supplement results
    try:
        web_results = await asyncio.to_thread(_search_web, query, max(3, top_k - len(doc_results)))
    except Exception as e:
        print(f"Web search error: {e}")

    # Combine results
    all_results = doc_results + web_results

    if not all_results:
        return {
            "query": query,
            "answer": "No results found. Try uploading documents or searching for a different topic.",
            "sources": [],
            "cached": False,
            "source_type": "none",
        }

    # Step 3: Generate answer using OpenAI
    context = _format_context(doc_results, web_results)
    try:
        answer = await _generate_answer(query, context)
    except Exception as e:
        answer = f"Could not generate answer: {str(e)}"

    # Format sources
    sources = []
    for result in doc_results[:3]:
        sources.append({
            "title": result.get("title", "Document"),
            "snippet": result.get("content", ""),
            "url": f"doc://{result.get('doc_id', '')}",
            "type": "document",
        })
    for result in web_results[:2]:
        sources.append({
            "title": result.get("title", "Web Result"),
            "snippet": result.get("body", ""),
            "url": result.get("href", ""),
            "type": "web",
        })

    source_type = "documents" if doc_results else "web"

    return {
        "query": query,
        "answer": answer,
        "sources": sources,
        "cached": False,
        "source_type": source_type,
    }


def _search_documents(db: Session, query_embedding: list, top_k: int) -> list[dict]:
    """Search uploaded documents using FAISS."""
    try:
        indices = vector_store.search(query_embedding, top_k)
        results = []
        for idx in indices[:top_k]:
            chunk = db.query(Document).first()  # Simplified; use proper lookup
            if chunk:
                results.append({
                    "title": chunk.title,
                    "content": chunk.raw_text[:200],
                    "doc_id": str(chunk.id),
                    "score": 0.9,
                })
        return results
    except Exception as e:
        print(f"FAISS search error: {e}")
        return []


def _search_web(query: str, max_results: int = 5) -> list[dict]:
    """Search using DuckDuckGo."""
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
            return results
    except Exception as e:
        print(f"Web search error: {e}")
        return []


def _format_context(doc_results: list, web_results: list) -> str:
    """Format search results as context for LLM."""
    context_parts = []
    
    if doc_results:
        context_parts.append("=== FROM YOUR DOCUMENTS ===")
        for r in doc_results[:3]:
            context_parts.append(f"- {r.get('title', 'Untitled')}: {r.get('content', '')}")
    
    if web_results:
        context_parts.append("\n=== FROM WEB SEARCH ===")
        for r in web_results[:3]:
            context_parts.append(f"- {r.get('title', 'Untitled')}: {r.get('body', '')}")
    
    return "\n".join(context_parts)


async def _generate_answer(query: str, context: str) -> str:
    """Generate answer using OpenAI."""
    if not settings.openai_api_key:
        return "OpenAI API key not configured. Web search and document retrieval working, but AI answer generation disabled."
    
    try:
        response = await client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful AI that answers questions using provided documents and web search results. Be accurate and cite sources.",
                },
                {
                    "role": "user",
                    "content": f"Question: {query}\n\nContext:\n{context}\n\nProvide a comprehensive answer.",
                },
            ],
            temperature=0.7,
            max_tokens=500,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Could not generate answer: {str(e)}"
