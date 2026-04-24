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

Return exactly 3 recipe objects as a JSON array and follow all system rules.
""".strip()


def generate_recipes(ingredients: list[str], preferences: str, retrieved_context: str) -> list[dict]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set.")

    client = OpenAI(api_key=api_key)
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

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
    payload = json.loads(content)
    recipes = payload.get("recipes")
    if not isinstance(recipes, list):
        raise RuntimeError("Model response did not include a valid recipes list.")
    return recipes
