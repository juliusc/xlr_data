import argparse
import json
import re
import sys


def main():
    lines = [line for line in sys.stdin]
    text = "".join(lines)

    output = {"me": {}, "em": {}}
    for ex in re.findall(r"START EM\nENGLISH: (.*?)\nMOLOKO: (.*?)\nEND EM", text, flags=re.DOTALL):
        output["em"][ex[0]] = ex[1]

    for ex in re.findall(r"START ME\nMOLOKO: (.*?)\nPOS: (.*?)\nENGLISH: (.*?)\nEND ME", text, flags=re.DOTALL):
        output["me"][ex[0]] = [ex[1], ex[2]]

    print(json.dumps(output, indent=4))


if __name__ == "__main__":
    main()
