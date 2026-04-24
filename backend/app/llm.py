from __future__ import annotations
import os
import json
from pathlib import Path
from openai import OpenAI

PROMPT_PATH = Path(__file__).resolve().parents[2] / "docs" / "system_prompt.txt"


def load_system_prompt() -> str:
    return PROMPT_PATH.read_text(encoding="utf-8")


def build_user_prompt(ingredients: list[str], preferences: str, retrieved_context: str) -> str:
    prefs = preferences.strip() or "None"
    return f"""
User ingredients: {', '.join(ingredients)}
User preferences: {prefs}

Retrieved recipe context:
{retrieved_context}

Return exactly 3 recipe suggestions.

Return only valid JSON.
The top-level JSON must be:
{{
  "recipes": [ ... ]
}}

Do not include markdown, comments, or any text outside the JSON object.
Follow all system rules exactly.
""".strip()


def validate_recipes(recipes: list[dict]) -> None:
    if not isinstance(recipes, list):
        raise RuntimeError("Invalid response: 'recipes' is not a list.")

    if len(recipes) != 3:
        raise RuntimeError(f"Expected 3 recipes, got {len(recipes)}.")

    required_fields = [
        "recipe_name",
        "time_minutes",
        "matched_ingredients",
        "staples_used",
        "missing_ingredients",
        "reasoning",
    ]

    for i, recipe in enumerate(recipes):
        if not isinstance(recipe, dict):
            raise RuntimeError(f"Recipe {i} is not an object.")

        for field in required_fields:
            if field not in recipe:
                raise RuntimeError(f"Recipe {i} missing field: {field}")

        if not isinstance(recipe["time_minutes"], int):
            raise RuntimeError(f"Recipe {i} time_minutes is not an integer.")

        if recipe["time_minutes"] > 30:
            raise RuntimeError(f"Recipe {i} violates time constraint (> 30 min).")

        if not isinstance(recipe["matched_ingredients"], list):
            raise RuntimeError(f"Recipe {i} matched_ingredients is not a list.")

        if len(recipe["matched_ingredients"]) < 2:
            raise RuntimeError(f"Recipe {i} does not use enough user ingredients.")


def generate_recipes(ingredients: list[str], preferences: str, retrieved_context: str) -> list[dict]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set.")

    client = OpenAI(api_key=api_key)
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    last_error = None

    for attempt in range(2):
        try:
            response = client.chat.completions.create(
                model=model,
                temperature=0.5,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": load_system_prompt()},
                    {"role": "user", "content": build_user_prompt(ingredients, preferences, retrieved_context)},
                ],
            )

            content = response.choices[0].message.content
            print("Raw model output:", content)

            payload = json.loads(content)
            recipes = payload.get("recipes")

            validate_recipes(recipes)

            return recipes

        except Exception as exc:
            print(f"Generation attempt {attempt + 1} failed: {exc}")
            last_error = exc

    raise RuntimeError(f"Failed to generate valid recipes after retry: {last_error}")