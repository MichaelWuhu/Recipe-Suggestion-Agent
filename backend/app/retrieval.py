from __future__ import annotations
from collections import defaultdict
from typing import List, Dict, Any
import httpx

BASE_URL = "https://www.themealdb.com/api/json/v1/1"
TIMEOUT = 15.0


def _filter_by_ingredient(ingredient: str) -> List[Dict[str, Any]]:
    resp = httpx.get(
        f"{BASE_URL}/filter.php",
        params={"i": ingredient},
        timeout=TIMEOUT,
    )
    resp.raise_for_status()
    data = resp.json()
    return data.get("meals") or []


def _lookup_meal(meal_id: str) -> Dict[str, Any] | None:
    resp = httpx.get(
        f"{BASE_URL}/lookup.php",
        params={"i": meal_id},
        timeout=TIMEOUT,
    )
    resp.raise_for_status()
    data = resp.json()
    meals = data.get("meals") or []
    return meals[0] if meals else None


def _extract_ingredients(meal: Dict[str, Any]) -> List[str]:
    ingredients: List[str] = []
    for i in range(1, 21):
        ingredient = meal.get(f"strIngredient{i}")
        if ingredient and ingredient.strip():
            ingredients.append(ingredient.strip())
    return ingredients


def _normalize_meal(meal: Dict[str, Any], match_score: int) -> Dict[str, Any]:
    ingredients = _extract_ingredients(meal)
    instructions = (meal.get("strInstructions") or "").strip()
    instructions_summary = " ".join(instructions.split())[:350]

    return {
        "id": meal.get("idMeal"),
        "name": meal.get("strMeal", "Unknown Meal"),
        "ingredients": ingredients,
        "time_minutes": 30,  # fallback placeholder since TheMealDB does not provide cook time
        "category": meal.get("strCategory") or "",
        "area": meal.get("strArea") or "",
        "tags": [t.strip() for t in (meal.get("strTags") or "").split(",") if t.strip()],
        "instructions_summary": instructions_summary,
        "notes": f"Category: {meal.get('strCategory') or 'Unknown'}, Area: {meal.get('strArea') or 'Unknown'}",
        "match_score": match_score,
    }


def retrieve_candidates(user_ingredients: List[str], k: int = 5) -> List[Dict[str, Any]]:
    cleaned = [x.strip().lower() for x in user_ingredients if x.strip()]
    if not cleaned:
        return []

    score_map: Dict[str, int] = defaultdict(int)
    meal_name_map: Dict[str, str] = {}

    for ingredient in cleaned:
        meals = _filter_by_ingredient(ingredient)
        for meal in meals:
            meal_id = meal["idMeal"]
            score_map[meal_id] += 1
            meal_name_map[meal_id] = meal.get("strMeal", "")

    ranked_ids = sorted(
        score_map.keys(),
        key=lambda meal_id: (-score_map[meal_id], meal_name_map[meal_id])
    )[:k]

    results: List[Dict[str, Any]] = []
    for meal_id in ranked_ids:
        meal = _lookup_meal(meal_id)
        if meal:
            results.append(_normalize_meal(meal, score_map[meal_id]))

    return results


def build_context(candidates: List[Dict[str, Any]]) -> str:
    if not candidates:
        return "No retrieved recipe context found."

    chunks = []
    for idx, recipe in enumerate(candidates, start=1):
        chunks.append(
            f"Recipe {idx}: {recipe['name']}\n"
            f"Category: {recipe.get('category', '')}\n"
            f"Cuisine/Area: {recipe.get('area', '')}\n"
            f"Match Score: {recipe.get('match_score', 0)}\n"
            f"Ingredients: {', '.join(recipe.get('ingredients', []))}\n"
            f"Instructions Summary: {recipe.get('instructions_summary', '')}"
        )
    return "\n\n".join(chunks)