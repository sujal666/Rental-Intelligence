from __future__ import annotations

from fastapi import FastAPI, HTTPException, Query

from rental_intel.api.schemas import (
    ChatRequest,
    ChatResponse,
    ChatSource,
    ListingFeatures,
    PredictResponse,
    PricingStatusRequest,
    PricingStatusResponse,
)
from rental_intel.insights.store import InsightStore
from rental_intel.model.predictor import RentPredictor
from rental_intel.rag.chat import answer_query
from rental_intel.rag.retriever import TfidfRetriever
from rental_intel.settings import Settings


def _load_predictor(model_dir: str) -> RentPredictor | None:
    try:
        return RentPredictor(model_dir)
    except Exception:
        return None


def _load_store(docs_path: str) -> InsightStore | None:
    try:
        return InsightStore.load(docs_path)
    except Exception:
        return None


def _load_retriever(index_dir: str) -> TfidfRetriever | None:
    try:
        return TfidfRetriever.load(index_dir)
    except Exception:
        return None


settings = Settings()
app = FastAPI(title="Rental Intelligence ML Service", version="0.1.0")

predictor = _load_predictor(settings.model_dir)
insight_store = _load_store(settings.docs_path)
retriever = _load_retriever(settings.index_dir)

openai_client = None
if settings.openai_api_key:
    try:
        from openai import OpenAI

        openai_client = OpenAI(api_key=settings.openai_api_key)
    except Exception:
        openai_client = None


@app.get("/health")
def health() -> dict:
    return {
        "ok": True,
        "model_loaded": predictor is not None,
        "docs_loaded": insight_store is not None,
        "index_loaded": retriever is not None,
        "model_dir": settings.model_dir,
        "docs_path": settings.docs_path,
        "index_dir": settings.index_dir,
    }


@app.post("/predict", response_model=PredictResponse)
def predict(req: ListingFeatures) -> PredictResponse:
    if predictor is None:
        raise HTTPException(status_code=503, detail="Model not loaded. Train and place artifacts in MODEL_DIR.")

    payload = req.model_dump()
    if predictor.include_area_rate and payload.get("area_rate") is None:
        raise HTTPException(status_code=400, detail="area_rate is required by the current model artifact.")

    pred = predictor.predict(payload)
    return PredictResponse(
        predicted_rent=pred.predicted_rent,
        lower_rent=pred.lower_rent,
        upper_rent=pred.upper_rent,
    )


@app.post("/pricing-status", response_model=PricingStatusResponse)
def pricing_status(req: PricingStatusRequest) -> PricingStatusResponse:
    if predictor is None:
        raise HTTPException(status_code=503, detail="Model not loaded. Train and place artifacts in MODEL_DIR.")

    payload = req.model_dump()
    pred = predictor.predict(payload)
    out = predictor.pricing_status(predicted_rent=pred.predicted_rent, actual_rent=req.actual_rent)
    return PricingStatusResponse(**out)


@app.get("/insights")
def insights(city: str | None = Query(default=None)) -> dict:
    if insight_store is None:
        raise HTTPException(status_code=503, detail="Insights not loaded. Build documents at DOCS_PATH.")

    if not city:
        return {"overview": insight_store.overview(), "cities": insight_store.city_docs()}

    return {
        "city": city,
        "city_doc": insight_store.get_city_doc(city),
        "localities": insight_store.locality_docs(city=city),
    }


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    if insight_store is None or retriever is None:
        raise HTTPException(status_code=503, detail="RAG index not loaded. Build documents + index first.")

    answer, retrieved, llm_used = answer_query(
        query=req.query,
        store=insight_store,
        retriever=retriever,
        openai_client=openai_client,
        openai_model=settings.openai_model,
        top_k=5,
    )

    sources = []
    for r in retrieved:
        doc = r.doc
        sources.append(
            ChatSource(
                id=doc.get("id"),
                type=doc.get("type"),
                city=doc.get("city"),
                locality=doc.get("locality"),
                score=r.score,
                text=str(doc.get("text", "")),
            )
        )

    return ChatResponse(query=req.query, answer=answer, llm_used=llm_used, sources=sources)
