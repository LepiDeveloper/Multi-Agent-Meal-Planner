import json
import re
from pathlib import Path

# -------------------------------------------------
# File paths (adjust if needed)
# -------------------------------------------------
RECIPES_FILE = Path("C:/Users/lexco/PycharmProjects/agents/data/recipes.json")
CANONICAL_MAP_FILE = Path("C:/Users/lexco/PycharmProjects/agents/data/duplicate_dictionary.json")
INGREDIENT_PRICES_FILE = Path("C:/Users/lexco/PycharmProjects/agents/data/ingredients_with_price.json")
OUTPUT_FILE = Path("C:/Users/lexco/PycharmProjects/agents/data/recipes_with_prices.json")

# -------------------------------------------------
# Normalization
# -------------------------------------------------
def normalize(text: str) -> str:
    text = text.lower()
    text = text.replace("percent", "%")
    text = re.sub(r"[^a-z0-9\s%]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

# -------------------------------------------------
# Load data
# -------------------------------------------------
with RECIPES_FILE.open("r", encoding="utf-8") as f:
    recipes = json.load(f)

with CANONICAL_MAP_FILE.open("r", encoding="utf-8") as f:
    canonical_map = json.load(f)

with INGREDIENT_PRICES_FILE.open("r", encoding="utf-8") as f:
    ingredient_prices = json.load(f)

# -------------------------------------------------
# Build alias → canonical lookup
# -------------------------------------------------
alias_to_canonical = {}

for canonical, aliases in canonical_map.items():
    canonical_norm = normalize(canonical)
    alias_to_canonical[canonical_norm] = canonical_norm

    for alias in aliases:
        alias_to_canonical[normalize(alias)] = canonical_norm

# -------------------------------------------------
# Price recipes
# -------------------------------------------------
for recipe in recipes:
    total_cost = 0.0
    priced_ingredient_count = 0
    ingredient_count = len(recipe.get("ingredients", []))

    for ing in recipe.get("ingredients", []):
        raw_name = ing.get("food")
        if not raw_name:
            continue

        normalized_name = normalize(raw_name)
        canonical = alias_to_canonical.get(normalized_name)
        if not canonical:
            continue

        price_entry = ingredient_prices.get(canonical)
        if not price_entry:
            continue

        price = None
        if isinstance(price_entry, dict):
            price = price_entry.get("price_usd")
        elif isinstance(price_entry, (int, float)):
            price = price_entry

        # Skip null, missing, or invalid prices
        if price is None or not isinstance(price, (int, float)):
            continue

        quantity = ing.get("quantity", 1) or 1
        total_cost += price * quantity
        priced_ingredient_count += 1

    servings = recipe.get("servings", 1) or 1

    recipe["total_price_estimated_usd"] = round(total_cost, 2)
    recipe["price_per_serving_usd"] = round(total_cost / servings, 2)
    recipe["priced_ingredient_count"] = priced_ingredient_count
    recipe["pricing_coverage"] = round(
        priced_ingredient_count / max(ingredient_count, 1),
        2
    )

# -------------------------------------------------
# Save results
# -------------------------------------------------
with OUTPUT_FILE.open("w", encoding="utf-8") as f:
    json.dump(recipes, f, indent=2, ensure_ascii=False)

print(f"Pricing complete. Output written to {OUTPUT_FILE}")
