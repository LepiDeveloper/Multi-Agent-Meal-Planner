from collections import defaultdict
from core.llm import OllamaLLM


class SchedulerAgent:
    """
    Responsible ONLY for:
    - Assigning daily plans to days
    - Aggregating ingredients
    - Computing weekly cost
    - Formatting output for the end user

    Assumes input daily plans are already valid.
    """

    def __init__(self, days=7, llm=None):
        self.name = "SchedulerAgent"
        self.days = days
        self.llm = llm or OllamaLLM()

    # --------------------------------------------------
    # Structural helpers
    # --------------------------------------------------

    def _assign_days(self, daily_plans):
        if len(daily_plans) != self.days:
            raise ValueError(
                f"Scheduler requires exactly {self.days} daily plans, "
                f"got {len(daily_plans)}"
            )

        return {
            f"Day {i + 1}": daily_plans[i]
            for i in range(self.days)
        }

    def _aggregate_ingredients(self, weekly_schedule):
        shopping = defaultdict(float)

        for plan in weekly_schedule.values():
            for recipe in plan.get("meals", []) + plan.get("snacks", []):
                for ing in recipe.get("ingredients", []):
                    name = ing.get("food")
                    qty = ing.get("quantity", 1)

                    if not name:
                        continue

                    shopping[name] += float(qty)

        return dict(shopping)

    def _calculate_total_cost(self, weekly_schedule):
        return round(
            sum(
                plan.get("total_cost", 0.0)
                for plan in weekly_schedule.values()
            ),
            2
        )

    # --------------------------------------------------
    # Presentation (LLM)
    # --------------------------------------------------

    def _format_output(self, weekly_schedule, shopping_list, total_cost):
        day_blocks = []

        for day, plan in weekly_schedule.items():
            lines = [
                f"{day} (Daily cost: ${plan['total_cost']:.2f})"
            ]

            for recipe in plan.get("meals", []) + plan.get("snacks", []):
                price = recipe.get("price_per_serving_usd", 0.0)
                lines.append(
                    f"  - {recipe['name']} (${price:.2f}/serving)"
                )

            day_blocks.append("\n".join(lines))

        shopping_lines = [
            f"- {ingredient}: {round(quantity, 2)}"
            for ingredient, quantity in shopping_list.items()
        ]

        prompt = f"""
You are presenting a weekly meal prep schedule.

Weekly Schedule:
{chr(10).join(day_blocks)}

Shopping List:
{chr(10).join(shopping_lines)}

Total Estimated Weekly Cost: ${total_cost}

RULES:
- Present information clearly and concisely
- Use headings and bullet points
- Do NOT invent meals, ingredients, prices, or costs
- Do NOT alter quantities or totals
"""

        return self.llm.generate(prompt)

    # --------------------------------------------------
    # Public API
    # --------------------------------------------------

    def create_weekly_plan(self, daily_plans):
        """
        daily_plans: list of EXACTLY `days` daily meal plans
        """

        if not daily_plans:
            return None

        weekly_schedule = self._assign_days(daily_plans)
        shopping_list = self._aggregate_ingredients(weekly_schedule)
        total_cost = self._calculate_total_cost(weekly_schedule)

        return self._format_output(
            weekly_schedule=weekly_schedule,
            shopping_list=shopping_list,
            total_cost=total_cost,
        )
