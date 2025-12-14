from datasets import load_dataset

ds = load_dataset(
    "datahiveai/recipes-with-nutrition",
    split="train",
    streaming=True,
)

example = next(iter(ds))
print(example)
print(example.keys())
