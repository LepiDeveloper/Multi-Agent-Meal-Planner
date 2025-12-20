class BudgetAgent:
    def __init__(self):
        self.name = "BudgetAgent"

    def get_recipe_price(self, recipe):
        """
        Returns deterministic price per serving.
        Returns None if price is missing or invalid.
        """
        price = recipe.get("price_per_serving_usd")
        if isinstance(price, (int, float)) and price > 0:
            return price
        return None

    def evaluate(self, candidate_plans, budget_limit):
        """
        Filters and ranks meal plans by value under budget.

        value_score = nutrition_score / total_cost

        Plans containing any zero-priced or missing-priced recipes
        are treated as invalid and excluded.
        """
        ranked_plans = []

        for plan in candidate_plans:
            total_cost = 0.0
            invalid_plan = False

            for recipe in plan.get("meals", []) + plan.get("snacks", []):
                price = self.get_recipe_price(recipe)

                if price is None:
                    invalid_plan = True
                    break

                total_cost += price

            if invalid_plan:
                continue

            plan["total_cost_usd"] = round(total_cost, 2)

            if total_cost > budget_limit:
                continue

            nutrition_score = plan.get("nutrition_score", 0)

            plan["value_score"] = (
                nutrition_score / total_cost
            )

            ranked_plans.append(plan)

        ranked_plans.sort(
            key=lambda p: p["value_score"],
            reverse=True
        )

        return ranked_plans
