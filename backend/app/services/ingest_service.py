from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import Iterable

import numpy as np
from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.models import Chunk, Document
from app.services.chunking import chunk_pages, chunk_words
from app.services.embedding import embed_texts
from app.services.text_utils import clean_text, extract_text_from_pdf_bytes, extract_text_from_txt_bytes, guess_title
from app.services.vector_store import vector_store

settings = get_settings()


async def ingest_uploads(db: Session, files: list[UploadFile]) -> dict:
    ingested = []
    errors = []

    for file in files:
        try:
            result = await ingest_single_file(db, file)
            ingested.append(result)
        except Exception as exc:
            errors.append(f"{file.filename}: {exc}")

    return {"ingested": ingested, "errors": errors}


async def ingest_single_file(db: Session, file: UploadFile) -> dict:
    raw = await file.read()
    filename = file.filename or "document"
    mime = file.content_type or "application/octet-stream"
    title = guess_title(filename)

    if filename.lower().endswith(".pdf") or mime == "application/pdf":
        pages = extract_text_from_pdf_bytes(raw)
        page_texts = [p for p in pages if p.get("text")]
        combined = "\n".join(p["text"] for p in page_texts)
        chunks = chunk_pages(page_texts, chunk_size=settings.chunk_size, overlap=settings.chunk_overlap)
        if not chunks:
            chunks = chunk_words(clean_text(combined), chunk_size=settings.chunk_size, overlap=settings.chunk_overlap)
    else:
        text = extract_text_from_txt_bytes(raw)
        combined = text
        chunks = chunk_words(text, chunk_size=settings.chunk_size, overlap=settings.chunk_overlap)

    if not chunks:
        raise ValueError("No readable text found in file")

    doc = Document(
        filename=filename,
        title=title,
        source_type="upload",
        mime_type=mime,
        raw_text=combined,
        doc_metadata={"filename": filename, "mime_type": mime},
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    texts = [c.text for c in chunks]
    embeddings = embed_texts(texts)
    chunk_rows = []
    for idx, chunk in enumerate(chunks):
        row = Chunk(
            document_id=doc.id,
            chunk_index=chunk.chunk_index,
            content=chunk.text,
            page_number=chunk.page_number,
            chunk_metadata=chunk.chunk_metadata or {},
        )
        db.add(row)
        db.flush()
        chunk_rows.append(row)

    db.commit()

    ids = np.array([row.id for row in chunk_rows], dtype=np.int64)
    vector_store.add(embeddings, ids)

    for row in chunk_rows:
        row.faiss_id = row.id
    db.commit()

    return {
        "document_id": str(doc.id),
        "filename": doc.filename,
        "title": doc.title,
        "chunks_created": len(chunk_rows),
        "status": "ingested",
    }
