import json
import unicodedata
import re
from collections import defaultdict

# =========================
# NORMALIZATION CONFIG
# =========================

NOISE_WORDS = {
    "fresh", "dried", "canned", "can", "packed", "in", "with",
    "raw", "cooked", "organic",
    "low", "fat", "fatfree", "fat-free",
    "percent", "lean", "extra", "virgin"
}

SPELLING_NORMALIZATION = {
    "fillet": "filet",
    "filets": "filet",
    "chilli": "chili",
    "chillies": "chilies",
}

COMPOUND_JOINS = {
    ("corn", "meal"),
    ("corn", "starch"),
    ("bread", "crumbs"),
    ("bread", "flour"),
    ("ice", "cream"),
    ("peanut", "butter"),
}

# =========================
# NORMALIZATION FUNCTIONS
# =========================

def strip_accents(text):
    text = unicodedata.normalize("NFKD", text)
    return "".join(c for c in text if not unicodedata.combining(c))

def normalize_tokens(tokens):
    out = []
    for t in tokens:
        t = SPELLING_NORMALIZATION.get(t, t)

        # light plural handling
        if t.endswith("es") and len(t) > 4:
            t = t[:-2]
        elif t.endswith("s") and len(t) > 3:
            t = t[:-1]

        out.append(t)
    return out

def apply_compound_joins(tokens):
    out = []
    i = 0
    while i < len(tokens):
        if i + 1 < len(tokens) and (tokens[i], tokens[i + 1]) in COMPOUND_JOINS:
            out.append(tokens[i] + tokens[i + 1])
            i += 2
        else:
            out.append(tokens[i])
            i += 1
    return out

def normalize(text):
    text = text.lower()
    text = strip_accents(text)

    # normalize percentages
    text = re.sub(r"(\d+)\s*percent", r"\1%", text)

    # remove punctuation
    text = re.sub(r"[^a-z0-9\s%]", " ", text)

    tokens = [
        t for t in text.split()
        if t not in NOISE_WORDS
    ]

    tokens = normalize_tokens(tokens)
    tokens = apply_compound_joins(tokens)

    return " ".join(tokens)

def normalize_secondary(text):
    tokens = normalize(text).split()
    tokens = [t for t in tokens if t not in {"of", "for", "and"}]
    return " ".join(tokens)

# =========================
# LOAD DATA
# =========================

with open("deduped_ingredients.json", "r", encoding="utf-8") as f:
    ingredients = json.load(f)

# =========================
# PRIMARY GROUPING
# =========================

primary_groups = defaultdict(list)

for item in ingredients:
    key = normalize(item)
    primary_groups[key].append(item)

# =========================
# SECONDARY MERGE PASS
# =========================

secondary_groups = defaultdict(list)

for key, variants in primary_groups.items():
    if len(variants) > 1:
        secondary_groups[key].extend(variants)
    else:
        fallback = normalize_secondary(variants[0])
        secondary_groups[fallback].extend(variants)

# =========================
# FINAL DEDUPLICATION
# =========================

canonical_map = {}
deduped_list = []

for key, variants in secondary_groups.items():
    variants = sorted(set(variants))

    if len(variants) == 1:
        canonical = variants[0]
    else:
        canonical = min(variants, key=len)

    deduped_list.append(canonical)

    others = [v for v in variants if v != canonical]

    # ONLY create canonical entry if there are actual variants
    if others:
        canonical_map[canonical] = others

# =========================
# OUTPUTS
# =========================

with open("deduped_ingredients_updated.json", "w", encoding="utf-8") as f:
    json.dump(sorted(deduped_list), f, indent=2)

with open("duplicate_dictionary_updated.json", "w", encoding="utf-8") as f:
    json.dump(canonical_map, f, indent=2)
