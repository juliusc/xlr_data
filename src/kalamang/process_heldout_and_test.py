import argparse
import json
from pathlib import Path


def make_example(src, english):
    return {"id": None, "src": src, "eng": english}


def add_ids(examples):
    for i, ex in enumerate(examples):
        ex["id"] = i


def usable_examples(examples):
    return [ex for ex in examples if "original" in ex]


def load_examples(data_dir, filename):
    with open(data_dir / filename, encoding="utf-8") as f:
        return usable_examples(json.load(f))


def main():
    parser = argparse.ArgumentParser(description="Derive heldout and test splits from the official MTOB dataset")
    parser.add_argument("data_dir", help="Directory containing the unzipped MTOB splits")
    parser.add_argument("output_dir", help="Output directory")
    args = parser.parse_args()

    data_dir = Path(args.data_dir)
    output_dir = Path(args.output_dir)

    test_examples = []
    for ex in load_examples(data_dir, "test_examples_ek.json"):
        # In the English -> Kalamang MTOB files, original is English and
        # ground_truth is Kalamang. Keep Kalamang on the source side.
        test_examples.append(make_example(ex["ground_truth"], ex["original"]))

    for ex in load_examples(data_dir, "test_examples_ke.json"):
        test_examples.append(make_example(ex["original"], ex["ground_truth"]))

    heldout_examples = []
    for ex in load_examples(data_dir, "held_out_train_examples_ek.json"):
        heldout_examples.append(make_example(ex["ground_truth"], ex["original"]))

    for ex in load_examples(data_dir, "held_out_train_examples_ke.json"):
        heldout_examples.append(make_example(ex["original"], ex["ground_truth"]))

    # Split the extra train examples into heldout and test 30/70. MTOB train
    # examples are stored with English as original and Kalamang as translation.
    mtob_train_data = load_examples(data_dir, "train_examples.json")
    split_index = int(len(mtob_train_data) * 0.3)
    for i, ex in enumerate(mtob_train_data):
        if i < split_index:
            heldout_examples.append(make_example(ex["translation"], ex["original"]))
        else:
            test_examples.append(make_example(ex["translation"], ex["original"]))

    add_ids(heldout_examples)
    add_ids(test_examples)

    with open(output_dir / "examples_test.jsonl", "w", encoding="utf-8") as f:
        for ex in test_examples:
            f.write(json.dumps(ex, ensure_ascii=False) + "\n")

    with open(output_dir / "examples_heldout.jsonl", "w", encoding="utf-8") as f:
        for ex in heldout_examples:
            f.write(json.dumps(ex, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
