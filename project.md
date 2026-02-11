# 🏠 AI Rental Intelligence Platform

## 📌 Project Overview

This project builds an **AI-powered Rental Intelligence Platform** using the Kaggle *Indian Rental Housing Price Dataset* (Bengaluru, Mumbai, Nagpur, New Delhi, Pune).

The system will:

* Predict fair rental price
* Detect overpriced / underpriced listings
* Provide explainable insights
* Offer natural-language rental market intelligence using RAG

The final product combines:

* Machine Learning (Regression)
* Pricing Intelligence
* Explainable AI (RAG)
* Backend API (Node.js)

---

# 🗂 Dataset Information

### Features

* `house_type`
* `locality`
* `city`
* `area` (sq ft)
* `beds`
* `bathrooms`
* `balconies`
* `furnishing`
* `area_rate` (₹/sqft)
* `rent` (Target)

# 🧠 Overall System Architecture

Frontend (optional)
↓
Node.js API (Gateway Layer)
↓
Python ML Service (Prediction Engine)
↓
Pricing Intelligence Module
↓
RAG Explanation Engine

---

# 🟢 PHASE 0 — Data Cleaning & Preparation

## Objective

Prepare reliable training-ready dataset.

## Tasks

* Remove duplicates
* Validate area vs rent relationship
* Remove impossible outliers
* Create:

  * rent_per_sqft = rent / area
  * log_rent = log1p(rent)
* Convert categoricals to category dtype

## Deliverable

Clean parquet file ready for ML training.

---

# 🟢 PHASE 1 — Rent Prediction ML Model

## Objective

Train regression model to predict fair rent.

## Model

Primary: LightGBM Regressor

## Feature Engineering

* city (categorical)
* locality (target encoded with smoothing)
* furnishing
* house_type
* area
* beds
* bathrooms
* balconies
* area_rate

## Target

log_rent

## Evaluation Metrics

* RMSE
* SMAPE
* Log-MAPE

## Output

* Predicted Rent
* Confidence Range
* Feature Importance Chart

## Artifacts

* rent_model_lgbm.pkl
* locality_encoding.pkl

---

# 🟡 PHASE 2 — Pricing Intelligence Engine

## Objective

Convert model error into pricing signal.

## Logic

residual = actual_rent - predicted_rent
percent_diff = residual / predicted_rent

Classification:

* Underpriced → < -15%
* Fair → ±15%
* Overpriced → > +15%

## Output Example

{
"predicted_rent": 35000,
"actual_rent": 42000,
"status": "Overpriced",
"deviation": "+20%"
}

## Deliverable

Pricing classification system for listings.

---

# 🟣 PHASE 3 — Market Insight Layer

## Objective

Generate structured city & locality insights.

## Precompute

* Average rent per city
* Average rent per locality
* Furnishing premium
* Bed-based rent distribution

## Store

Save structured text summaries as documents.

Example Insight Document:

"""
Mumbai – 2BHK Rental Analysis:
Average Rent: ₹48,000
Furnished Premium: +12%
High Demand in Central Suburbs
"""

---

# 🔴 PHASE 4 — RAG (Explainable Intelligence)

## Objective

Enable natural language rental queries.

## Vector DB

* ChromaDB or FAISS

## Retrieval Pipeline

1. User query
2. Retrieve relevant city/locality insights
3. LLM generates explanation grounded in retrieved data

## Example Queries

* Is ₹50k fair for 2BHK in Mumbai?
* Which city offers best value for money?
* Does furnishing significantly increase rent?

## Deliverable

Explainable AI chat system powered by rental data.

---

# 🟤 PHASE 5 — Backend API (Node.js)

## Endpoints

POST /predict
POST /pricing-status
POST /chat
GET  /city-insights

## Responsibilities

* Load ML model
* Serve predictions
* Connect to RAG service
* Handle user queries

---

# 🟠 PHASE 6 — Optimization & Productionization (Optional)

* Caching predictions
* Batch scoring listings
* Docker containerization
* API rate limiting
* Monitoring

---

# 🛠 Tech Stack

ML: Python, LightGBM, Pandas, Scikit-learn
RAG: LangChain, FAISS/ChromaDB, OpenAI/LLM
Backend: Node.js, Express
Storage: Parquet, PostgreSQL (optional)
Deployment: Docker

---

# 🎯 Final Outcome

By completing all phases, the project becomes:

An AI-driven Rental Valuation & Market Intelligence Platform combining ML prediction, pricing detection, and explainable insights.

This demonstrates:

* Feature Engineering Expertise
* Regression Modeling
* Explainable AI
* Vector Databases
* Backend Engineering
* Production Mindset

---

# 🚀 Suggested Execution Order

Phase 0 → Phase 1 → Phase 2 → Phase 3 → Phase 4 → Phase 5

Each phase is independently demo-able and can be shown in interviews.

---

# 📌 Interview Summary Line

"Built an end-to-end AI Rental Intelligence Platform using LightGBM and RAG to predict, evaluate, and explain rental pricing across major Indian cities."

---

End of Document.
