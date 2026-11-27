
import re

import json

import sys, io

lines = []

for line in io.TextIOWrapper(sys.stdin.buffer, encoding='utf-8', errors='replace'):
    lines.append(line.strip())

text = "\n".join(lines)

examples = re.findall(r"SURFACE FORM:([^\n]*?)\nSEGMENTATION:([^\n]*?)\nGLOSS:([^\n]*?)\nENGLISH:([^\n]*?)\n", text)
for ex in examples:
    ex = list(ex)
    for i in range(len(ex)):
        ex[i] = re.sub(r"\s+", " ", ex[i]).strip()
        ex[i] = re.sub(r"[\[\]]", " ", ex[i]).strip()
        ex[i] = " ".join(ex[i].split())
    ex[3] = re.sub(r"\(.*?\)", "", ex[i]).strip()
    # Handle surrounding quotes. There's some inconsistent formatting to be handled
    ex[3] = re.sub(r"‘(.*?)’", lambda x: x.group(1), ex[i]).strip()
    ex[3] = re.sub(r"“(.*?)”", lambda x: x.group(1), ex[i]).strip()
    ex[3] = re.sub(r"^['‘“]", "", ex[i]).strip()
    ex[3] = re.sub(r"['’“]$", "", ex[i]).strip()
    ex[3] = re.sub(r" / .*", "", ex[i]).strip()
    ex[3] = " ".join(ex[i].split())

    js = {
        "src": ex[0],
        "segmentation": ex[1],
        "gloss": ex[2],
        "eng": ex[3]
    }
    print(json.dumps(js, ensure_ascii=False))
