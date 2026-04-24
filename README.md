# Recipe-Suggestion-Agent

## What is included
- FastAPI backend
- Simple retrieval layer (lightweight RAG)
- Prompt file you can iterate on
- Sample recipe dataset
- Frontend wired to the backend

## Project structure
- `frontend/` static HTML UI
- `backend/` API + retrieval + OpenAI call
- `data/recipes.json` recipe knowledge base
- `docs/system_prompt.txt` agent instructions

## How the RAG works
This is a lightweight RAG pipeline:
1. User sends 3-5 ingredients.
2. Backend scores recipes in `data/recipes.json` by ingredient overlap.
3. Top candidates are converted into retrieved context.
4. That context is inserted into the LLM prompt.
5. The model returns 3 recipe suggestions in JSON.

This is enough to explain RAG in your report without overengineering.

## Backend setup
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

## Frontend setup
Open `frontend/index.html` directly in your browser.

## Test request
```bash
curl -X POST http://localhost:8000/generate-recipe \
  -H "Content-Type: application/json" \
  -d '{"ingredients": ["egg", "rice", "tomato"], "preferences": "high protein"}'
```

## Next upgrades if you have time
- add English/Japanese toggle
- add cuisine and diet filters
- replace simple overlap ranking with embeddings later
- show full step-by-step recipe instructions in UI
