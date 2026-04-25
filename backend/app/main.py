from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.models import Document
from app.db.session import Base, engine, get_db
from app.schemas.search import SearchRequest, SearchResponse
from app.services.hybrid_search import hybrid_search
from app.services.ingest_service import ingest_uploads

settings = get_settings()


def init_db_with_retry(max_attempts: int = 20, delay_seconds: float = 1.5):
    import time
    from sqlalchemy.exc import OperationalError

    for attempt in range(1, max_attempts + 1):
        try:
            Base.metadata.create_all(bind=engine)
            return
        except OperationalError:
            if attempt == max_attempts:
                raise
            time.sleep(delay_seconds)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db_with_retry()
    yield


app = FastAPI(title=settings.app_name, version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "environment": settings.environment,
    }


@app.post("/ingest")
async def ingest(files: list[UploadFile] = File(...), db: Session = Depends(get_db)):
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded")
    result = await ingest_uploads(db, files)
    return result


@app.post("/search", response_model=SearchResponse)
async def search(request: SearchRequest, db: Session = Depends(get_db)):
    result = await hybrid_search(db, request.query, request.top_k)
    return result


@app.get("/documents")
def list_documents(db: Session = Depends(get_db)):
    docs = db.query(Document).order_by(Document.created_at.desc()).all()
    return [
        {
            "id": str(doc.id),
            "title": doc.title,
            "filename": doc.filename,
            "mime_type": doc.mime_type,
            "created_at": doc.created_at.isoformat(),
            "chunks": len(doc.chunks),
        }
        for doc in docs
    ]
