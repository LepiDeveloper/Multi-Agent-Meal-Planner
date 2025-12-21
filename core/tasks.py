from agents.nutritionist import NutritionistAgent
from agents.budget import BudgetAgent
from agents.scheduler import SchedulerAgent


def generate_weekly_plan(user_profile, recipes, budget_limit):
    nutritionist = NutritionistAgent(max_candidates=100)
    budget_agent = BudgetAgent()
    scheduler = SchedulerAgent(days=7)

    # Nutrition-first daily plans
    candidate_plans = nutritionist.evaluate(user_profile, recipes)
    if not candidate_plans:
        return None

    # Budget-filtered daily plans
    budget_ranked = budget_agent.evaluate(
        candidate_plans=candidate_plans,
        budget_limit=budget_limit
    )
    if not budget_ranked:
        return None

    # Take top N daily plans
    top_daily_plans = budget_ranked[:7]

    # End user sees only formatted weekly plan
    return scheduler.create_weekly_plan(top_daily_plans)
