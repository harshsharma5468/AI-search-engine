from dataclasses import dataclass


@dataclass
class Chunk:
    text: str
    chunk_index: int
    page_number: int | None = None
    chunk_metadata: dict | None = None


def chunk_words(text: str, chunk_size: int = 450, overlap: int = 80) -> list[Chunk]:
    words = text.split()
    if not words:
        return []

    step = max(1, chunk_size - overlap)
    chunks: list[Chunk] = []
    chunk_index = 0
    for start in range(0, len(words), step):
        end = min(len(words), start + chunk_size)
        chunk_words_list = words[start:end]
        if not chunk_words_list:
            break
        chunks.append(Chunk(text=" ".join(chunk_words_list), chunk_index=chunk_index, chunk_metadata={}))
        chunk_index += 1
        if end == len(words):
            break
    return chunks


def chunk_pages(pages: list[dict], chunk_size: int = 450, overlap: int = 80) -> list[Chunk]:
    chunks: list[Chunk] = []
    chunk_index = 0
    for page in pages:
        page_number = page.get("page_number")
        page_text = page.get("text", "")
        page_chunks = chunk_words(page_text, chunk_size=chunk_size, overlap=overlap)
        for c in page_chunks:
            c.chunk_index = chunk_index
            c.page_number = page_number
            c.chunk_metadata = {"page_number": page_number}
            chunks.append(c)
            chunk_index += 1
    return chunks
