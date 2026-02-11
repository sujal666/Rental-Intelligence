import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize

from rental_intel.rag.retriever import TfidfRetriever


def test_retriever_search(tmp_path) -> None:
    docs = [
        {"id": "d1", "text": "Mumbai median rent and Powai locality details"},
        {"id": "d2", "text": "Pune market snapshot and furnished premium"},
    ]
    texts = [d["text"] for d in docs]
    v = TfidfVectorizer()
    m = normalize(v.fit_transform(texts), norm="l2", copy=False)

    out_dir = tmp_path / "index"
    out_dir.mkdir()
    joblib.dump({"vectorizer": v, "matrix": m, "docs": docs}, out_dir / "index.joblib")

    r = TfidfRetriever.load(out_dir)
    hits = r.search("Powai Mumbai", top_k=1)
    assert len(hits) == 1
    assert hits[0].doc["id"] == "d1"

