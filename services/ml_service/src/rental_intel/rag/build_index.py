from __future__ import annotations

import argparse
import json
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize


def _read_jsonl(path: Path) -> list[dict]:
    docs: list[dict] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            docs.append(json.loads(line))
    return docs


def _parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Build a TF-IDF retrieval index for insight documents.")
    p.add_argument("--docs", required=True, help="Path to documents.jsonl (from insights step).")
    p.add_argument("--out", required=True, help="Output directory for index artifacts.")
    return p.parse_args()


def main() -> None:
    args = _parse_args()
    docs_path = Path(args.docs)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    docs = _read_jsonl(docs_path)
    texts = [d["text"] for d in docs]

    vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=2, stop_words="english")
    matrix = vectorizer.fit_transform(texts)
    matrix = normalize(matrix, norm="l2", copy=False)

    joblib.dump(
        {"vectorizer": vectorizer, "matrix": matrix, "docs": docs},
        out_dir / "index.joblib",
    )
    print(f"Wrote: {out_dir / 'index.joblib'} ({len(docs)} docs)")


if __name__ == "__main__":
    main()

