
import re

import json

import sys, io

lines = []

def replace_separator(s):
    return "; ".join(s.split(", "))

for line in io.TextIOWrapper(sys.stdin.buffer, encoding='utf-8', errors='replace'):
    lines.append(line.strip())

text = "\n".join(lines)

data = {"me": {}, "em": {}}
for ex in re.findall(r"M-E\nMOLOKO:([^\n]*?)\nPOS:([^\n]*?)\nENGLISH:([^\n]*?)\n", text, flags=re.DOTALL):
    data["me"][ex[0]] = [ex[1], replace_separator(ex[2])]
for ex in re.findall(r"E-M\nENGLISH:([^\n]*?)\nMOLOKO:([^\n]*?)\n", text, flags=re.DOTALL):
    data["em"][ex[0]] = replace_separator(ex[1])

print(json.dumps(data, ensure_ascii=False, indent=4))
