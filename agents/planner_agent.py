import json
import re
from typing import Any, List

from models import RecipeResponse, RecipeStep
from services.llm_client import LLMClient, LLMError


class PlannerAgent:
    """Turns a meal idea into a complete recipe."""

    def __init__(self):
        self.llm = LLMClient()

    def run(self, base_recipe: str, ingredients: List[str] | None = None, diet: str = "") -> RecipeResponse:
        prompt = (
            "You are a professional chef. Write a complete recipe for this meal idea: "
            f"{json.dumps(base_recipe, ensure_ascii=False)}\n"
        )
        if diet:
            prompt += f"Every ingredient must fit this diet: {json.dumps(diet, ensure_ascii=False)}\n"
        if ingredients:
            prompt += (
                "Build it around these available ingredients, adding only basic extras: "
                f"{json.dumps(ingredients, ensure_ascii=False)}\n"
            )
        prompt += (
            "Return a JSON object with:\n"
            "  title: the recipe name, as a string,\n"
            '  ingredients: an array of strings with amounts, such as "200 g tofu",\n'
            "  steps: an array of objects, each with step_number (an integer starting at 1) "
            "and instruction (a string).\n"
            "Respond ONLY with valid JSON."
        )
        answer = self.llm.call_model_json(prompt)

        ingredient_texts = self._clean(answer.get("ingredients"), self._ingredient_text)
        step_texts = self._clean(answer.get("steps"), self._step_text)
        if not ingredient_texts or not step_texts:
            raise LLMError("The LLM returned a recipe without ingredients or steps.")

        return RecipeResponse(
            title=str(answer.get("title") or base_recipe).strip(),
            ingredients=ingredient_texts,
            steps=[
                RecipeStep(step_number=number, instruction=text)
                for number, text in enumerate(step_texts, start=1)
            ],
        )

    @staticmethod
    def _clean(values: Any, to_text) -> List[str]:
        """Turn each value into text and drop the blank ones."""
        if not isinstance(values, list):
            return []
        texts = [to_text(value).strip() for value in values]
        return [text for text in texts if text]

    @staticmethod
    def _ingredient_text(value: Any) -> str:
        """Accept "200 g tofu" or {"quantity": 200, "unit": "g", "name": "tofu"}."""
        if isinstance(value, dict):
            name = value.get("name") or value.get("ingredient") or value.get("item")
            amount = value.get("quantity") or value.get("amount")
            return " ".join(str(part) for part in (amount, value.get("unit"), name) if part) if name else ""
        return str(value or "")

    @staticmethod
    def _step_text(value: Any) -> str:
        """Accept {"instruction": "Chop."}, "Chop.", "1. Chop." or "Step 1: Chop."."""
        if isinstance(value, dict):
            value = value.get("instruction") or value.get("description") or value.get("text") or value.get("step")
            if not isinstance(value, str):
                return ""
        return re.sub(r"^\s*(step\s*)?\d+\s*[.):]\s+", "", str(value or ""), flags=re.IGNORECASE)
