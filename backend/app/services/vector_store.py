from __future__ import annotations

import json
import threading
from pathlib import Path

import faiss
import numpy as np

from app.core.config import get_settings

settings = get_settings()


class FaissVectorStore:
    def __init__(self, index_path: Path | None = None, meta_path: Path | None = None):
        self.base_dir = settings.vector_store_path
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.index_path = index_path or self.base_dir / "index.faiss"
        self.meta_path = meta_path or self.base_dir / "index_meta.json"
        self._lock = threading.Lock()
        self.index = None
        self.dimension = None
        self._load()

    def _load(self):
        if self.index_path.exists():
            self.index = faiss.read_index(str(self.index_path))
            self.dimension = self.index.d
        else:
            self.index = None
            self.dimension = None

    def _ensure_index(self, dim: int):
        if self.index is None:
            base = faiss.IndexFlatIP(dim)
            self.index = faiss.IndexIDMap2(base)
            self.dimension = dim
        return self.index

    def save(self):
        if self.index is not None:
            faiss.write_index(self.index, str(self.index_path))
            payload = {"dimension": self.dimension}
            self.meta_path.write_text(json.dumps(payload), encoding="utf-8")

    def add(self, vectors: np.ndarray, ids: np.ndarray):
        if vectors.size == 0:
            return
        with self._lock:
            self._ensure_index(vectors.shape[1])
            ids = ids.astype("int64")
            vectors = vectors.astype("float32")
            self.index.add_with_ids(vectors, ids)
            self.save()

    def search(self, query_vector: np.ndarray, top_k: int):
        if self.index is None or self.index.ntotal == 0:
            return np.array([[]], dtype="float32"), np.array([[]], dtype="int64")
        if query_vector.ndim == 1:
            query_vector = np.expand_dims(query_vector, axis=0)
        scores, ids = self.index.search(query_vector.astype("float32"), top_k)
        return scores, ids

    @property
    def count(self):
        if self.index is None:
            return 0
        return self.index.ntotal


vector_store = FaissVectorStore()
