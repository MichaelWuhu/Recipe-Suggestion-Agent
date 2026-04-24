from __future__ import annotations
import json
from pathlib import Path
from typing import List, Dict, Any

DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "recipes.json"
STAPLES = {"salt", "pepper", "oil", "water", "flour", "garlic", "soy sauce"}


def load_recipes() -> List[Dict[str, Any]]:
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def score_recipe(user_ingredients: List[str], recipe: Dict[str, Any]) -> float:
    user = {i.strip().lower() for i in user_ingredients}
    recipe_ingredients = {i.strip().lower() for i in recipe.get("ingredients", [])}
    overlap = len(user & recipe_ingredients)
    missing = len([i for i in recipe_ingredients if i not in user and i not in STAPLES])
    score = overlap * 10 - missing * 1.5
    if recipe.get("time_minutes", 999) <= 30:
        score += 3
    return score


def retrieve_candidates(user_ingredients: List[str], k: int = 5) -> List[Dict[str, Any]]:
    recipes = load_recipes()
    ranked = sorted(recipes, key=lambda r: score_recipe(user_ingredients, r), reverse=True)
    return ranked[:k]


def build_context(candidates: List[Dict[str, Any]]) -> str:
    chunks = []
    for idx, recipe in enumerate(candidates, start=1):
        chunks.append(
            f"Recipe {idx}: {recipe['name']}\n"
            f"Time: {recipe['time_minutes']} minutes\n"
            f"Ingredients: {', '.join(recipe['ingredients'])}\n"
            f"Notes: {recipe.get('notes', '')}"
        )
    return "\n\n".join(chunks)
