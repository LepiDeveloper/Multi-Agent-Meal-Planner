from typing import List

class RecipeCuratorAgent:
    """
    Curates weekly meal plans to maximize diversity.
    Operates at the DAILY PLAN level.
    Fully Python-based.
    """

    def __init__(self):
        self.name = "RecipeCurator"

    def curate_week(
        self,
        ranked_daily_plans: List[dict],
        days: int = 7
    ) -> List[dict]:
        """
        Input:
            ranked_daily_plans: list of daily plan dicts (each with 'meals' + 'snacks')
            days: number of days in the week
        Output:
            curated_week: list of exactly `days` daily plans,  maximizing diversity
        """

        if not ranked_daily_plans:
            return []

        curated_week = []
        used_plan_ids = set()

        for day_idx in range(days):
            # Pick next unused daily plan if possible
            for plan in ranked_daily_plans:
                plan_id = plan.get("plan_id")
                if plan_id not in used_plan_ids:
                    curated_week.append(plan)
                    used_plan_ids.add(plan_id)
                    break
            else:
                # If all daily plans are already used, repeat the top plan
                curated_week.append(ranked_daily_plans[0])

        return curated_week

    def describe_diversity(self, curated_week: List[dict]) -> str:
        """
        Optional: generate a simple Python description of diversity.
        For example, counting repeated meals across the week.
        """
        meal_counts = {}
        for day in curated_week:
            for meal in day.get("meals", []) + day.get("snacks", []):
                name = meal.get("name", "Unknown")
                meal_counts[name] = meal_counts.get(name, 0) + 1

        repeated_meals = [name for name, count in meal_counts.items() if count > 1]
        unique_meals = len(meal_counts) - len(repeated_meals)

        return (
            f"Weekly plan contains {unique_meals} unique meals. "
            f"Repeated meals: {', '.join(repeated_meals) if repeated_meals else 'None'}."
        )
