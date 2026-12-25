import json
from typing import List

from models import InventoryResponse
from services.llm_client import LLMClient


class InventoryAgent:
    """Cleans a grocery list, keeping only usable ingredients."""

    def __init__(self):
        self.llm = LLMClient()

    def run(self, items: List[str]) -> InventoryResponse:
        prompt = (
            "You are a kitchen assistant. Given the JSON array of ingredients:\n"
            f"{json.dumps(items, ensure_ascii=False)}\n"
            "Return a JSON object with:\n"
            "  usable_items: an array of ingredients that are non-empty and suitable for cooking "
            "(remove blank or invalid entries, keep the original names and order, add nothing new),\n"
            "  message: a short confirmation string.\n"
            "Respond ONLY with valid JSON."
        )
        return InventoryResponse(**self.llm.call_model_json(prompt))
