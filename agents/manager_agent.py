from concurrent.futures import ThreadPoolExecutor
from typing import List

from agents.diet_agent import DietAgent
from agents.inventory_agent import InventoryAgent
from agents.planner_agent import PlannerAgent
from models import AskResponse, RecipeResponse, RecommendResponse


class ManagerAgent:
    """Runs the other agents in order, passing each result to the next one."""

    def __init__(self):
        self.inventory_agent = InventoryAgent()
        self.diet_agent = DietAgent()
        self.planner_agent = PlannerAgent()

    def run(self, items: List[str], diet: str) -> AskResponse:
        inventory = self.inventory_agent.run(items)
        diet_result = self.diet_agent.run(inventory.usable_items, diet)
        return AskResponse(
            usable_items=inventory.usable_items,
            diet_filtered=diet_result.compatible_items,
            suggestions=diet_result.suggested_recipe_ideas,
        )

    def recommend(self, items: List[str], diet: str, recipe_count: int) -> RecommendResponse:
        result = self.run(items, diet)
        ideas = result.suggestions[:recipe_count]

        def plan(idea: str) -> RecipeResponse:
            return self.planner_agent.run(idea, result.diet_filtered, diet)

        # Write the recipes at the same time, so five take about as long as one.
        with ThreadPoolExecutor(max_workers=len(ideas)) as pool:
            return RecommendResponse(recipes=list(pool.map(plan, ideas)))
