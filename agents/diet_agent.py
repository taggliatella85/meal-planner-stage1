import json
from typing import List

from models import DietResponse
from services.llm_client import LLMClient, LLMError

RECIPE_COUNT = 5
MAX_ATTEMPTS = 2


class DietAgent:
    """Keeps the ingredients that fit a diet and suggests recipes with them."""

    def __init__(self):
        self.llm = LLMClient()

    def run(self, items: List[str], diet: str) -> DietResponse:
        prompt = (
            "You are a diet assistant. Given the JSON array of ingredients:\n"
            f"{json.dumps(items, ensure_ascii=False)}\n"
            f"and the diet: {json.dumps(diet, ensure_ascii=False)}\n"
            "Return a JSON object with:\n"
            "  compatible_items: an array of the given ingredients that the diet allows "
            "(keep the original names, add nothing new),\n"
            f"  suggested_recipe_ideas: an array of exactly {RECIPE_COUNT} recipe names, as strings, "
            "that fit the diet and use the compatible ingredients.\n"
            "Respond ONLY with valid JSON."
        )
        # Models sometimes miscount, so drop extra recipes and ask again if there are too few.
        for _ in range(MAX_ATTEMPTS):
            result = DietResponse(**self.llm.call_model_json(prompt))
            if len(result.suggested_recipe_ideas) >= RECIPE_COUNT:
                result.suggested_recipe_ideas = result.suggested_recipe_ideas[:RECIPE_COUNT]
                return result
        raise LLMError(f"The LLM did not suggest {RECIPE_COUNT} recipes.")
