from pydantic import BaseModel, Field
from typing import List

class RecipeRequest(BaseModel):
    ingredients: List[str] = Field(min_length=3, max_length=5)
    preferences: str = ""

class RecipeResult(BaseModel):
    recipe_name: str
    time_minutes: int
    matched_ingredients: List[str]
    staples_used: List[str]
    missing_ingredients: List[str]
    reasoning: str
