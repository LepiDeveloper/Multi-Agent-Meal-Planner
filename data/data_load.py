from datasets import load_dataset
import json

ds = load_dataset(
    "datahiveai/recipes-with-nutrition",
    split="train",
    streaming=True,
)

with open("recipes.json", "w", encoding="utf-8") as f:
    f.write("[\n")
    first = True

    for r in ds:
        nutrients = json.loads(r.get("total_nutrients", "{}"))

        servings = r.get("servings")
        if not servings or servings <= 0:
            servings = 1

        calories_total = r.get("calories")
        protein_total = nutrients.get("PROCNT", {}).get("quantity")
        carbs_total = nutrients.get("CHOCDF", {}).get("quantity")
        fat_total = nutrients.get("FAT", {}).get("quantity")

        # Parse ingredient fields (they are JSON strings)
        try:
            ingredients = json.loads(r.get("ingredients", "[]"))
        except json.JSONDecodeError:
            ingredients = []

        try:
            ingredient_lines = json.loads(r.get("ingredient_lines", "[]"))
        except json.JSONDecodeError:
            ingredient_lines = []

        recipe = {
            "name": r.get("recipe_name"),
            "url": r.get("url"),
            "servings": servings,
            "calories_per_serving": (
                calories_total / servings if calories_total else None
            ),
            "protein_per_serving": (
                protein_total / servings if protein_total else None
            ),
            "carbs_per_serving": (
                carbs_total / servings if carbs_total else None
            ),
            "fat_per_serving": (
                fat_total / servings if fat_total else None
            ),
            "diet_labels": json.loads(r.get("diet_labels", "[]")),
            "health_labels": json.loads(r.get("health_labels", "[]")),
            "ingredients": ingredients,
            "ingredient_lines": ingredient_lines,
        }

        # Skip incomplete rows
        if not recipe["name"] or recipe["calories_per_serving"] is None:
            continue

        if not first:
            f.write(",\n")
        first = False

        json.dump(recipe, f)

    f.write("\n]")
