from __future__ import annotations
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import traceback

from app.models import RecipeRequest
from app.retrieval import retrieve_candidates, build_context
from app.llm import generate_recipes

load_dotenv()

app = FastAPI(title="QuickWasteLess API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root() -> dict:
    return {"status": "running"}

@app.post("/generate-recipe")
def create_recipe_suggestions(req: RecipeRequest) -> dict:
    try:
        print("Incoming request:", req.model_dump())

        candidates = retrieve_candidates(req.ingredients, k=5)
        print("Retrieved candidates:", [r["name"] for r in candidates])

        context = build_context(candidates)
        print("Built context length:", len(context))

        recipes = generate_recipes(req.ingredients, req.preferences, context)
        print("Generated recipes count:", len(recipes))

        return {
            "recipes": recipes,
            "retrieved_candidates": [r["name"] for r in candidates],
        }
    except Exception as exc:
        print("ERROR in /generate-recipe:")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(exc)) from exc