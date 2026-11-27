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

    me_example = {
        "original": row["src"],
        "ground_truth": row["eng"]
    }
    em_example = {
        "original": row["eng"],
        "ground_truth": row["src"]
    }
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
