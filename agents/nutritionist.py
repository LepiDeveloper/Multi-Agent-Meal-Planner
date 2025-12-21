from itertools import combinations


class NutritionistAgent:
    """
    Generates VALID DAILY meal plans based on nutrition constraints.
    Does not consider budget or weekly structure.
    """

    def __init__(self, max_candidates=500, meal_pool_limit=100, snack_pool_limit=40):
        self.max_candidates = max_candidates
        self.meal_pool_limit = meal_pool_limit
        self.snack_pool_limit = snack_pool_limit

    # --------------------------------------------------
    # Recipe filtering
    # --------------------------------------------------

    def _filter_recipes(self, recipes, user_profile):
        diet = user_profile.get("diet", "any").lower()
        protein_pref = user_profile.get("protein", "any").lower()

        MIN_MEAL_CALORIES, MAX_MEAL_CALORIES = 150, 1000
        MIN_SNACK_CALORIES, MAX_SNACK_CALORIES = 50, 200

        meals, snacks = [], []

        for recipe in recipes:
            calories = recipe.get("calories_per_serving")
            protein = recipe.get("protein_per_serving")

            if not isinstance(calories, (int, float)) or not isinstance(protein, (int, float)):
                continue

            labels = [
                label.lower()
                for label in recipe.get("health_labels", [])
                + recipe.get("diet_labels", [])
            ]

            # Diet constraint
            if diet != "any" and diet not in labels:
                continue

            # Protein preference constraint
            if protein_pref == "high" and protein < 20:
                continue
            if protein_pref == "moderate" and protein < 12:
                continue
            if protein_pref == "low" and protein > 25:
                continue

            if MIN_MEAL_CALORIES <= calories <= MAX_MEAL_CALORIES:
                meals.append(recipe)
            elif MIN_SNACK_CALORIES <= calories <= MAX_SNACK_CALORIES:
                snacks.append(recipe)

        meals.sort(
            key=lambda r: r["protein_per_serving"] / r["calories_per_serving"],
            reverse=True,
        )
        snacks.sort(
            key=lambda r: r["protein_per_serving"] / r["calories_per_serving"],
            reverse=True,
        )

        return meals[: self.meal_pool_limit], snacks[: self.snack_pool_limit]

    # --------------------------------------------------
    # Daily plan generation
    # --------------------------------------------------

    def _generate_daily_plans(self, meals, snacks, user_profile):
        calorie_target = user_profile.get("calories_per_day", 2000)

        MIN_MEALS, MAX_MEALS = 2, 3
        SNACK_COUNT = 2
        CALORIE_MARGIN = 250

        daily_plans = []
        plan_id = 0

        for meal_count in range(MIN_MEALS, MAX_MEALS + 1):
            for meal_combo in combinations(meals, meal_count):
                for snack_combo in combinations(snacks, SNACK_COUNT):
                    all_items = list(meal_combo) + list(snack_combo)

                    total_calories = sum(
                        item["calories_per_serving"] for item in all_items
                    )

                    if not (
                        calorie_target - CALORIE_MARGIN
                        <= total_calories
                        <= calorie_target + CALORIE_MARGIN
                    ):
                        continue

                    total_protein = sum(
                        item["protein_per_serving"] for item in all_items
                    )

                    calorie_score = max(
                        0.0,
                        1.0 - abs(total_calories - calorie_target) / calorie_target,
                    )
                    protein_score = total_protein / total_calories
                    nutrition_score = calorie_score * protein_score

                    daily_plans.append(
                        {
                            "plan_id": f"day_plan_{plan_id}",
                            "meals": list(meal_combo),
                            "snacks": list(snack_combo),
                            "total_calories": round(total_calories, 1),
                            "total_protein": round(total_protein, 1),
                            "nutrition_score": nutrition_score,
                        }
                    )

                    plan_id += 1

        daily_plans.sort(
            key=lambda p: p["nutrition_score"], reverse=True
        )

        return daily_plans[: self.max_candidates]

    # --------------------------------------------------
    # Public API
    # --------------------------------------------------

    def evaluate(self, user_profile, recipes):
        """
        Returns a list of VALID DAILY meal plans.
        Each plan represents exactly one day.
        """

        meals, snacks = self._filter_recipes(recipes, user_profile)

        if not meals or not snacks:
            return []

        return self._generate_daily_plans(meals, snacks, user_profile)
