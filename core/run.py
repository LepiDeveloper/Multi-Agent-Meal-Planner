import json
from core.tasks import generate_weekly_plan

# Load recipes with prices
with open(
    "C:/Users/lexco/PycharmProjects/agents/data/recipes_with_prices.json",
    "r",
    encoding="utf-8"
) as f:
    recipes = json.load(f)

# Define multiple user profiles
users = [
    {
        "name": "User 1",
        "profile": {
            "calories_per_day": 2000,
            "diet": "gluten-free",
            "protein": "high"
        },
        "budget_limit": 100
    },
    {
        "name": "User 2",
        "profile": {
            "calories_per_day": 1800,
            "diet": "vegetarian",
            "protein": "medium"
        },
        "budget_limit": 1000
    },
    {
        "name": "User 3",
        "profile": {
            "calories_per_day": 2500,
            "diet": "none",
            "protein": "high"
        },
        "budget_limit": 150
    }
]

# Generate meal plans for each user
weekly_plans = {}

for user in users:
    weekly_plans[user["name"]] = generate_weekly_plan(
        user_profile=user["profile"],
        recipes=recipes,
        budget_limit=user["budget_limit"]
    )

# Print results
print("\nWeekly Meal Plans + Shopping Lists:\n")

for user_name, plan in weekly_plans.items():
    print(f"{'=' * 40}")
    print(f"{user_name}")
    print(f"{'=' * 40}")
    print(plan)
    print("\n")
