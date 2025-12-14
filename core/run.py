
import json
from core.tasks import generate_weekly_plan

# Load recipes from JSON
with open("C:/Users/lexco/PycharmProjects/agents/data/recipes.json", "r") as f:
    recipes = json.load(f)

user_profile = {
    "calories_per_day": 2000,
    "diet": "gluten-free",
    "protein": "high"
}

budget_limit = 15

weekly_plan = generate_weekly_plan(user_profile, recipes, budget_limit)

print("\nWeekly Meal Plan + Shopping List:\n")
print(weekly_plan)
