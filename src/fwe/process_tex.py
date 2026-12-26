import argparse
import re
import sys
import unicodedata
from pathlib import Path


WORDLIST_START_RE = re.compile(r"\{\{\\bfseries\\itshape\s+")
UNGRAMMATICAL_LABELS = {
    "bkm:Ref459628182",
    "bkm:Ref459634108",
    "bkm:Ref74907374",
    "bkm:Ref494974356",
    "bkm:Ref72242545",
    "bkm:Ref99965996",
    "bkm:Ref99966234",
    "bkm:Ref451515804",
    "bkm:Ref71287631",
    "bkm:Ref492375627",
    "bkm:Ref491353170",
    "bkm:Ref491352363",
    "bkm:Ref74910063",
    "bkm:Ref490752431",
    "bkm:Ref99109710",
}


def remove_tag(line, tag):
    """Delete a LaTeX tag including its contents."""
    pattern = r"\\" + tag + r"\{(.*?)\}"
    return re.sub(pattern, "", line, flags=re.DOTALL)


def strip_comments(text):
    output_lines = []
    for line in text.splitlines(keepends=True):
        for index, character in enumerate(line):
            if character != "%":
                continue
            backslashes = 0
            cursor = index - 1
            while cursor >= 0 and line[cursor] == "\\":
                backslashes += 1
                cursor -= 1
            if backslashes % 2 == 0:
                ending = "\n" if line.endswith("\n") else ""
                line = line[:index] + ending
                break
        output_lines.append(line)
    return "".join(output_lines)


def iterate_examples(text):
    ea_groups = re.findall(r"\\ea.*?\\z", text, flags=re.DOTALL)
    for ea_group in ea_groups:
        num_ea = len(re.findall(r"\\ea\b", ea_group))
        if num_ea == 1:
            yield re.search(r"\\ea(.*?)\\z", ea_group, flags=re.DOTALL).group(1)
        elif num_ea == 2:
            for ex in re.findall(r"\\ex(.*?)(?=\\ex|\\z)", ea_group, flags=re.DOTALL):
                yield ex


def iterate_heldout_examples(text):
    for block in text.split("\n\n"):
        yield block


def is_ungrammatical(example):
    if any(f"\\label{{{label}}}" in example for label in UNGRAMMATICAL_LABELS):
        return True
    # These two ungrammatical subexamples share a label with a valid contrast.
    return bool(re.search(r"^\s*\*(?:rûwò|rùsíꜝh)", example, flags=re.MULTILINE))


def remove_ungrammatical_examples(text):
    def remove_group(match):
        group = match.group(0)
        num_ea = len(re.findall(r"\\ea\b", group))
        if num_ea == 1:
            example = re.search(r"\\ea(.*?)\\z", group, flags=re.DOTALL).group(1)
            return "\nREDACTED\n" if is_ungrammatical(example) else group
        if num_ea == 2:
            return re.sub(
                r"\\ex(.*?)(?=\\ex|\\z)",
                lambda match: "REDACTED" if is_ungrammatical(match.group(1)) else match.group(0),
                group,
                flags=re.DOTALL,
            )
        return group

    return re.sub(r"\\ea.*?\\z", remove_group, text, flags=re.DOTALL)


def format_example(example):
    if "\\glt" not in example or is_ungrammatical(example):
        return None

    example = re.sub("\n", " ", example, flags=re.DOTALL)
    split = [s.strip() for s in example.split("\\\\")]
    if len(split) == 5:
        if "\\glt" in split[4]:
            annotation = re.sub(r"[{}]", "", split[3]).strip()
            if re.fullmatch(r"(?:\[[^\]]+\]\s*)+", annotation):
                del split[3]
            else:
                split = split[1:]
        elif "\\glt" in split[3]:
            split = split[:-1]
    if not split or "\\glt" not in split[-1]:
        return None

    rows = split[:-1]
    surface = None
    segmentation = None
    gloss = None
    if len(rows) == 1:
        if re.search(r"\\gll(?!l)", rows[0]):
            segmentation = rows[0]
        else:
            surface = rows[0]
    elif len(rows) == 2:
        if re.search(r"\\glll(?![A-Za-z])", rows[0]):
            surface, segmentation = rows
        elif re.search(r"\\gll(?!l)", rows[0]):
            segmentation, gloss = rows
        else:
            surface, gloss = rows
    elif rows:
        if re.search(r"\\gll(?!l)", rows[0]):
            segmentation = rows[0]
            gloss = rows[1]
            if len(rows) == 4:
                segmentation = " ".join(rows[0::2])
                gloss = " ".join(rows[1::2])
        else:
            surface = rows[0]
            segmentation = rows[-2]
            gloss = rows[-1]

    english = re.sub(r"^.*?\\glt(?![A-Za-z])\s*", "", split[-1], flags=re.DOTALL)
    english = re.split(
        r"\\(?:chapter|z|ea|ex|section|subsection|newpage|clearpage|largerpage)(?![A-Za-z])",
        english,
        maxsplit=1,
    )[0]
    english = re.sub(r"\(.*?\)", "", english)
    english = re.sub(r"\\(?:big|med|small)skip(?![A-Za-z])", "", english)
    english = re.sub(r"\\tab(?![A-Za-z])", " ", english)
    english = re.sub(r"\s+([.,!?;:])", r"\1", english).strip()
    if english.startswith("‘"):
        english = re.sub(r"’\s*$", "", english[1:]).strip()
    english = re.sub(r"’\s+‘", "; ", english)
    english = re.sub(r"’\s*/\s*‘", "; ", english)
    english = re.sub(r"’\s+(?=\*)", "; ", english)
    english = re.sub(r"\s+", " ", english).strip()
    if not english:
        return None

    parts = ["START_EXAMPLE"]
    if segmentation:
        # One source example has the typo "gll\ " instead of "\gll".
        segmentation = re.sub(r"^gll\\?\s+", "", segmentation)
    if surface:
        parts.append(f"SURFACE: {surface}")
    if segmentation:
        parts.append(f"SEGMENTED: {segmentation}")
    if gloss:
        parts.append(f"GLOSS: {gloss}")
    parts.append(f"ENGLISH: {english}")
    parts.append("END_EXAMPLE")
    return "\n" + "\n".join(parts) + "\n"


