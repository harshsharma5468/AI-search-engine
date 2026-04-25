from pydantic import BaseModel


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5


class SearchResponse(BaseModel):
    query: str
    answer: str
    sources: list[dict]
    cached: bool
    source_type: str = "web"
