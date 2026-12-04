import argparse
import json
import re
import sys


def main():

    parser = argparse.ArgumentParser(description="Extract examples from the output of a process_tex.py call")
    parser.add_argument("input_file", help="An (intermediate) grammar book text file")
    parser.add_argument("output_file", help="Output path")
    args = parser.parse_args()

    text = open(args.input_file).read()

    examples = re.findall(r"START_EXAMPLE(.*?)END_EXAMPLE", text, flags=re.DOTALL)
    with open(args.output_file, "w") as f:
        for ex in examples:
            parts = ex.strip().split("\n")
            output = {}
            for part in parts:
                part_type, content = part.split(": ", 1)
                content = re.sub(r"[\[\]]", "", content)
                if part_type == "SURFACE":
                    output["src"] = content
                elif part_type == "SEGMENTATION":
                    output["seg"] = content
                elif part_type == "GLOSS":
                    output["gloss"] = content
                elif part_type == "ENGLISH":
                    output["english"] = content
                else:
                    raise ValueError

            f.write(json.dumps(output, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()




