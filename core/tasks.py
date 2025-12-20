from agents.nutritionist import NutritionistAgent
from agents.budget import BudgetAgent


def generate_weekly_plan(user_profile, recipes, budget_limit):
    """
    Generates weekly meal plans using:
    1. NutritionistAgent (rule-based, nutrition-first)
    2. BudgetAgent (deterministic pricing + value ranking)

    Returns:
        dict: {
            "nutrition_ranked": [...],
            "budget_ranked": [...]
        }
    """

    # Initialize agents
    nutritionist = NutritionistAgent(max_candidates=100)
    budget_agent = BudgetAgent()

    # Step 1: Nutritionist generates and ranks candidate plans
    candidate_plans = nutritionist.evaluate(user_profile, recipes)

    if not candidate_plans:
        return {
            "nutrition_ranked": [],
            "budget_ranked": []
        }

    # Already sorted by nutrition_score
    nutrition_ranked = candidate_plans

    # Step 2: BudgetAgent filters and ranks by value under budget
    budget_ranked = budget_agent.evaluate(
        candidate_plans=candidate_plans,
        budget_limit=budget_limit
    )

    return {
        "nutrition_ranked": nutrition_ranked,
        "budget_ranked": budget_ranked
    }
