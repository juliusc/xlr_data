This repo contains the complete set of instructions for generating datasets for extremely low-resource machine translation experiments. It was initially created for use in [PAPER].

The dataset is extracted from open-access grammar books published by Language Science Press. It creates a plain-text grammar book for ingestion by an LLM as well as JSON-formatted parallel examples contained in the book, divided sensibly into training, heldout, and test splits.

To run, execute `run.sh` while at the repo's base folder, e.g. `bash kalamang/run.sh`.

Outputs are found in `outputs/`. In it will contain a grammar book file `grammar.txt`, which contains the grammar book text along with inline examples. Parallel examples are extracted to `examples_train.jsonl`, `examples_heldout.jsonl`, `examples_test.jsonl`. A dictionary is given in `wordlist.json`.

This repo only processes the grammar books found in their respective GitHub repos and does not directly contain any data so as to minimize further data contamination.

Submissions to expand this dataset are welcome!