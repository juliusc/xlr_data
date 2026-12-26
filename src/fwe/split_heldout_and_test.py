import argparse
import json
from pathlib import Path


def get_source(ex):
    return ex.get("src") or ex["seg"]


def write_examples(path, examples):
    with open(path, "w", encoding="utf-8") as f:
        for i, ex in enumerate(examples):
            new_ex = {"id": i, "src": get_source(ex), "eng": ex["eng"]}
            f.write(json.dumps(new_ex, ensure_ascii=False) + "\n")


def main():
    parser = argparse.ArgumentParser(description="Split the Fwe Appendix A examples into heldout and test sets")
    parser.add_argument("input_path", help="JSONL file containing the Appendix A examples")
    parser.add_argument("output_dir", help="Output directory")
    args = parser.parse_args()

    with open(args.input_path, encoding="utf-8") as f:
        examples = [json.loads(line) for line in f]

    # Appendix A is used for both splits: the first 70% form the test set
    # and the remaining 30% the heldout set.
    test_end = int(0.7 * len(examples))
    test = examples[:test_end]
    heldout = examples[test_end:]

    output_dir = Path(args.output_dir)
    write_examples(output_dir / "examples_test.jsonl", test)
    write_examples(output_dir / "examples_heldout.jsonl", heldout)


if __name__ == "__main__":
    main()
