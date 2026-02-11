from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import joblib
import numpy as np


@dataclass(frozen=True)
class RetrievedDoc:
    score: float
    doc: dict


class TfidfRetriever:
    def __init__(self, *, vectorizer, matrix, docs: list[dict]) -> None:
        self._vectorizer = vectorizer
        self._matrix = matrix
        self._docs = docs

    @classmethod
    def load(cls, index_dir: str | Path) -> "TfidfRetriever":
        index_path = Path(index_dir) / "index.joblib"
        payload = joblib.load(index_path)
        return cls(vectorizer=payload["vectorizer"], matrix=payload["matrix"], docs=payload["docs"])

    def search(self, query: str, *, top_k: int = 5) -> list[RetrievedDoc]:
        q = (query or "").strip()
        if not q:
            return []

        q_vec = self._vectorizer.transform([q])
        # matrix is l2-normalized; cosine similarity is dot product
        scores = (self._matrix @ q_vec.T).toarray().ravel()
        if scores.size == 0:
            return []

        k = min(int(top_k), scores.size)
        idx = np.argpartition(-scores, kth=k - 1)[:k]
        idx = idx[np.argsort(-scores[idx])]
        return [RetrievedDoc(score=float(scores[i]), doc=self._docs[int(i)]) for i in idx]

