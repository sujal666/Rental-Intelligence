from __future__ import annotations

import re
from typing import Any

from rental_intel.insights.store import InsightStore
from rental_intel.rag.retriever import RetrievedDoc, TfidfRetriever


_AMOUNT_RE = re.compile(r"(?:₹|rs\.?|inr)?\s*([0-9]+(?:\.[0-9]+)?)\s*([kKmM]?)")
_BHK_RE = re.compile(r"\b(\d+)\s*(?:bhk|bed)\b", re.IGNORECASE)


def _parse_amount(query: str) -> float | None:
    m = _AMOUNT_RE.search(query)
    if not m:
        return None
    value = float(m.group(1))
    suffix = (m.group(2) or "").lower()
    if suffix == "k":
        value *= 1_000
    elif suffix == "m":
        value *= 1_000_000
    return value


def _parse_beds(query: str) -> int | None:
    m = _BHK_RE.search(query)
    if not m:
        return None
    try:
        return int(m.group(1))
    except Exception:
        return None


def _detect_city(query: str, store: InsightStore) -> str | None:
    q = (query or "").lower()
    for d in store.city_docs():
        city = str(d.get("city", "")).strip()
        if city and city.lower() in q:
            return city
    return None


def build_fallback_answer(*, query: str, store: InsightStore, retrieved: list[RetrievedDoc]) -> str:
    city = _detect_city(query, store)
    beds = _parse_beds(query)
    amount = _parse_amount(query)

    if city:
        city_doc = store.get_city_doc(city)
    else:
        city_doc = None

    if city_doc and isinstance(city_doc.get("stats"), dict):
        stats = city_doc["stats"]
        median_city = float(stats.get("median_rent", 0.0) or 0.0)
        by_beds = stats.get("median_rent_by_beds") or {}

        if beds is not None and str(beds) in by_beds:
            baseline = float(by_beds[str(beds)])
            label = f"median for {beds} BHK in {city}"
        else:
            baseline = median_city
            label = f"median rent in {city}"

        if amount is not None and baseline > 0:
            diff = (amount - baseline) / baseline
            direction = "above" if diff > 0 else "below"
            return (
                f"Based on this dataset, INR {amount:,.0f} is about {abs(diff) * 100:.0f}% {direction} the "
                f"{label} (approx INR {baseline:,.0f}). Actual fairness depends on locality, area, and furnishing."
            )

        if baseline > 0:
            return (
                f"Based on this dataset, the {label} is approx INR {baseline:,.0f}. "
                "Share locality + area + furnishing for a closer estimate."
            )

    if retrieved:
        top = retrieved[0].doc
        title = top.get("text", "").splitlines()[0] if isinstance(top.get("text"), str) else "market insights"
        return f"Here are relevant market insights ({title})."

    return "Ask about a city/locality (and BHK/budget) to get grounded rental market insights."


def answer_query(
    *,
    query: str,
    store: InsightStore,
    retriever: TfidfRetriever,
    openai_client: Any | None = None,
    openai_model: str = "gpt-4o-mini",
    top_k: int = 5,
) -> tuple[str, list[RetrievedDoc], bool]:
    retrieved = retriever.search(query, top_k=top_k)

    if openai_client is not None and retrieved:
        try:
            context_parts: list[str] = []
            for r in retrieved[:4]:
                doc = r.doc
                doc_id = doc.get("id", "unknown")
                text = str(doc.get("text", ""))
                context_parts.append(f"[{doc_id}]\n{text}")
            context = "\n\n".join(context_parts)

            messages = [
                {
                    "role": "system",
                    "content": (
                        "You are a rental market intelligence assistant. "
                        "Answer using ONLY the provided context. "
                        "If the context is insufficient, say what is missing. "
                        "Be concise and include key numbers when available."
                    ),
                },
                {"role": "user", "content": f"Question:\n{query}\n\nContext:\n{context}"},
            ]
            resp = openai_client.chat.completions.create(
                model=openai_model,
                messages=messages,
                temperature=0.2,
            )
            content = (resp.choices[0].message.content or "").strip()
            if content:
                return content, retrieved, True
        except Exception:
            pass

    answer = build_fallback_answer(query=query, store=store, retrieved=retrieved)
    return answer, retrieved, False
