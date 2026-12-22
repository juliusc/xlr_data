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


def remove_physical_actions(content):
    action_markers = (
        r"(?:clicking|gestures?|point(?:ing|s|ed)?|imitat\w*|depictions?|"
        r"talking|speaking|addressing|she\s+leaves|sound\s+of)"
    )
    content = re.sub(
        rf"\s*\[[^\[\]]*\b{action_markers}\b[^\[\]]*\]",
        "",
        content,
        flags=re.IGNORECASE,
    )
    content = re.sub(r"^\s*[.,;:!?]+", "", content)
    return re.sub(r"\s+", " ", content).strip()


def main():

    parser = argparse.ArgumentParser(description="Extract examples from the output of a process_tex.py call")
    parser.add_argument("input_file", help="An (intermediate) grammar book text file")
    parser.add_argument("output_file", help="Output path")
    args = parser.parse_args()

    with open(args.input_file) as f:
        text = f.read()

    examples = re.findall(r"START_EXAMPLE(.*?)END_EXAMPLE", text, flags=re.DOTALL)
    seen_sources = set()
    with open(args.output_file, "w") as f:
        for ex in examples:
            parts = ex.strip().split("\n")
            output = {"id": len(seen_sources)}
            for part in parts:
                part_type, content = part.split(": ", 1)
                if part_type == "ENGLISH":
                    content = remove_literal_meaning(content)
                    content = remove_physical_actions(content)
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

            source = output.get("src") or output.get("seg", "")
            if source in seen_sources:
                continue
            seen_sources.add(source)
            f.write(json.dumps(output, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
