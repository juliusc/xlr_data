
import re

import sys, io

lines = []

for line in io.TextIOWrapper(sys.stdin.buffer, encoding='utf-8', errors='replace'):
    lines.append(line.strip())

text = "\n".join(lines)
text = re.sub(r"\n+", "\n", text)
text = re.sub(r" +", " ", text)
print(text)
