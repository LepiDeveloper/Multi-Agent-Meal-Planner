from core.llm import OllamaLLM

llm = OllamaLLM()


class BudgetAgent:
    def __init__(self):
        self.name = "BudgetAgent"

    def _prepare_for_prompt(self, recipes):
        """
        Reduce prompt size by sending only the info needed for budgeting.
        """
        lines = []
        for r in recipes:
            price = r.get("price_per_serving", "N/A")
            lines.append(f"- {r['name']} (${price} per serving)")
        return "\n".join(lines)

    def evaluate(self, budget_limit, recipes):
        """
        Recommend meals within the budget.
        """
        recipe_summary = self._prepare_for_prompt(recipes)

        prompt = f"""
You are a budget-conscious meal planner.

Available meals:
{recipe_summary}

User budget limit: ${budget_limit} per day.

TASK:
- Select meals that fit within the budget
- Mention the total estimated cost
Output in human-readable format.
"""

        return llm.generate(prompt)
