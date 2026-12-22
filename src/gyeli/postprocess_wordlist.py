import io
import json
import re
import sys


def replace_separator(s):
    return "; ".join(s.split(", "))


def merge_values(old, new):
    values = old.split("; ") if old else []
    for value in new.split("; "):
        value = value.strip()
        if value and value not in values:
            values.append(value)
    return "; ".join(values)


lines = []
for line in io.TextIOWrapper(sys.stdin.buffer, encoding="utf-8", errors="replace"):
    lines.append(line.strip())

text = "\n".join(lines)
data = {"ge": {}, "eg": {}}
entries = re.findall(
    r"G-E\nGYELI:\s*([^\n]*?)\s*\nPOS:\s*([^\n]*?)\s*\nENGLISH:\s*([^\n]*?)\s*\nEND G-E",
    text,
)

for gyeli, pos, english in entries:
    english = replace_separator(english)
    if gyeli in data["ge"]:
        old_pos, old_english = data["ge"][gyeli]
        pos = merge_values(old_pos, pos)
        english = merge_values(old_english, english)
    data["ge"][gyeli] = [pos, english]

    for english_gloss in english.split("; "):
        english_gloss = english_gloss.strip()
        if english_gloss:
            data["eg"][english_gloss] = merge_values(data["eg"].get(english_gloss, ""), gyeli)

print(json.dumps(data, ensure_ascii=False, indent=4))
