from typing import List

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, ValidationError

from agents.diet_agent import DietAgent
from agents.inventory_agent import InventoryAgent
from agents.manager_agent import ManagerAgent
from agents.planner_agent import PlannerAgent
from logging_config import get_logger
from models import (
    AskResponse,
    DietInput,
    DietResponse,
    InventoryInput,
    InventoryResponse,
    RecipeResponse,
    RecommendResponse,
)
from services.llm_client import LLMError

logger = get_logger("app")

app = FastAPI(title="AI Diet & Meal Planner")

inventory_agent = InventoryAgent()
diet_agent = DietAgent()
manager_agent = ManagerAgent()
planner_agent = PlannerAgent()


class AskInput(BaseModel):
    items: List[str]
    diet: str


class PlanInput(BaseModel):
    base_recipe: str


class RecommendInput(BaseModel):
    items: List[str]
    diet: str
    recipe_count: int = Field(default=5, ge=1, le=5)


@app.exception_handler(LLMError)
async def handle_llm_error(request: Request, error: LLMError) -> JSONResponse:
    """Explain LLM problems to the caller instead of a bare 500 error."""
    logger.error("%s failed: %s", request.url.path, error)
    return JSONResponse(status_code=502, content={"detail": str(error)})


@app.exception_handler(ValidationError)
async def handle_bad_llm_answer(request: Request, error: ValidationError) -> JSONResponse:
    """The LLM's JSON did not have the fields that our response models need."""
    logger.error("%s failed: %s", request.url.path, error)
    return JSONResponse(status_code=502, content={"detail": "The LLM's JSON had missing or wrong fields."})


@app.get("/")
async def health_check() -> dict[str, str]:
    """Report that the server is up and returning JSON."""
    return {"message": "Success!"}


@app.post("/inventory")
def check_inventory(body: InventoryInput) -> InventoryResponse:
    """Return only the usable ingredients from the list."""
    return inventory_agent.run(body.items)


@app.post("/diet")
def check_diet(body: DietInput) -> DietResponse:
    """Return the ingredients that fit the diet, and five recipe ideas."""
    return diet_agent.run(body.items, body.diet)


@app.post("/ask")
def ask(body: AskInput) -> AskResponse:
    """Clean the list, apply the diet and suggest recipes, all in one request."""
    logger.info("Received /ask request: items=%s, diet=%s", body.items, body.diet)
    result = manager_agent.run(body.items, body.diet)
    logger.info("/ask response: suggestions=%s", result.suggestions)
    return result


@app.post("/plan")
def plan(body: PlanInput) -> RecipeResponse:
    """Turn one meal idea into a complete recipe."""
    logger.info("Received /plan request: base_recipe=%s", body.base_recipe)
    result = planner_agent.run(body.base_recipe)
    logger.info("/plan response: title=%s", result.title)
    return result


@app.post("/recommend")
def recommend(body: RecommendInput) -> RecommendResponse:
    """Go from a grocery list and a diet to complete recipes, in one request."""
    logger.info(
        "Received /recommend request: items=%s, diet=%s, recipe_count=%s",
        body.items,
        body.diet,
        body.recipe_count,
    )
    result = manager_agent.recommend(body.items, body.diet, body.recipe_count)
    logger.info("/recommend response: %s recipes returned", len(result.recipes))
    return result
