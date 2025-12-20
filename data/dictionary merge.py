import json


def sort_canonical_dictionary(input_path, output_path):
    with open(input_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Sort variant lists
    for key in data:
        if isinstance(data[key], list):
            data[key] = sorted(data[key])

    # Sort canonical keys
    sorted_data = dict(sorted(data.items(), key=lambda item: item[0]))

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(sorted_data, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    sort_canonical_dictionary(
        input_path="duplicate_dictionary.json",
        output_path="duplicate_dictionary_sorted.json"
    )
