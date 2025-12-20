import json
import time
from pathlib import Path
from typing import List, Dict
from core.llm import OllamaLLM

INPUT_FILE = Path("deduped_ingredients.json")
OUTPUT_FILE = Path("ingredients_with_price.json")

BATCH_SIZE = 10
MAX_RETRIES = 5
RETRY_BACKOFF_SECONDS = 2

llm = OllamaLLM(model="llama3.1:8b")


def load_ingredients() -> List[str]:
    with INPUT_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_existing_results() -> Dict[str, dict]:
    if OUTPUT_FILE.exists():
        with OUTPUT_FILE.open("r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_results(results: Dict[str, dict]) -> None:
    with OUTPUT_FILE.open("w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)


def build_prompt(batch: List[str]) -> str:
    items = "\n".join(f"- {i}" for i in batch)
    return f"""
You are a food pricing assistant.

For each ingredient below, estimate a realistic average retail price in USD
for a standard grocery store in the United States.

Assumptions:
- Use common package sizes (e.g. 1 lb nuts, 1 lb flour, single fruit where applicable)
- Prices should be reasonable, not extreme
- If an ingredient is typically sold by weight, assume 1 lb
- If sold individually (e.g. fruit), assume one item

Return ONLY valid JSON in the following format:
{{
  "ingredient name": {{
    "price_usd": number,
    "unit": "string"
  }}
}}

Ingredients:
{items}
""".strip()


def extract_json(text: str) -> str:
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("No valid JSON object found in LLM response")
    return text[start:end + 1]


def call_llm_with_retry(prompt: str, expected_items: List[str]) -> Dict[str, dict]:
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = llm.generate(prompt)
            cleaned = extract_json(response)
            parsed = json.loads(cleaned)

            missing = set(expected_items) - set(parsed.keys())
            if missing:
                raise ValueError(f"Missing ingredients in response: {missing}")

            return parsed
        except Exception as e:
            print(f"Attempt {attempt} failed: {e}")
            if attempt == MAX_RETRIES:
                raise
            time.sleep(RETRY_BACKOFF_SECONDS * attempt)


def main() -> None:
    all_ingredients = load_ingredients()
    results = load_existing_results()

    remaining = [i for i in all_ingredients if i not in results]

    print(f"Loaded {len(all_ingredients)} total ingredients")
    print(f"Skipping {len(all_ingredients) - len(remaining)} already priced ingredients")
    print(f"Processing {len(remaining)} ingredients")

    for i in range(0, len(remaining), BATCH_SIZE):
        batch = remaining[i:i + BATCH_SIZE]
        prompt = build_prompt(batch)

        try:
            batch_result = call_llm_with_retry(prompt, batch)
            results.update(batch_result)
            save_results(results)
            print(
                f"Successfully priced batch {i // BATCH_SIZE + 1} "
                f"({len(batch_result)} items)"
            )
        except Exception as e:
            print(f"Batch {i // BATCH_SIZE + 1} permanently failed: {e}")

    print(f"Finished. Wrote {len(results)} ingredients to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()