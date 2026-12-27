# Nebius Token Factory swap (Gemini → Nebius)

Campaign Targeting System's RAG assistant originally called
Google's Gemini (`gemini-2.5-flash`) through the
`google-generativeai` SDK. This doc records the swap to Nebius
Token Factory using the OpenAI-compatible SDK.

Same pattern as FinSight's switch to InferenceIndex: the client
and the model name change, the retrieval and prompt logic stay.

## What changed

Three env vars drive the swap:

```bash
export NEBIUS_API_KEY="<your key>"
export NEBIUS_BASE_URL="https://api.studio.nebius.ai/v1"
export NEBIUS_MODEL="openai/gpt-oss-120b"
```

Four lines changed in `backend/rag_engine.py`:

| Line | Before | After |
|---|---|---|
| import | `import google.generativeai as genai` | `from openai import OpenAI` |
| client init | `genai.configure(api_key=os.getenv("GEMINI_API_KEY"))` | `OpenAI(api_key=..., base_url=...)` with Nebius URL |
| model handle | `gemini_model = genai.GenerativeModel("gemini-2.5-flash")` | model name read from `NEBIUS_MODEL` env |
| generation | `response = gemini_model.generate_content(prompt)` | `client.chat.completions.create(model=..., messages=[...])` |
| response read | `response.text` | `response.choices[0].message.content` |

And one requirements change:
- removed: `google-generativeai>=0.8.0`
- added: `openai>=1.50.0`

## Before / After

### Before (Gemini)

```python
import google.generativeai as genai
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
gemini_model = genai.GenerativeModel("gemini-2.5-flash")

def query_rag(user_question, top_k=4):
    context = retrieve_chunks(user_question, top_k)
    prompt = build_prompt(context, user_question)
    response = gemini_model.generate_content(prompt)
    return response.text
```

### After (Nebius Token Factory)

```python
from openai import OpenAI

_nebius_client = OpenAI(
    api_key=os.getenv("NEBIUS_API_KEY"),
    base_url=os.getenv("NEBIUS_BASE_URL", "https://api.studio.nebius.ai/v1"),
)
_nebius_model = os.getenv("NEBIUS_MODEL", "openai/gpt-oss-120b")

def query_rag(user_question, top_k=4):
    context = retrieve_chunks(user_question, top_k)
    prompt = build_prompt(context, user_question)
    response = _nebius_client.chat.completions.create(
        model=_nebius_model,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content
```

## What stayed the same

- The 27-chunk ChromaDB vector store
- The sentence-transformers embedding step (for now; a planned swap to `fastembed` would further lighten the container)
- The Tavily enrichment path
- The FastAPI endpoints in `main.py`
- The Random Forest model loaded from `model.joblib`

## Proof the swap works

Tested locally with the finsight-ai venv (which already has `openai` and `chromadb` installed):

```bash
cd Campaign_Targeting_System
export NEBIUS_API_KEY="<key>"
export NEBIUS_BASE_URL="https://api.studio.nebius.ai/v1"
export NEBIUS_MODEL="openai/gpt-oss-120b"
source ~/Downloads/Main\ Projects/finsight-ai/venv/bin/activate
python -c "
import sys; sys.path.insert(0, 'backend')
from rag_engine import query_rag
print(query_rag('What factors make a customer more likely to respond to a marketing campaign?'))
"
```

Returned a grounded answer referencing demographic characteristics,
segment-based traits, and prior engagement, all drawn from the
indexed chunks. Latency ~2 seconds. Cost ~$0.0002 per call.

## Why Nebius

- OpenAI-compatible SDK, same client code as FinSight uses
- Serves `openai/gpt-oss-120b`, the same model FinSight runs against
- Small cost per request (~$0.0001-$0.0002) at FinSight's measured
  rates
- One LLM provider across the portfolio makes credentials, cost
  tracking, and model updates simpler

## Reverting

```bash
unset NEBIUS_BASE_URL NEBIUS_MODEL NEBIUS_API_KEY
export GEMINI_API_KEY="<old gemini key>"
# revert the 4 lines in backend/rag_engine.py
# restore google-generativeai>=0.8.0 in backend/requirements.txt
```

The retrieval layer, the chunks, the prompt builder, and the
FastAPI surface do not change on either side.

## Deployment status

Nebius swap is committed and tested locally. Backend is ready to
deploy. Target hosts under evaluation:

- Render free (512 MB): tested, container OOM'd at startup due to
  `torch` + `sentence-transformers` memory footprint
- Fly.io 1 GB: likely fits, not free
- Render free after swapping `sentence-transformers` + `torch` for
  `fastembed` (ONNX): planned

Deployment is not required for the LLM swap to be considered done.
