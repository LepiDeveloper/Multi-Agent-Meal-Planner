class BudgetAgent:
    def __init__(self):
        self.name = "BudgetAgent"

    def get_recipe_price(self, recipe):
        """Return price per serving; None if missing or invalid."""
        price = recipe.get("price_per_serving_usd")
        if isinstance(price, (int, float)) and price > 0:
            return price
        return None

    def rank_daily_plans(self, daily_plans: list, soft_daily_limit: float = None) -> list:
        """
        Filters and ranks daily plans by cost efficiency.
        Each plan has 'total_cost' computed as sum of recipe prices.
        If soft_daily_limit is set, plans above it are penalized but not discarded.
        """
        ranked = []

        for plan in daily_plans:
            total_cost = 0.0
            valid = True

            for recipe in plan.get("meals", []) + plan.get("snacks", []):
                price = self.get_recipe_price(recipe)
                if price is None:
                    valid = False
                    break
                total_cost += price

            if not valid:
                continue

            plan["total_cost"] = round(total_cost, 2)

            # Apply soft daily limit: small penalty for exceeding it
            if soft_daily_limit is not None and total_cost > soft_daily_limit:
                # Reduce the score proportionally to the excess
                excess_ratio = (total_cost - soft_daily_limit) / soft_daily_limit
                plan["value_score"] = plan.get("nutrition_score", 0) / (1 + excess_ratio)
            else:
                plan["value_score"] = plan.get("nutrition_score", 0) / total_cost

            ranked.append(plan)

        # Sort descending by value_score (higher is better)
        ranked.sort(key=lambda p: p["value_score"], reverse=True)
        return ranked
