import json

# ---- Load input files ----
with open("deduped_ingredients.json", "r", encoding="utf-8") as f:
    ingredients = set(json.load(f))

with open("duplicate_dictionary.json", "r", encoding="utf-8") as f:
    duplicate_dict = json.load(f)

# ---- Build variant → canonical lookup ----
variant_to_canonical = {}

for canonical, variants in duplicate_dict.items():
    variant_to_canonical[canonical] = canonical
    for v in variants:
        variant_to_canonical[v] = canonical

# ---- Deduplicate ingredient list ----
final_ingredients = set()

for ingredient in ingredients:
    final_ingredients.add(
        variant_to_canonical.get(ingredient, ingredient)
    )

# ---- Rebuild duplicate dictionary (transitive-safe) ----
final_duplicate_dict = {}

for canonical, variants in duplicate_dict.items():
    resolved = set()

    for v in variants:
        resolved_variant = variant_to_canonical.get(v, v)
        if resolved_variant != canonical:
            resolved.add(resolved_variant)

    if resolved:
        final_duplicate_dict[canonical] = sorted(resolved)

# ---- Write outputs ----
with open("deduped_ingredients.json", "w", encoding="utf-8") as f:
    json.dump(sorted(final_ingredients), f, indent=2)

with open("final_duplicate_dictionary.json", "w", encoding="utf-8") as f:
    json.dump(final_duplicate_dict, f, indent=2)

print("Deduplication complete.")
print(f"Final ingredient count: {len(final_ingredients)}")
print(f"Duplicate groups: {len(final_duplicate_dict)}")
