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
    parser = argparse.ArgumentParser(description="Split the Fwe appendix examples into heldout and test sets")
    parser.add_argument("input_path", help="JSONL file containing Appendices A and B")
    parser.add_argument("output_dir", help="Output directory")
    args = parser.parse_args()

    with open(args.input_path, encoding="utf-8") as f:
        examples = [json.loads(line) for line in f]

    phrases_start = [i for i, ex in enumerate(examples) if get_source(ex) == "mbùtí mwàbûːkì"]
    if len(phrases_start) != 1:
        raise ValueError("Could not identify the start of Appendix B")
    phrases_start = phrases_start[0]

    # Keep the validated Appendix A heldout set whole and use Appendix B for test.
    heldout = examples[:phrases_start]
    test = examples[phrases_start:]

    output_dir = Path(args.output_dir)
    write_examples(output_dir / "examples_heldout.jsonl", heldout)
    write_examples(output_dir / "examples_test.jsonl", test)


if __name__ == "__main__":
    main()
