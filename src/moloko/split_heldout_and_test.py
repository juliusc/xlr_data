import argparse
import json
from pathlib import Path


def make_example(ex_id, src, english):
    return {"id": ex_id, "src": src, "eng": english}


def main():
    parser = argparse.ArgumentParser(description="Derive heldout and test splits from chapter 1")
    parser.add_argument("input_path", help="Path to input .tex file")
    parser.add_argument("output_dir", help="Output directory")
    args = parser.parse_args()

    output_dir = Path(args.output_dir)

    examples = []
    with open(args.input_path) as f:
        for line in f:
            examples.append(json.loads(line))

    for i, ex in enumerate(examples):
        if "Good, well, good, it is like this" in ex["eng"]:
            split_index = i

    with open(output_dir / "examples_test.jsonl", "w") as f:
        for i, ex in enumerate(examples[:split_index]):
            new_ex = make_example(i, ex["src"], ex["eng"])
            f.write(json.dumps(new_ex) + "\n")

    with open(output_dir / "examples_heldout.jsonl", "w") as f:
        for i, ex in enumerate(examples[split_index:]):
            new_ex = make_example(i, ex["src"], ex["eng"])
            f.write(json.dumps(new_ex) + "\n")


if __name__ == "__main__":
    main()
