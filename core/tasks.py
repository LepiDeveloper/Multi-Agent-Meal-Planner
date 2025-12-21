from typing import List, Optional
from agents.nutritionist import NutritionistAgent
from agents.budget import BudgetAgent
from agents.scheduler import SchedulerAgent
from agents.recipe_curator import RecipeCuratorAgent


def generate_weekly_plan(
        user_profile: dict,
        recipes: list,
        budget_limit: float,
        days: int = 7,
        max_daily_candidates: int = 100,
        soft_daily_multiplier: float = 1.05  # daily soft limit as fraction of average daily budget
) -> Optional[str]:
    """
    Generate a 7-day weekly meal plan.

    Steps:
    1. Generate daily candidates with NutritionistAgent.
    2. Filter/rank by BudgetAgent with soft daily limits.
    3. Curate the week for diversity.
    4. Pass to SchedulerAgent to format the output.
    """

    # --------------------------------------------------
    # Initialize agents
    # --------------------------------------------------
    nutritionist = NutritionistAgent(max_candidates=max_daily_candidates)
    budget_agent = BudgetAgent()
    curator = RecipeCuratorAgent()
    scheduler = SchedulerAgent(days=days)

    # --------------------------------------------------
    # Step 1: Generate daily meal candidates
    # --------------------------------------------------
    daily_candidates = nutritionist.evaluate(user_profile, recipes)
    if not daily_candidates:
        return None

    # --------------------------------------------------
    # Step 2: Rank/filter daily plans with soft daily budget
    # --------------------------------------------------
    average_daily_budget = budget_limit / days
    soft_daily_limit = average_daily_budget * soft_daily_multiplier

    filtered_daily_plans = budget_agent.rank_daily_plans(
        daily_plans=daily_candidates,
        soft_daily_limit=soft_daily_limit
    )

    if not filtered_daily_plans:
        return None

    # --------------------------------------------------
    # Step 3: Curate week for diversity
    # --------------------------------------------------
    curated_week = curator.curate_week(filtered_daily_plans, days=days)
    if not curated_week or len(curated_week) != days:
        return None

    # --------------------------------------------------
    # Step 4: Pass curated week to scheduler for formatting
    # --------------------------------------------------
    return scheduler.create_weekly_plan(curated_week)
