
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class Request(BaseModel):
    ingredients: str
    preferences: str = ""

@app.get("/")
def root():
    return {"status": "running"}

@app.post("/generate-recipe")
def generate_recipe(req: Request):
    return {
        "recipes": [
            {
                "name": "Simple Demo Recipe",
                "ingredients": req.ingredients,
                "steps": "Mix everything and cook.",
                "notes": req.preferences
            }
        ]
    }
