from __future__ import annotations

import os
from dataclasses import dataclass
from typing import List, Dict, Tuple

import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

from .config import CONFIG
from .data_ingest import IngestedChunk


@dataclass
class StoredChunk:
    text: str
    metadata: Dict[str, str]


class EmbeddingStore:
    def __init__(self, persist_dir: str | None = None):
        self.persist_dir = persist_dir or CONFIG.persist_dir
        os.makedirs(self.persist_dir, exist_ok=True)
        self.index_path = os.path.join(self.persist_dir, "faiss.index")
        self.meta_path = os.path.join(self.persist_dir, "metadata.npy")
        self.text_path = os.path.join(self.persist_dir, "texts.npy")
        self.model = SentenceTransformer(CONFIG.embedding_model_name)
        self.index: faiss.IndexFlatIP | None = None
        self.texts: List[str] = []
        self.metas: List[Dict[str, str]] = []
        self._load_if_exists()

    def _load_if_exists(self):
        if os.path.exists(self.index_path) and os.path.exists(self.text_path) and os.path.exists(self.meta_path):
            self.texts = list(np.load(self.text_path, allow_pickle=True))
            self.metas = list(np.load(self.meta_path, allow_pickle=True))
            dim = self.model.get_sentence_embedding_dimension()
            self.index = faiss.read_index(self.index_path)
            # Ensure it's inner product; normalize embeddings expected
        else:
            dim = self.model.get_sentence_embedding_dimension()
            self.index = faiss.IndexFlatIP(dim)

    def _normalize(self, vecs: np.ndarray) -> np.ndarray:
        norms = np.linalg.norm(vecs, axis=1, keepdims=True) + 1e-12
        return vecs / norms

    def add_chunks(self, chunks: List[IngestedChunk]):
        if not chunks:
            return
        texts = [c.text for c in chunks]
        metas = [c.metadata for c in chunks]
        embeddings = self.model.encode(texts, show_progress_bar=True, convert_to_numpy=True)
        embeddings = self._normalize(embeddings.astype(np.float32))
        assert self.index is not None
        self.index.add(embeddings)
        self.texts.extend(texts)
        self.metas.extend(metas)
        self._persist()

    def _persist(self):
        assert self.index is not None
        faiss.write_index(self.index, self.index_path)
        np.save(self.text_path, np.array(self.texts, dtype=object))
        np.save(self.meta_path, np.array(self.metas, dtype=object))

    def search(self, query: str, top_k: int | None = None) -> List[Tuple[str, Dict[str, str], float]]:
        top_k = top_k or CONFIG.top_k
        q = self.model.encode([query], convert_to_numpy=True)
        q = self._normalize(q.astype(np.float32))
        assert self.index is not None
        scores, idxs = self.index.search(q, top_k)
        results: List[Tuple[str, Dict[str, str], float]] = []
        for i, score in zip(idxs[0], scores[0]):
            if i < 0 or i >= len(self.texts):
                continue
            results.append((self.texts[i], self.metas[i], float(score)))
        return results
