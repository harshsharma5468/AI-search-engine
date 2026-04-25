from pydantic import BaseModel, Field


class IngestResult(BaseModel):
    document_id: str
    filename: str
    title: str
    chunks_created: int
    status: str = "ingested"


class IngestBatchResult(BaseModel):
    ingested: list[IngestResult] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
