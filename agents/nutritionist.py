from itertools import combinations
from core.llm import OllamaLLM

llm = OllamaLLM()


class NutritionistAgent:
    def __init__(self, max_candidates=200):
        """
        max_candidates: number of recipes to consider when generating combinations
        """
        self.name = "Nutritionist"
        self.max_candidates = max_candidates

    def _filter_recipes(self, user_profile, recipes):
        """
        Filters recipes based on diet, protein preference, and calorie bounds.
        Separates meals from snacks based on calorie ranges.
        """
        diet = user_profile.get("diet", "any").lower()
        protein_pref = user_profile.get("protein", "any").lower()

        MIN_MEAL_CALORIES = 150
        MAX_MEAL_CALORIES = 1000
        MIN_SNACK_CALORIES = 50
        MAX_SNACK_CALORIES = 200

        meals = []
        snacks = []

        for r in recipes:
            calories = r.get("calories_per_serving")
            protein = r.get("protein_per_serving")
            if calories is None or protein is None:
                continue

            labels = [
                label.lower()
                for label in (r.get("health_labels", []) + r.get("diet_labels", []))
            ]

            # Diet filtering
            if diet != "any":
                if diet == "vegetarian" and "vegetarian" not in labels:
                    continue
                if diet == "vegan" and "vegan" not in labels:
                    continue
                if diet == "gluten-free" and "gluten-free" not in labels:
                    continue

            # Protein preferences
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

        # Rank by protein density (protein per calorie)
        meals.sort(
            key=lambda r: r["protein_per_serving"] / r["calories_per_serving"],
            reverse=True,
        )
        snacks.sort(
            key=lambda r: r["protein_per_serving"] / r["calories_per_serving"],
            reverse=True,
        )

        return meals[:self.max_candidates], snacks[:self.max_candidates]

    def _select_combinations(self, meals, snacks, user_profile):
        """
        Select 2–3 meals + 2 snacks aiming to match daily calorie target within ±200 kcal.
        Chooses the combo with highest total protein.
        """
        calorie_target = user_profile.get("calories_per_day", 2000)
        calorie_margin = 200
        MIN_MEALS = 2
        MAX_MEALS = 3
        SNACK_COUNT = 2

        best_valid_combo = None
        best_fallback_combo = None

        for n in range(MIN_MEALS, MAX_MEALS + 1):
            for meal_combo in combinations(meals, n):
                for snack_combo in combinations(snacks, SNACK_COUNT):
                    combo = list(meal_combo + snack_combo)
                    total_calories = sum(r["calories_per_serving"] for r in combo)
                    total_protein = sum(r["protein_per_serving"] for r in combo)

                    # Check if combo is within ±200 kcal
                    if calorie_target - calorie_margin <= total_calories <= calorie_target + calorie_margin:
                        if (
                            best_valid_combo is None
                            or total_protein > best_valid_combo[2]
                        ):
                            best_valid_combo = (combo, total_calories, total_protein)

                    # Always track fallback combo (closest to target)
                    if best_fallback_combo is None:
                        best_fallback_combo = (combo, total_calories, total_protein)
                    else:
                        fallback_score_current = abs(calorie_target - best_fallback_combo[1])
                        fallback_score_new = abs(calorie_target - total_calories)
                        if (
                            fallback_score_new < fallback_score_current
                            or (
                                fallback_score_new == fallback_score_current
                                and total_protein > best_fallback_combo[2]
                            )
                        ):
                            best_fallback_combo = (combo, total_calories, total_protein)

        # Return valid combo if found, else fallback
        return best_valid_combo or best_fallback_combo or ([], 0, 0)

    def _format_recipes_for_prompt(self, recipes):
        """Formats recipes for the LLM prompt."""
        return "\n".join(
            f"- {r['name']} ({round(r['calories_per_serving'])} kcal, {round(r['protein_per_serving'], 1)}g protein)"
            for r in recipes
        )

    def evaluate(self, user_profile, recipes):
        meals, snacks = self._filter_recipes(user_profile, recipes)
        selected_recipes, total_calories, total_protein = self._select_combinations(meals, snacks, user_profile)

        if not selected_recipes:
            return "Based on your dietary needs, I could not find suitable meals."

        recipe_text = self._format_recipes_for_prompt(selected_recipes)
        prompt = f"""
You are a certified nutritionist. User profile:
- Daily calorie target: {user_profile.get('calories_per_day', 'Not specified')} kcal
- Diet: {user_profile.get('diet', 'any')}
- Protein preference: {user_profile.get('protein', 'any')}

Available meals and snacks:
{recipe_text}

TASK: Recommend 2–3 meals and 2 snacks for this user that together are within ±200 kcal of their daily target.

RULES:
- Do NOT include code or JSON
- Do NOT explain your reasoning step-by-step
- Write in clear, friendly English
- Mention calories and protein for each recommended meal/snack
- Include the total calories and total protein at the end, using the actual sums:
Total calories: {round(total_calories)} kcal
Total protein: {round(total_protein, 1)} g
- Start your answer with: "Based on your dietary needs..."
"""
        recommendation = llm.generate(prompt)
        return recommendation
