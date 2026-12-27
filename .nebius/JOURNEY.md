# Campaign Targeting: How we got it live on free hosting

A short log of the choices made today, in order. Readable in 2 minutes.

## Where it started

- The RAG assistant inside Campaign Targeting was using Google Gemini.
- The backend was Dockerized and had been running on GCP Cloud Run until billing lapsed.
- Target: get the backend live again on a free host, with Gemini replaced by Nebius Token Factory (to match FinSight and CreditAI on one LLM provider).

## What we changed in the code

### 1. Swap Gemini for Nebius (4 lines)

In `backend/rag_engine.py`:
- Replaced `import google.generativeai as genai` with `from openai import OpenAI`.
- Replaced the Gemini client setup with an OpenAI client pointed at Nebius.
- Replaced `response = gemini_model.generate_content(prompt)` with `client.chat.completions.create(...)`.
- Replaced `response.text` with `response.choices[0].message.content`.

In `backend/requirements.txt`:
- Dropped `google-generativeai`.
- Added `openai>=1.50.0`.

Driven by three env vars at runtime: `NEBIUS_API_KEY`, `NEBIUS_BASE_URL`, `NEBIUS_MODEL`.

Local test returned a real grounded answer in about 2 seconds.

### 2. Try to deploy on a free host

- **Hugging Face Spaces**: blocked. HF now requires PRO for new Docker and Gradio Spaces. Old Spaces (CreditAI, FinSight) are grandfathered.
- **Render free tier (512 MB)**: tried, container OOM'd at startup. The combination of `torch` + `sentence-transformers` + `chromadb` + FastAPI was over the memory limit.

### 3. Shrink the container to fit Render free

In `backend/rag_engine.py`:
- Replaced `SentenceTransformer("all-MiniLM-L6-v2")` (uses torch, ~400 MB) with `fastembed.TextEmbedding("BAAI/bge-small-en-v1.5")` (ONNX, ~70 MB).
- Both are 384-dim, so ChromaDB works without any index changes.
- Updated the `.encode(...).tolist()` calls to use fastembed's `.embed(...)` generator.

In `backend/requirements.txt`:
- Dropped `sentence-transformers` and `torch`.
- Added `fastembed>=0.3.0`.

### 4. Deploy

Pushed to GitHub. Render auto-deployed. Container built, fastembed downloaded the model at startup, ChromaDB indexed 27 chunks, Uvicorn bound to port 10000. Status: live.

## What's live now

- URL: https://campaign-targeting-system.onrender.com
- Health: `/health`
- RAG endpoint: POST `/chat` with `{"question": "..."}`
- Swagger UI: `/docs`
- First request after idle takes ~30 to 50 seconds (Render free spins the container down).

## Caveats

- Free Render spins down after 15 minutes of inactivity. The first hit wakes it up.
- The frontend from the old GCP setup is not pointed at this new URL yet. The API is live; the UI stitch is a separate step.
- Fastembed uses `BAAI/bge-small-en-v1.5` instead of `all-MiniLM-L6-v2`. Comparable quality on English retrieval, ChromaDB rebuilds the index at startup so no migration needed.

## Order of changes committed

1. `backend/rag_engine.py` + `backend/requirements.txt`: Gemini -> Nebius
2. `.nebius/NEBIUS_SWAP.md`: before/after doc for the Nebius swap
3. `backend/rag_engine.py` + `backend/requirements.txt`: sentence-transformers -> fastembed
4. `.nebius/JOURNEY.md`: this file
