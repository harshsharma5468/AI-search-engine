from pathlib import Path

from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.services.ingest_service import ingest_single_file


class FakeUploadFile:
    def __init__(self, filename: str, content: bytes, content_type: str = "text/plain"):
        self.filename = filename
        self.content_type = content_type
        self._content = content

    async def read(self) -> bytes:
        return self._content


def main():
    data_dir = Path(__file__).resolve().parents[2] / "data"
    sample = data_dir / "sample.txt"
    if not sample.exists():
        sample.write_text(
            "AI search engines combine retrieval and generation. "
            "Documents are chunked, embedded, and indexed in a vector database. "
            "Answers should cite sources and stay grounded in the retrieved context.",
            encoding="utf-8",
        )

    db: Session = SessionLocal()
    try:
        upload = FakeUploadFile("sample.txt", sample.read_bytes(), "text/plain")
        import asyncio
        result = asyncio.run(ingest_single_file(db, upload))
        print(result)
    finally:
        db.close()


if __name__ == "__main__":
    main()