def filter_and_format_examples(examples):
    for example in examples:
        formatted = format_example(example)
        if formatted:
            yield formatted


def normalize_source(source):
    source = re.sub(r"\\[A-Za-z]+", "", source)
    source = re.sub(r"[\[\]{}$]", "", source)
    source = unicodedata.normalize("NFC", source).casefold()
    return re.sub(r"[\s\.,!?;:\'\"“”‘’`]+", "", source)


def formatted_source(formatted):
    match = re.search(r"^(?:SURFACE|SEGMENTED): (.*)$", formatted, flags=re.MULTILINE)
    return normalize_source(match.group(1)) if match else ""


def get_appendix_sources(paths):
    sources = set()
    for path in paths:
        text = "\n".join(line.strip() for line in path.read_text(encoding="utf-8").splitlines())
        text = common_clean(text)
        for formatted in filter_and_format_examples(iterate_heldout_examples(text)):
            source = formatted_source(formatted)
            if source:
                sources.add(source)
    return sources


def redact_overlapping_examples(text, sources):
    def overlaps(example):
        formatted = format_example(example)
        return formatted and formatted_source(formatted) in sources

    def redact_group(match):
        group = match.group(0)
        num_ea = len(re.findall(r"\\ea\b", group))
        if num_ea == 1:
            example = re.search(r"\\ea(.*?)\\z", group, flags=re.DOTALL).group(1)
            return "\nREDACTED\n" if overlaps(example) else group
        if num_ea == 2:
            return re.sub(
                r"\\ex(.*?)(?=\\ex|\\z)",
                lambda match: "REDACTED" if overlaps(match.group(1)) else match.group(0),
                group,
                flags=re.DOTALL,
            )
        return group

    return re.sub(r"\\ea.*?\\z", redact_group, text, flags=re.DOTALL)


def common_clean(text):
    text = remove_tag(text, "is")
    text = remove_tag(text, "hypertarget")
    text = remove_tag(text, "label")
    text = remove_tag(text, "addbibresource")
    text = remove_tag(text, "proofreader")
    text = remove_tag(text, "lstset")
    text = remove_tag(text, "BackBody")
    text = remove_tag(text, "hyphenation")
    text = re.sub(r"\\largerpage(?:\[[^\]]*\])?", "", text)
    text = re.sub(r"\\textsc\{(.*?)\}", lambda m: m.group(1).upper(), text)
    text = re.sub(r"\\_", "_", text)
    text = re.sub(r"\[\w* \d\d\d\]", "", text)
    return re.sub(r"\(\wF.*?\)", "", text)


def plain_wordlist_text(text):
    text = re.sub(r"\\\\", " ", text)
    text = re.sub(r"\\'\{\}\s*", "ʹ", text)
    text = re.sub(r"\\textasciitilde(?![A-Za-z])", "∼", text)
    text = re.sub(r"\\text(?:super|sub)script\{([^{}]*)\}", r"\1", text)
    text = re.sub(r"\\[A-Za-z]+", "", text)
    text = re.sub(
        r"\\(?:--|[-_])",
        lambda match: {"\\--": "-", "\\-": "-", "\\_": "_"}[match.group(0)],
        text,
    )
    text = re.sub(r"[{}]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def get_wordlist(text):
    segments = []
    starts = list(WORDLIST_START_RE.finditer(text))
    for i, start in enumerate(starts):
        end = starts[i + 1].start() if i + 1 < len(starts) else len(text)
        entry = text[start.end():end]
        row_end = entry.rfind(r"\\")
        if row_end == -1:
            continue
        parts = re.split(r"\\relax", entry[:row_end])
        if len(parts) < 3:
            continue
        fwe = plain_wordlist_text(re.sub(r"\}\}\s*$", "", parts[0]))
        pos = plain_wordlist_text(parts[1])
        english = plain_wordlist_text(parts[2])
        if fwe and pos and english:
            segments.append(f"\nG-E\nFWE: {fwe}\nPOS: {pos}\nENGLISH: {english}\nEND G-E")
    return "\n".join(segments)


def main():
    parser = argparse.ArgumentParser(description="Convert Fwe LaTeX source for the dataset pipeline.")
    parser.add_argument("mode", choices=("grammar", "examples", "heldout", "wordlist"))
    parser.add_argument(
        "--appendix-tex",
        type=Path,
        nargs="+",
        help="appendix .tex files whose sources must be removed from training data",
    )
    args = parser.parse_args()

    lines = []
    for line in sys.stdin:
        lines.append(line.strip())
    text = "\n".join(lines)

    if args.mode == "wordlist":
        print(get_wordlist(strip_comments(text)))
        return

    if args.mode == "examples":
        text = remove_ungrammatical_examples(text)
    text = common_clean(text)
    if args.appendix_tex and args.mode in {"grammar", "examples"}:
        text = redact_overlapping_examples(text, get_appendix_sources(args.appendix_tex))

    if args.mode == "grammar":
        print(text)
    elif args.mode == "examples":
        for example in filter_and_format_examples(iterate_examples(text)):
            print(example)
    elif args.mode == "heldout":
        for example in filter_and_format_examples(iterate_heldout_examples(text)):
            print(example)


if __name__ == "__main__":
    main()
