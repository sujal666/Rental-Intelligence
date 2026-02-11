from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class InsightStore:
    docs: list[dict]

    @classmethod
    def load(cls, docs_path: str | Path) -> "InsightStore":
        path = Path(docs_path)
        docs: list[dict] = []
        with path.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                docs.append(json.loads(line))
        return cls(docs=docs)

    def overview(self) -> dict | None:
        for d in self.docs:
            if d.get("type") == "overview":
                return d
        return None

    def city_docs(self) -> list[dict]:
        return [d for d in self.docs if d.get("type") == "city"]

    def locality_docs(self, *, city: str) -> list[dict]:
        city_norm = (city or "").strip().lower()
        return [
            d
            for d in self.docs
            if d.get("type") == "locality" and str(d.get("city", "")).strip().lower() == city_norm
        ]

    def get_city_doc(self, city: str) -> dict | None:
        city_norm = (city or "").strip().lower()
        for d in self.docs:
            if d.get("type") == "city" and str(d.get("city", "")).strip().lower() == city_norm:
                return d
        return None

