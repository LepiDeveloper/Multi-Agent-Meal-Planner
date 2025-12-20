from itertools import combinations

class NutritionistAgent:
    def __init__(self, max_candidates=100, meal_pool_limit=30, snack_pool_limit=20):
        """
        Fully Python-based, rule-driven NutritionistAgent (optimized)
        max_candidates: maximum number of meal plans to return
        meal_pool_limit / snack_pool_limit: limit number of recipes for combination generation
        """
        self.max_candidates = max_candidates
        self.meal_pool_limit = meal_pool_limit
        self.snack_pool_limit = snack_pool_limit

    def _filter_recipes(self, recipes, user_profile):
        """Filter recipes based on diet, protein preference, and calorie bounds."""
        diet = user_profile.get("diet", "any").lower()
        protein_pref = user_profile.get("protein", "any").lower()

        MIN_MEAL_CALORIES, MAX_MEAL_CALORIES = 150, 1000
        MIN_SNACK_CALORIES, MAX_SNACK_CALORIES = 50, 200

        meals, snacks = [], []

        for r in recipes:
            calories = r.get("calories_per_serving")
            protein = r.get("protein_per_serving")
            if calories is None or protein is None:
                continue

            labels = [label.lower() for label in r.get("health_labels", []) + r.get("diet_labels", [])]

            # Diet filtering
            if diet != "any" and diet not in labels:
                continue

            # Protein preference
            if protein_pref == "high" and protein < 20:
                continue
            elif protein_pref == "moderate" and protein < 12:
                continue
            elif protein_pref == "low" and protein > 25:
                continue

            # Categorize meals vs snacks
            if MIN_MEAL_CALORIES <= calories <= MAX_MEAL_CALORIES:
                meals.append(r)
            elif MIN_SNACK_CALORIES <= calories <= MAX_SNACK_CALORIES:
                snacks.append(r)

        # Sort by protein density
        meals.sort(key=lambda r: r["protein_per_serving"] / r["calories_per_serving"], reverse=True)
        snacks.sort(key=lambda r: r["protein_per_serving"] / r["calories_per_serving"], reverse=True)

        return meals, snacks

    def _generate_combinations(self, meals, snacks, user_profile):
        """
        Generate meal plan combinations efficiently using limited top pools.
        Uses indices to save memory.
        """
        calorie_target = user_profile.get("calories_per_day", 2000)
        MIN_MEALS, MAX_MEALS = 2, 3
        SNACK_COUNT = 2
        CALORIE_MARGIN = 250

        # Limit pools to avoid combinatorial explosion
        top_meals = meals[:self.meal_pool_limit]
        top_snacks = snacks[:self.snack_pool_limit]

        candidate_plans = []
        plan_id = 0

        for n in range(MIN_MEALS, MAX_MEALS + 1):
            for meal_combo in combinations(range(len(top_meals)), n):
                for snack_combo in combinations(range(len(top_snacks)), SNACK_COUNT):
                    combo_indices = list(meal_combo) + list(snack_combo)
                    total_calories = sum(
                        top_meals[i]["calories_per_serving"] if i < len(top_meals)
                        else top_snacks[i - len(top_meals)]["calories_per_serving"]
                        for i in combo_indices
                    )

                    # Skip if outside calorie margin
                    if not (calorie_target - CALORIE_MARGIN <= total_calories <= calorie_target + CALORIE_MARGIN):
                        continue

                    total_protein = sum(
                        top_meals[i]["protein_per_serving"] if i < len(top_meals)
                        else top_snacks[i - len(top_meals)]["protein_per_serving"]
                        for i in combo_indices
                    )

                    # Nutrition score: protein density * closeness to calorie target
                    calorie_score = max(0, 1 - abs(total_calories - calorie_target) / calorie_target)
                    protein_score = total_protein / total_calories
                    total_score = calorie_score * protein_score

                    candidate_plans.append({
                        "plan_id": f"plan_{plan_id}",
                        "meal_indices": meal_combo,
                        "snack_indices": snack_combo,
                        "total_calories": total_calories,
                        "total_protein": total_protein,
                        "nutrition_score": total_score
                    })
                    plan_id += 1

        # Sort by nutrition score
        candidate_plans.sort(key=lambda p: p["nutrition_score"], reverse=True)

        # Attach full JSON only for top N plans
        top_plans = []
        for plan in candidate_plans[:self.max_candidates]:
            meals_list = [top_meals[i] for i in plan["meal_indices"]]
            snacks_list = [top_snacks[i] for i in plan["snack_indices"]]
            top_plans.append({
                "plan_id": plan["plan_id"],
                "meals": meals_list,
                "snacks": snacks_list,
                "total_calories": plan["total_calories"],
                "total_protein": plan["total_protein"],
                "nutrition_score": plan["nutrition_score"]
            })

        return top_plans

    def evaluate(self, user_profile, recipes):
        """Return top-ranked meal plans with full recipe JSON."""
        meals, snacks = self._filter_recipes(recipes, user_profile)
        if not meals or not snacks:
            return []

        return self._generate_combinations(meals, snacks, user_profile)
