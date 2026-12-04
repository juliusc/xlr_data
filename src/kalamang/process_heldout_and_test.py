import argparse
import json

from pathlib import Path

def make_example(src, english):
    return {"src": src, "english": english}

def filter(examples):
    return [ex for ex in examples if "original" in ex]

def main():
    parser = argparse.ArgumentParser(description="Derive heldout and test splits from the official MTOB dataset")
    parser.add_argument("data_dir", help="Directory containing the unzipped MTOB dataset")
    parser.add_argument("output_dir", help="Output directory")
    args = parser.parse_args()

    data_dir = Path(args.data_dir)
    output_dir = Path(args.output_dir)

    test_examples = []
    for ex in filter(json.load(open(data_dir / "test_examples_ek.json"))):
        test_examples.append(make_example(ex["ground_truth"], ex["original"]))

    for ex in filter(json.load(open(data_dir / "test_examples_ke.json"))):
        test_examples.append(make_example(ex["original"], ex["ground_truth"]))

    heldout_examples = []
    for ex in filter(json.load(open(data_dir / "held_out_train_examples_ek.json"))):
        heldout_examples.append(make_example(ex["ground_truth"], ex["original"]))

    for ex in filter(json.load(open(data_dir / "held_out_train_examples_ke.json"))):
        heldout_examples.append(make_example(ex["original"], ex["ground_truth"]))

    # Split the extra train examples into heldout and test 30/70
    mtob_train_data = filter(json.load(open(data_dir / "train_examples.json")))
    split_index = int(len(mtob_train_data) * 0.3)
    for i, ex in enumerate(mtob_train_data):
        if i < split_index:
            heldout_examples.append(make_example(ex["original"], ex["translation"]))
        else:
            test_examples.append(make_example(ex["original"], ex["translation"]))

    with open(output_dir / "examples_test.jsonl", "w") as f:
        for ex in test_examples:
            f.write(json.dumps(ex) + "\n")

    with open(output_dir / "examples_heldout.jsonl", "w") as f:
        for ex in heldout_examples:
            f.write(json.dumps(ex) + "\n")


if __name__ == "__main__":
    main()

