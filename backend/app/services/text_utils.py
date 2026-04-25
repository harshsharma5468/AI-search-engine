import re
from io import BytesIO
from pathlib import Path
from typing import Iterable

from pypdf import PdfReader


def clean_text(text: str) -> str:
    text = text.replace("\x00", " ")
    text = re.sub(r"-\s*\n", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> list[dict]:
    reader = PdfReader(BytesIO(pdf_bytes))
    pages = []
    for idx, page in enumerate(reader.pages):
        try:
            text = page.extract_text() or ""
        except Exception:
            text = ""
        pages.append({"page_number": idx + 1, "text": clean_text(text)})
    return pages


def extract_text_from_txt_bytes(txt_bytes: bytes) -> str:
    try:
        text = txt_bytes.decode("utf-8")
    except UnicodeDecodeError:
        text = txt_bytes.decode("latin-1", errors="ignore")
    return clean_text(text)


def guess_title(filename: str) -> str:
    return Path(filename).stem.replace("_", " ").replace("-", " ").title()
