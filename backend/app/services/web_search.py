import asyncio
from typing import Any

import httpx
from duckduckgo_search import DDGS
from openai import AsyncOpenAI

from app.core.config import get_settings

settings = get_settings()
client = AsyncOpenAI(api_key=settings.openai_api_key)


async def search_web(query: str, top_k: int = 5) -> dict[str, Any]:
    """Search the web and generate an AI answer."""
    try:
        # Web search using DuckDuckGo
        search_results = await asyncio.to_thread(_search_ddg, query, top_k)

        if not search_results:
            return {
                "query": query,
                "answer": "No search results found.",
                "sources": [],
                "cached": False,
            }

        # Format search results for context
        context = "\n".join(
            [
                f"- {r.get('title', 'Untitled')}: {r.get('body', '')} (Source: {r.get('href', '')})"
                for r in search_results
            ]
        )

        # Generate answer using OpenAI
        try:
            response = await client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful AI assistant that answers questions based on web search results. Provide accurate, concise answers.",
                    },
                    {
                        "role": "user",
                        "content": f"Question: {query}\n\nSearch Results:\n{context}\n\nProvide a comprehensive answer based on these results.",
                    },
                ],
                temperature=0.7,
                max_tokens=500,
            )
            answer = response.choices[0].message.content
        except Exception as e:
            answer = f"Error generating answer: {str(e)}"

        # Format sources
        sources = [
            {
                "title": r.get("title", "Untitled"),
                "url": r.get("href", ""),
                "snippet": r.get("body", ""),
            }
            for r in search_results
        ]

        return {
            "query": query,
            "answer": answer,
            "sources": sources,
            "cached": False,
        }

    except Exception as e:
        return {
            "query": query,
            "answer": f"Error during search: {str(e)}",
            "sources": [],
            "cached": False,
        }


def _search_ddg(query: str, max_results: int = 5) -> list[dict]:
    """Search using DuckDuckGo."""
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
            return results
    except Exception as e:
        print(f"Search error: {e}")
        return []
