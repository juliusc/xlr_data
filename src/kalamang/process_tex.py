import argparse
import json
import random
import re
import sys


def remove_tag(line, tag):
    """Delete a latex tag including its contents."""
    result = re.sub(r"\\" + tag + r"\{(.*?)\}", "", line, flags=re.DOTALL)
    result = re.sub(r"\\" + tag, "", result, flags=re.DOTALL)
    return result


def get_surface(segmentation):
    return re.sub("[-=_∼ˈ*]", "", segmentation)


def format_example_lines(segmentation, gloss, english, surface=None, keep_pct_examples=1.0):
    if random.random() > keep_pct_examples:
        return "REDACTED"

    # Remove quotes around English sentences
    english = re.sub(r"``(.*?)''", lambda m: m.group(1), english)
    # This may fail if there are plural possessives, but it's
    # not worth the effort to be smarter since this is ingested by LLMs.
    english = re.sub(r"`(.*?)'(?=\s|}|$)", lambda m: m.group(1), english)
    # Some are missing the close quote
    english = re.sub(r"`", "", english)

    if surface:
        return f"\nSTART_EXAMPLE\nSURFACE: {surface}\nSEGMENTATION: {segmentation}\nGLOSS: {gloss}\nENGLISH: {english}\nEND_EXAMPLE\n"
    else:
        return f"\nSTART_EXAMPLE\nSEGMENTATION: {segmentation}\nGLOSS: {gloss}\nENGLISH: {english}\nEND_EXAMPLE\n"


def make_sub_gll(keep_pct_examples):

    def fn(m):
        text = m.group(0)
        text = re.sub(r"\s+", " ", text)

        split = text.split("\\\\")
        if text.startswith("\\glll"):
            return format_example_lines(split[1], split[2], split[3], surface=split[0], keep_pct_examples=keep_pct_examples)
        else:
            # One example at line 11575 is broken and missing the English translation. Ignore it
            if len(split) != 3:
                return text
            else:
                return format_example_lines(split[0], split[1], split[2], keep_pct_examples=keep_pct_examples)

    return fn


def common_clean(text):
    """Special handling of tags which detex handles incorrectly.

    This includes: 
    1) commands with args that should be deleted rather than kept
    2) special defined commands for gloss symbols
    3) textsc tags which should be upper-cased
    """
    text = remove_tag(text, "is")
    text = remove_tag(text, "label")
    text = remove_tag(text, "textcolor")
    # These occur as markers in the segmentation.
    # Simplify things by removing them, although this choice can be questioned. 
    text = remove_tag(text, "textsubscript")

    text = re.sub(r"\\jambox\*\s*\{\\href\{.*?\}\{.*?\}\}", "", text)
    text = remove_tag(text, r"jambox\*")

    # Gloss commands
    text = re.sub(r"\{\\glkin\}", "VOL", text)
    text = re.sub(r"\{\\glme\}", "TOP", text)
    text = re.sub(r"\{\\glhe\}", "IAM", text)
    text = re.sub(r"\{\\glteba\}", "PROG", text)
    text = re.sub(r"\{\\glte\}", "NFIN", text)
    text = re.sub(r"\{\\glta\}", "NFIN", text)
    text = re.sub(r"\{\\glra\}", "RA", text)
    text = re.sub(r"\{\\glse\}", "IAM", text)
    text = re.sub(r"\{\\glet\}", "IRR", text)
    text = re.sub(r"\{\\glkinp\}", "POSS", text)
    text = re.sub(r"\{\\gli\}", "PLNK", text)
    text = re.sub(r"\{\\glnn\}", "N", text)
    text = re.sub(r"\{\\glp\}", "DISTR", text)
    text = re.sub(r"\{\\glmambon\}", "EXIST", text)
    text = re.sub(r"\{\\glopa\}", "ANA", text)
    text = re.sub(r"\{\\gltt\}", "T", text)
    text = re.sub(r"\{\\glba\}", "FOC", text)
    text = re.sub(r"\{\\glcond\}", "COND", text)
    text = re.sub(r"\{\\glten\}", "TEN", text)

    text = re.sub(r"\\textsc\{(.*?)\}", lambda m: m.group(1).upper(), text)
    return text



def main():
    random.seed(0)

    parser = argparse.ArgumentParser(description="Translate sentences using vLLM")
    parser.add_argument("tex_file", help=".tex file containing the full Kalamang grammar book.")
    parser.add_argument("--keep_pct_examples", type=float, default=1.0, help="Percentage of parallel examples to random keep")
    args = parser.parse_args()

    text = open(args.tex_file).read()

    # Fix specific bugs in the book latex
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if "Searching for pigs" in line:
            lines[i] = "\\glt " + line

    text = "\n".join(lines)

    text = re.sub(r"\\gll(?:l)?.*?\\glt\s.*?(?:\\ex|\n)", make_sub_gll(args.keep_pct_examples), text, flags=re.DOTALL)
    text = re.sub(r"\\_", "_", text)

    text = common_clean(text)
    print(text)

if __name__ == "__main__":
    main()

