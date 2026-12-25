from typing import List

from pydantic import BaseModel


class InventoryInput(BaseModel):
    items: List[str]


class InventoryResponse(BaseModel):
    usable_items: List[str]
    message: str


class DietInput(BaseModel):
    items: List[str]
    diet: str


class DietResponse(BaseModel):
    compatible_items: List[str]
    suggested_recipe_ideas: List[str]


class AskResponse(BaseModel):
    usable_items: List[str]
    diet_filtered: List[str]
    suggestions: List[str]


class RecipeStep(BaseModel):
    step_number: int
    instruction: str


class RecipeResponse(BaseModel):
    title: str
    ingredients: List[str]
    steps: List[RecipeStep]


class RecommendResponse(BaseModel):
    recipes: List[RecipeResponse]
