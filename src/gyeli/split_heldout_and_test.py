import argparse
import json
from pathlib import Path


def make_example(ex_id, src, english):
    return {"id": ex_id, "src": src, "eng": english}


def get_source(ex):
    return ex.get("src") or ex["seg"]


def write_examples(path, examples):
    with open(path, "w", encoding="utf-8") as f:
        for i, ex in enumerate(examples):
            new_ex = make_example(i, get_source(ex), ex["eng"])
            f.write(json.dumps(new_ex, ensure_ascii=False) + "\n")


def main():
    parser = argparse.ArgumentParser(description="Split the appendix texts into heldout and test sets")
    parser.add_argument("input_path", help="JSONL file containing the appendix examples")
    parser.add_argument("output_dir", help="Output directory")
    args = parser.parse_args()

    with open(args.input_path, encoding="utf-8") as f:
        examples = [json.loads(line) for line in f]

    nzambi_start = [i for i, ex in enumerate(examples) if get_source(ex) == "jíyɔ̀"]
    conversation_start = [i for i, ex in enumerate(examples) if get_source(ex) == "mɛ́ wúmbɛ́ lɛ́ɛ̀ nà bɔ̂"]
    if len(nzambi_start) != 1 or len(conversation_start) != 1:
        raise ValueError("Could not identify the Nzambi and Conversation boundaries")
    nzambi_start = nzambi_start[0]
    conversation_start = conversation_start[0]
    if not nzambi_start < conversation_start:
        raise ValueError("Appendix texts are in an unexpected order")

    heldout = examples[nzambi_start:conversation_start]
    test = examples[:nzambi_start] + examples[conversation_start:]

    output_dir = Path(args.output_dir)
    write_examples(output_dir / "examples_heldout.jsonl", heldout)
    write_examples(output_dir / "examples_test.jsonl", test)


if __name__ == "__main__":
    main()
