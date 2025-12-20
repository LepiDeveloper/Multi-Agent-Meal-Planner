import json
import re
import time
from core.llm import OllamaLLM

# -----------------------------
# Step 1: Load recipes
# -----------------------------
with open("C:/Users/lexco/PycharmProjects/agents/data/recipes.json", "r", encoding="utf-8") as f:
    recipes = json.load(f)

# -----------------------------
# Step 2: Normalize ingredient names
# -----------------------------
def normalize_ingredient(name: str) -> str:
    name = name.lower()
    name = name.replace("percent", "%")
    name = re.sub(r"[^a-z0-9\s%]", "", name)  # remove punctuation except %
    name = re.sub(r"\s+", " ", name)  # normalize whitespace
    return name.strip()

# Gather unique normalized ingredients
ingredient_set = set()
ingredient_mapping = {}  # original -> normalized
for recipe in recipes:
    for ing in recipe.get("ingredients", []):
        original_name = ing.get("food", "").strip()
        if not original_name:
            continue
        normalized_name = normalize_ingredient(original_name)
        ingredient_set.add(normalized_name)
        ingredient_mapping[original_name.lower()] = normalized_name

ingredients_list = sorted(ingredient_set)
print(f"Found {len(ingredients_list)} unique normalized ingredients")

# -----------------------------
# Step 3: Generate prices in batches
# -----------------------------
llm = OllamaLLM()
BATCH_SIZE = 150
MAX_RETRIES = 3
price_table = {}

for i in range(0, len(ingredients_list), BATCH_SIZE):
    batch = ingredients_list[i:i+BATCH_SIZE]
    batch_text = "\n".join(batch)
    prompt = f"""
You are an expert grocery price estimator.

Here is a list of ingredients:
{batch_text}

TASK:
- For each ingredient, estimate a realistic price in USD.
- Use typical consumer unit sizes (e.g., per pound, per dozen, per cup, etc.).
- Output as a valid JSON dictionary: {{ "ingredient_name": price_in_usd, ... }}
- Only provide JSON, no extra text.
"""

    success = False
    for attempt in range(1, MAX_RETRIES+1):
        try:
            response = llm.generate(prompt)
            batch_prices = json.loads(response)
            price_table.update(batch_prices)
            success = True
            print(f"Batch {i//BATCH_SIZE + 1} succeeded with {len(batch_prices)} prices")
            break
        except Exception as e:
            print(f"Error in batch {i//BATCH_SIZE + 1}, attempt {attempt}: {e}")
            time.sleep(5)

    if not success:
        print(f"Failed to generate prices for batch {i//BATCH_SIZE + 1}, skipping...")

# -----------------------------
# Step 4: Map prices back to recipes
# -----------------------------
for recipe in recipes:
    total_price = 0
    for ing in recipe.get("ingredients", []):
        original_name = ing.get("food", "").lower()
        normalized_name = ingredient_mapping.get(original_name)
        qty = ing.get("quantity", 1)
        price_per_unit = price_table.get(normalized_name, 0)
        total_price += price_per_unit * qty
    recipe["price_per_serving"] = total_price / recipe.get("servings", 1)

# -----------------------------
# Step 5: Save final recipes with prices
# -----------------------------
with open("C:/Users/lexco/PycharmProjects/agents/data/recipes_with_prices.json", "w", encoding="utf-8") as f:
    json.dump(recipes, f, indent=2)

print("Price estimation complete! Recipes saved with price_per_serving.")
