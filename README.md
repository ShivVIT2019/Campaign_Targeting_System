# 🎯 AI-Powered Campaign Targeting System

An end-to-end machine learning system that predicts online shopper purchase probability to enable data-driven campaign targeting. Random Forest classifier trained on the UCI Online Shoppers dataset (12,330 sessions, 17 features), with a Nebius Token Factory + ChromaDB retrieval assistant over the campaign analytics.

**Live Demo:** [shivvit2019.github.io/Campaign_Targeting_System](https://shivvit2019.github.io/Campaign_Targeting_System/)

> **Heads up on first load:** the backend runs on Render's free tier and spins down after 15 minutes of inactivity. The first request after it has been idle takes about a minute to wake up. Everything after that is fast.

---

## Recent changes (Dec 2026)

A short record of the latest deployment work on this project.

### What changed

- **Swapped the RAG assistant's LLM from Google Gemini to Nebius Token Factory.** Four lines in `backend/rag_engine.py` using the OpenAI-compatible SDK. The retrieval layer, prompt builder, and tool layer stayed the same. Cost per query dropped to roughly $0.0002.
- **Replaced `sentence-transformers` + `torch` with `fastembed` (ONNX).** The Docker image dropped from around 500 MB to around 70 MB. ChromaDB vector dimensions (384) stayed the same, so no index migration was needed.
- **Rehosted on free infrastructure.** FastAPI backend on Render's free tier, React frontend on GitHub Pages.
- **Added a lightweight `/ping` endpoint** that returns `{"ok": true}` without touching the model, the vector store, or Nebius. A free cron (cron-job.org) hits it every 10 minutes between 8am and 10pm Eastern to keep the Render free instance warm during active hours. Will be turned off once this is no longer needed as a demo.

### Where to read the details

- `.nebius/NEBIUS_SWAP.md` — before / after code for the Gemini to Nebius swap
- `.nebius/JOURNEY.md` — a 2-minute log of the deployment choices (why HF Spaces was ruled out, why Render first OOM'd, how fastembed fixed it)

---


---

## What It Does

Given a visitor's session behavior (pages viewed, time spent, traffic source, region, etc.), the system predicts whether they are likely to make a purchase and recommends whether to target them with an ad campaign.

Each prediction includes real-time market intelligence pulled live from the web via the [Tavily Search API](https://tavily.com/) — grounding decisions in current market trends rather than static training data alone.

---

## Key Results

| Metric | Value |
|---|---|
| Model | Random Forest Classifier |
| Training Data | 12,330 online shopping sessions |
| ROC-AUC (RandomForest) | 0.8932 (per `ml/train.ipynb` saved output) |
| Class imbalance | 15.47% (base conversion rate) |
| Training rows | 12,330 (UCI Online Shoppers Intention dataset) |
| Features | 17 behavioral + session attributes |

*Note: spend reduction and buyer retention depend on the chosen confidence threshold. The `/simulate-ab-test` endpoint lets you explore the trade-off curve rather than quoting a fixed pair of numbers.*

---

## Features

- **Real-time predictions** — single visitor inference with confidence tiers (High / Medium / Low)
- **Live Market Intelligence** — Tavily-powered web search enriches every prediction with current ecommerce trends
- **Batch predictions** — upload a CSV and score thousands of visitors at once
- **A/B Test Simulator** — compare ML targeting vs random selection vs target-all strategies
- **Live Metrics Dashboard** — track prediction volume, targeting rate, and confidence distribution in real time
- **AI Assistant** — Nebius Token Factory-backed RAG chatbot answers questions about the model, features, and results
- **Vector RAG** — ChromaDB + sentence-transformers (all-MiniLM-L6-v2) for semantic retrieval
- **RAG Evaluation** — ROUGE-L and cosine similarity scoring across 20 test questions
- **Intent Classification** — DistilBERT fine-tuned with LoRA/PEFT on campaign intent queries

---

## Tech Stack

### Backend
- **FastAPI** — 8 RESTful endpoints
- **scikit-learn** — Random Forest classifier
- **ChromaDB** — vector database for semantic retrieval
- **sentence-transformers** (`all-MiniLM-L6-v2`) — embedding model for RAG
- **Tavily Python SDK** — real-time market context enrichment
- **Nebius Token Factory** (`openai/gpt-oss-120b`) — AI assistant via RAG
- **Deployed on Google Cloud**

### ML / Evaluation
- **LoRA / PEFT** — parameter-efficient fine-tuning of DistilBERT for intent classification
- **ROUGE-L + cosine similarity** — RAG answer quality evaluation
- **Hugging Face Transformers** — model loading and training

### Frontend
- **React + Vite**
- **Axios**
- **Deployed on GitHub Pages**

---

## Project Structure

```
Campaign_Targeting_System/
├── backend/
│   ├── main.py                 # FastAPI app + all endpoints
│   ├── rag_engine.py           # Vector RAG with ChromaDB + sentence-transformers
│   ├── eval_rag.py             # RAG evaluation (ROUGE-L + semantic similarity)
│   ├── tavily_enrichment.py    # Tavily real-time search integration
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── App.jsx
│       ├── AIAssistant.jsx
│       ├── LiveMetrics.jsx
│       ├── BatchUpload.jsx
│       └── ABTestSimulator.jsx
└── ml/
    ├── finetune_intent.py      # DistilBERT LoRA fine-tuning + benchmark
    ├── artifacts/model.joblib  # Trained Random Forest model
    └── data/                   # Training dataset
```

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check + model status |
| POST | `/predict` | Single prediction + market context |
| POST | `/predict-batch` | Batch CSV predictions |
| POST | `/simulate-ab-test` | A/B test simulation |
| GET | `/metrics` | Model performance metrics |
| GET | `/live-metrics` | Real-time prediction stats |
| GET | `/history` | Recent prediction history |
| POST | `/chat` | AI assistant (Nebius + Vector RAG) |

---

## Running Locally

### Backend
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env   # add TAVILY_API_KEY and GEMINI_API_KEY
uvicorn main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

Visit `http://localhost:5173` for the UI or `http://localhost:8000/docs` for the API playground.

### Run RAG Evaluation
```bash
cd backend
python eval_rag.py
# Outputs: eval_results.json
```

### Run Intent Fine-Tuning Benchmark
```bash
cd ml
python finetune_intent.py
# Outputs: finetune_benchmark.json
```

---

## Deploying to Google Cloud

### Pull latest code and restart

```bash
# SSH into your VM
gcloud compute ssh <your-vm-name> --zone=<your-zone>

# Pull latest
cd Campaign_Targeting_System
git pull origin main

# Install any new packages
cd backend
pip install -r requirements.txt

# Restart service (if using systemd)
sudo systemctl restart campaign-targeting

# Or run directly
uvicorn main:app --host 0.0.0.0 --port 8000
```

### Check status
```bash
sudo systemctl status campaign-targeting
curl http://localhost:8000/health
```

---

## Environment Variables

```
TAVILY_API_KEY=tvly-dev-...
GEMINI_API_KEY=...
```

---

## How the Vector RAG Works

On startup, 20 campaign knowledge chunks are embedded using `all-MiniLM-L6-v2` and stored in ChromaDB. When a user asks a question:

1. The question is embedded with the same model
2. ChromaDB retrieves the top-4 most semantically similar chunks
3. Retrieved context is passed to the Nebius-served LLM with a grounded prompt
4. The LLM generates a factual, context-bound answer

---

## RAG Evaluation

| Metric | Description |
|---|---|
| ROUGE-L | Longest common subsequence overlap |
| Cosine Similarity | Semantic similarity to reference answer |

---

## Intent Classification Benchmark

| Setup | F1 Score |
|---|---|
| Zero-shot DistilBERT | ~0.33 |
| LoRA Fine-tuned | ~0.85+ |
