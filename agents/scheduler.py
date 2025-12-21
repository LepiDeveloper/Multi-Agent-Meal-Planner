from collections import defaultdict
from core.llm import OllamaLLM


class SchedulerAgent:
    def __init__(self, days=7, llm=None):
        self.name = "Scheduler"
        self.days = days
        self.llm = llm or OllamaLLM()

    # ----------------------------
    # Deterministic logic
    # ----------------------------
    def _assign_days(self, daily_plans):
        """
        Assigns one full meal plan per day.
        """
        return {
            f"Day {i + 1}": daily_plans[i]
            for i in range(min(self.days, len(daily_plans)))
        }

    def _aggregate_ingredients(self, weekly_schedule):
        shopping = defaultdict(float)

        for plan in weekly_schedule.values():
            for recipe in plan.get("meals", []) + plan.get("snacks", []):
                for ing in recipe.get("ingredients", []):
                    name = ing["food"]
                    qty = ing.get("quantity", 1)
                    shopping[name] += qty

        return dict(shopping)

    def _calculate_total_cost(self, weekly_schedule):
        return round(
            sum(
                plan.get("total_cost_usd", 0)
                for plan in weekly_schedule.values()
            ),
            2
        )

    # ----------------------------
    # LLM formatting (presentation only)
    # ----------------------------
    def _format_output(self, weekly_schedule, shopping_list, total_cost):
        day_blocks = []

        for day, plan in weekly_schedule.items():
            lines = [f"{day} (Daily cost: ${plan.get('total_cost_usd', 0):.2f})"]
            for recipe in plan.get("meals", []) + plan.get("snacks", []):
                price = recipe.get("price_per_serving_usd", 0)
                lines.append(
                    f"  - {recipe['name']} (${price:.2f}/serving)"
                )
            day_blocks.append("\n".join(lines))

        shopping_lines = [
            f"- {ing}: {round(qty, 2)}"
            for ing, qty in shopping_list.items()
        ]

        prompt = f"""
You are presenting a weekly meal prep schedule.

Weekly Schedule:
{chr(10).join(day_blocks)}

Shopping List:
{chr(10).join(shopping_lines)}

Total Estimated Weekly Cost: ${total_cost}

TASK:
- Present this clearly for an end user
- Use headings and bullet points
- Do NOT invent meals, ingredients, or prices
"""

        return self.llm.generate(prompt)

    # ----------------------------
    # Public entry point
    # ----------------------------
    def create_weekly_plan(self, daily_plans):
        """
        daily_plans: list of full-day meal plans
        """
        if not daily_plans:
            return None

        weekly_schedule = self._assign_days(daily_plans)
        shopping_list = self._aggregate_ingredients(weekly_schedule)
        total_cost = self._calculate_total_cost(weekly_schedule)

        return self._format_output(
            weekly_schedule=weekly_schedule,
            shopping_list=shopping_list,
            total_cost=total_cost
        )
