#!/usr/bin/env python3
import json
import sys
import os

from pathlib import Path

work_dir = Path(sys.argv[1])

me_heldout_examples = []
em_heldout_examples = []
me_test_examples = []
em_test_examples = []

test_mode = False

for row in open(work_dir / "test_examples.jsonl"):
    row = json.loads(row)
    if row["src"] == "Bamba bamba!":
        test_mode = True

    me_example = {"original": row["src"], "ground_truth": row["eng"]}
    em_example = {"original": row["eng"], "ground_truth": row["src"]}
    if test_mode:
        me_test_examples.append(me_example)
        em_test_examples.append(em_example)
    else:
        me_heldout_examples.append(me_example)
        em_heldout_examples.append(em_example)


with open(work_dir / "heldout_examples_me.json", "w", encoding="utf-8") as f:
    json.dump(me_heldout_examples, f, ensure_ascii=False, indent=4)

with open(work_dir / "heldout_examples_em.json", "w", encoding="utf-8") as f:
    json.dump(em_heldout_examples, f, ensure_ascii=False, indent=4)

with open(work_dir / "test_examples_me.json", "w", encoding="utf-8") as f:
    json.dump(me_test_examples, f, ensure_ascii=False, indent=4)

with open(work_dir / "test_examples_em.json", "w", encoding="utf-8") as f:
    json.dump(em_test_examples, f, ensure_ascii=False, indent=4)


import argparse
import json
from pathlib import Path


def make_example(src, english):
    return {"id": None, "src": src, "eng": english}


def add_ids(examples):
    for i, ex in enumerate(examples):
        ex["id"] = i


def filter(examples):
    return [ex for ex in examples if "original" in ex]


def main():
    parser = argparse.ArgumentParser(description="Derive heldout and test splits from chapter 1")
    parser.add_argument("input_path", help="Path to input .tex file")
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

    add_ids(heldout_examples)
    add_ids(test_examples)

    with open(output_dir / "examples_test.jsonl", "w") as f:
        for ex in test_examples:
            f.write(json.dumps(ex) + "\n")

    with open(output_dir / "examples_heldout.jsonl", "w") as f:
        for ex in heldout_examples:
            f.write(json.dumps(ex) + "\n")


if __name__ == "__main__":
    main()
