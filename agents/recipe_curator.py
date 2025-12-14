from core.llm import OllamaLLM

llm = OllamaLLM()


class RecipeCuratorAgent:
    def __init__(self):
        self.name = "RecipeCurator"

    def _curate_week(self, recipes):
        """
        Ensure variety by rotating meals and marking light substitutions.
        Expects already filtered top recipes.
        """
        week_plan = []
        seen = set()

        for i in range(7):
            recipe = recipes[i % len(recipes)]

            # Rotate variations if repeated
            variation = recipe["name"]
            if recipe["name"] in seen:
                variation += " (alternate seasoning or side)"
            seen.add(recipe["name"])

            week_plan.append({
                "day": i + 1,
                "name": variation,
                "calories": recipe.get("calories_per_serving", 0),
                "protein": recipe.get("protein_per_serving", 0)
            })

        return week_plan

    def _format_for_prompt(self, week_plan):
        """
        Only send meal names and light context to LLM to reduce prompt size.
        """
        lines = [f"Day {d['day']}: {d['name']}" for d in week_plan]
        return "\n".join(lines)

    def adapt(self, selected_recipes):
        """
        selected_recipes should already be filtered by NutritionistAgent.get_candidates().
        """
        week_plan = self._curate_week(selected_recipes)
        summary = self._format_for_prompt(week_plan)

        prompt = f"""
You are a professional recipe curator.

Here is a 7-day meal plan:
{summary}

TASK:
Briefly explain how this plan adds variety and avoids repetition.
Do not list meals again.
Write 3–5 friendly sentences for a user.
"""

        return llm.generate(prompt), week_plan
