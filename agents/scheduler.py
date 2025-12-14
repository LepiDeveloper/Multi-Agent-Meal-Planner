from core.llm import OllamaLLM

llm = OllamaLLM()


class SchedulerAgent:
    def __init__(self):
        self.name = "Scheduler"

    def _prepare_for_prompt(self, meal_plan):
        """
        Reduce prompt size by only sending relevant info.
        Each meal needs only name and servings.
        """
        lines = []
        for meal in meal_plan:
            lines.append(f"- {meal['name']} ({meal.get('servings', 1)} servings)")
        return "\n".join(lines)

    def create_schedule(self, meal_plan):
        """
        Organize meals into a weekly schedule and generate a shopping list.
        meal_plan should already be filtered and curated (7 top meals ideally)
        """
        summary = self._prepare_for_prompt(meal_plan)

        prompt = f"""
You are a scheduler.

Given these meals:
{summary}

TASK:
- Assign meals to 7 days
- Generate a shopping list grouped by ingredient type
Output in human-readable format.
"""

        return llm.generate(prompt)
