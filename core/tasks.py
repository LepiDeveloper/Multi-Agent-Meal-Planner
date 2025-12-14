import json
from core.llm import OllamaLLM
from agents.nutritionist import NutritionistAgent

# Load recipes
with open("C:/Users/lexco/PycharmProjects/agents/data/recipes.json", "r", encoding="utf-8") as f:
    recipes = json.load(f)

# Initialize LLM and agent
llm = OllamaLLM()
agent = NutritionistAgent(max_candidates=50)

# Test user profile
user_profile = {
    "calories_per_day": 2500,
    "diet": "gluten-free",
    "protein": "high"
}

# Get recommendation from agent
recommendation = agent.evaluate(user_profile, recipes)

print("\nNutritionistAgent output:\n")
print(recommendation)
