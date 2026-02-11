# AI Rental Intelligence Platform

An end-to-end Rental Intelligence Platform built on the **Indian Rental Housing Price Dataset** (Mumbai, Pune, Nagpur, Bangalore, New Delhi).

It includes:
- **Rent prediction** (LightGBM regression)
- **Pricing intelligence** (under/fair/over classification vs predicted rent)
- **Market insights** (precomputed city/locality summaries)
- **RAG-style Q&A** over insights (retrieval + optional OpenAI generation)
- **API Gateway** (Node.js) + **ML Service** (FastAPI)

## Repo layout

- `cities_magicbricks_rental_prices.csv` - raw dataset (input)
- `data/` - generated artifacts (processed data, trained model, insights, index)
- `services/ml_service` - Python ML + RAG FastAPI service
- `services/api_gateway` - Node.js API gateway that proxies to the ML service
- `apps/web` - Next.js UI (React + CSS)

## Quickstart (local)

### 1) Prepare & train (Python)

```powershell
cd services\ml_service
python -m venv .venv
.\.venv\Scripts\activate
pip install -U pip
pip install -e ".[dev]"

# Optional: configure paths / OpenAI
copy .env.example .env

# Prepare clean dataset
python -m rental_intel.data.prepare --input ..\..\cities_magicbricks_rental_prices.csv --out ..\..\data\processed\rent_clean.parquet

# Train model + write artifacts
python -m rental_intel.model.train --data ..\..\data\processed\rent_clean.parquet --artifacts ..\..\data\artifacts

# Build insights docs + retrieval index
python -m rental_intel.insights.build --data ..\..\data\processed\rent_clean.parquet --out ..\..\data\insights\documents.jsonl
python -m rental_intel.rag.build_index --docs ..\..\data\insights\documents.jsonl --out ..\..\data\index

# Run ML service
uvicorn rental_intel.api.main:app --reload --port 8000
```

### Optional shortcuts (PowerShell)

```powershell
.\scripts\build_artifacts.ps1
.\scripts\serve_ml.ps1
# in another terminal:
.\scripts\serve_gateway.ps1
# and (optional) UI:
.\scripts\serve_web.ps1
```

### 2) Run API Gateway (Node.js)

```powershell
cd services\api_gateway
copy .env.example .env
npm install
npm run dev
```

### 3) Try it

```powershell
# Predict (via gateway)
curl -X POST http://localhost:3000/predict `
  -H "Content-Type: application/json" `
  -d '{\"city\":\"Mumbai\",\"locality\":\"Powai\",\"area\":650,\"beds\":2,\"bathrooms\":2,\"balconies\":1,\"furnishing\":\"Semi-Furnished\",\"house_type\":\"2 BHK Flat\",\"area_rate\":90}'

# Pricing status (compare actual rent vs predicted)
curl -X POST http://localhost:3000/pricing-status `
  -H "Content-Type: application/json" `
  -d '{\"city\":\"Mumbai\",\"locality\":\"Powai\",\"area\":650,\"beds\":2,\"bathrooms\":2,\"balconies\":1,\"furnishing\":\"Semi-Furnished\",\"house_type\":\"2 BHK Flat\",\"area_rate\":90,\"actual_rent\":55000}'

# Market Q&A (retrieval + optional OpenAI generation)
curl -X POST http://localhost:3000/chat `
  -H "Content-Type: application/json" `
  -d '{\"query\":\"Is INR 50k fair for a 2BHK in Mumbai?\"}'
```

### 4) Run the UI (Next.js)

```powershell
cd apps\web
copy .env.example .env
npm install
npm run dev
```

UI: `http://localhost:3100`

## Docker (optional)

1) Generate artifacts first (prepare/train/insights/index), then:

```powershell
copy .env.example .env
docker compose up --build
```

Gateway: `http://localhost:3000`  
ML service: `http://localhost:8000/docs`

## Environment variables

Gateway (`services/api_gateway/.env`):
- `PORT` (default `3000`)
- `PY_SERVICE_URL` (default `http://localhost:8000`)

ML service:
- `MODEL_DIR` (default `data/artifacts`)
- `INDEX_DIR` (default `data/index`)
- `DOCS_PATH` (default `data/insights/documents.jsonl`)
- `OPENAI_API_KEY` (optional; enables generated answers)
- `OPENAI_MODEL` (default `gpt-4o-mini`)
