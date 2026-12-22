import argparse
import json
import re


def remove_literal_meaning(content):
    content = re.sub(r"\s*\[lit\.[^\]]*\]", "", content, flags=re.IGNORECASE)
    # Drop the whole parenthetical note, including any nonliteral commentary.
    content = re.sub(r"\s*\([^()]*\blit\.[^()]*\)", "", content, flags=re.IGNORECASE)
    # One Moloko source entry has an unclosed literal-meaning parenthesis.
    content = re.sub(r"\s*\(lit\.[^)]*$", "", content, flags=re.IGNORECASE)
    return content


def main():

    parser = argparse.ArgumentParser(description="Extract examples from the output of a process_tex.py call")
    parser.add_argument("input_file", help="An (intermediate) grammar book text file")
    parser.add_argument("output_file", help="Output path")
    args = parser.parse_args()

    with open(args.input_file) as f:
        text = f.read()

    examples = re.findall(r"START_EXAMPLE(.*?)END_EXAMPLE", text, flags=re.DOTALL)
    ex_id = 0
    with open(args.output_file, "w") as f:
        for ex in examples:
            parts = ex.strip().split("\n")
            output = {"id": ex_id}
            for part in parts:
                part_type, content = part.split(": ", 1)
                if part_type == "ENGLISH":
                    content = remove_literal_meaning(content)
                content = re.sub(r"[\[\]]", "", content)
                if part_type == "SURFACE":
                    output["src"] = content
                elif part_type == "SEGMENTED":
                    output["seg"] = content
                elif part_type == "GLOSS":
                    output["gloss"] = content
                elif part_type == "ENGLISH":
                    output["eng"] = content
                else:
                    raise ValueError
            ex_id += 1

            f.write(json.dumps(output, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
