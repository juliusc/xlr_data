import argparse
import random
import re
import unicodedata
from pathlib import Path


# Gyeli defines these glossing abbreviations in localcommands.tex. Most expand
# to the upper-case command name; the exceptions are listed separately below.
GLOSS_COMMANDS = (
    "ADJ",
    "ADV",
    "AGR",
    "ANA",
    "AND",
    "AP",
    "APPL",
    "ASP",
    "ATT",
    "AUTOCAUS",
    "AUX",
    "BEN",
    "CAUSA",
    "CAUS",
    "COMPL",
    "COMP",
    "COM",
    "COND",
    "CONJ",
    "CONTR",
    "COP",
    "DEM",
    "DIST",
    "EXCL",
    "EXP",
    "EXT",
    "FOC",
    "FUT",
    "GEN",
    "HAB",
    "HTS",
    "ID",
    "IDEO",
    "IMP",
    "INCH",
    "INF",
    "INSTR",
    "IRR",
    "ISO",
    "LINK",
    "LOC",
    "LO",
    "MOD",
    "MPL",
    "NEG",
    "NOM",
    "N",
    "NP",
    "NC",
    "NCA",
    "NSBJ",
    "NUM",
    "OBJ",
    "OBL",
    "PASS",
    "PL",
    "PN",
    "POSS",
    "pOS",
    "PRED",
    "PREP",
    "PRS",
    "PRES",
    "PRF",
    "PRIOR",
    "PROG",
    "PROSP",
    "PRO",
    "PROX",
    "PST",
    "Q",
    "QI",
    "QUANT",
    "R",
    "RD",
    "RECIP",
    "REL",
    "RETRO",
    "RS",
    "SBJ",
    "SBJV",
    "SCOP",
    "SEQU",
    "SG",
    "SIM",
    "STAMP",
    "SUB",
    "SUBORD",
    "TM",
    "TOP",
    "V",
    "VOC",
)
GLOSS_OVERRIDES = {"CAUSA": "CAUSAPP", "pOS": "POS", "PRES": "PRS"}
GLOSS_RE = re.compile(
    r"\\("
    + "|".join(re.escape(command) for command in sorted(GLOSS_COMMANDS, key=len, reverse=True))
    + r")(?![A-Za-z])"
)

# A Gyeli example has two rows introduced by \gll (segmented and gloss), or
# three rows introduced by \glll (surface, segmented, and gloss). Both forms
# use either \trans or \glt for the English free translation.
EXAMPLE_RE = re.compile(
    r"\\gll(?P<three>l)?(?![A-Za-z])\s*"
    r"(?P<rows>(?:(?!\\glll?(?![A-Za-z])|\\(?:trans|glt)(?![A-Za-z])).)*?)"
    r"\\(?:trans|glt)(?![A-Za-z])[ \t]*(?P<english>[^\n]*)",
    flags=re.DOTALL,
)


def remove_tag(text, tag):
    """Delete a LaTeX command and its braced argument, including nested braces."""
    command_re = re.compile(r"\\" + re.escape(tag) + r"(?![A-Za-z])")
    result = []
    position = 0

    while match := command_re.search(text, position):
        result.append(text[position : match.start()])
        cursor = match.end()
        while cursor < len(text) and text[cursor].isspace():
            cursor += 1

        if cursor >= len(text) or text[cursor] != "{":
            position = match.end()
            continue

        depth = 0
        while cursor < len(text):
            if text[cursor] == "{" and (cursor == 0 or text[cursor - 1] != "\\"):
                depth += 1
            elif text[cursor] == "}" and (cursor == 0 or text[cursor - 1] != "\\"):
                depth -= 1
                if depth == 0:
                    cursor += 1
                    break
            cursor += 1
        position = cursor

    result.append(text[position:])
    return "".join(result)


def strip_comments(text):
    """Remove TeX comments without treating escaped percent signs as comments."""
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


def clean_english(english):
    """Remove the TeX quotes surrounding a free translation."""
    english = remove_tag(english, "footnote").strip()
    english = re.sub(r"^``(.*)''$", r"\1", english)
    english = re.sub(r"^`(.*)'(?=\s|}|$)", r"\1", english)
    return re.sub(r"`", "", english).strip()


def clean_example_line(line):
    """Remove typesetting annotations that are not part of the linguistic data."""
    for tag in ("label", "jambox*", "jambox", "textsubscript", "capsub", "footnote"):
        line = remove_tag(line, tag)
    line = re.sub(r"\\db(?![A-Za-z])", "", line)
    # A source-line wrap inside a zero-marked noun-class gloss should not
    # separate the zero prefix from the noun (for example, ∅9.ground).
    line = re.sub(r"(\$\\emptyset\$)\s*\n\s*(?=\d)", r"\1", line)
    return re.sub(r"\s+", " ", line).strip()


def format_example_lines(surface, segmentation, gloss, english, keep_pct_examples=1.0):
    if random.random() > keep_pct_examples:
        return "REDACTED"

    parts = ["START_EXAMPLE"]
    if surface:
        parts.append(f"SURFACE: {clean_example_line(surface)}")
    if segmentation:
        parts.append(f"SEGMENTED: {clean_example_line(segmentation)}")
    if gloss:
        parts.append(f"GLOSS: {clean_example_line(gloss)}")
    if english:
        parts.append(f"ENGLISH: {clean_english(english)}")
    parts.append("END_EXAMPLE")
    return "\n" + "\n".join(parts) + "\n"


def make_sub_gll(keep_pct_examples):
    def fn(match):
        rows_text = match.group("rows")
        for tag in ("jambox*", "jambox"):
            rows_text = remove_tag(rows_text, tag)
        rows = [row.strip() for row in re.split(r"\\\\", rows_text)]
        # A closing brace may follow the final row delimiter when the example
        # itself is wrapped in \ea{...} or \ex{...}.
        while rows and not rows[-1].strip("}"):
            rows.pop()

        expected_rows = 3 if match.group("three") else 2
        if len(rows) != expected_rows:
            # Leave malformed source untouched instead of silently assigning
            # linguistic material to the wrong output field.
            return match.group(0)

        surface = rows[0] if match.group("three") else None
        return format_example_lines(
            surface,
            rows[-2],
            rows[-1],
            match.group("english"),
            keep_pct_examples=keep_pct_examples,
        )

    return fn


def sub_sidewaystable_fn(match):
    """Keep Appendix I's tables, whose tabular contents detex normally drops."""
    text = match.group(0)
    text = re.sub(r"\\begin\{tabular\}\{[^{}]*\}", "", text)
    return re.sub(r"\\end\{tabular\}", "", text)


def get_wordlist(text):
    """Extract Gyeli--English entries from Appendix III."""
    segments = []
    derivation_re = re.compile(r"\{\\itshape\s+(?:pl|npp|appl|caus|recip|autoc|pass|v\.t|v\.i)\.~?\}")

    for line in text.splitlines():
        entry = re.search(r"\{\\bfseries\s+([^{}]*)\}(.*)$", line)
        if not entry:
            continue
        rest = entry.group(2)
        pos_match = re.search(r"\{\\itshape\s+([^}]*)\}", rest)
        if not pos_match:
            continue

        gyeli = re.sub(r"\s+", " ", entry.group(1)).strip()
        pos = pos_match.group(1).replace("~", "").strip()
        pos = re.sub(r"\s+\.", ".", pos)
        english = rest[pos_match.end() :]
        english = re.split(derivation_re, english, maxsplit=1)[0]
        # Remove the noun's agreement-class/gender label before its definition.
        english = re.sub(r"^\s*\d+(?:/\d+)?(?:\s*,\s*\d+)?\s*", "", english)
        english = re.sub(r"\s+", " ", english).strip()
        segments.append(f"\nG-E\nGYELI: {gyeli}\nPOS: {pos}\nENGLISH: {english}\nEND G-E")

    return "\n".join(segments)


def common_clean(text):
    """Handle Gyeli commands that detex does not render appropriately."""
    # The appendix counter macros contain a bare "[" in their bodies. Detex
    # mistakes it for an optional argument and silently consumes the rest.
    text = re.sub(r"^[ \t]*\\(?:newcommand|renewcommand)\*?[^\n]*$", "", text, flags=re.MULTILINE)

    for tag in (
        "is",
        "label",
        "hypertarget",
        "hspace",
        "addbibresource",
        "proofreader",
        "BackBody",
        "hyphenation",
        "jambox*",
        "jambox",
    ):
        text = remove_tag(text, tag)

    text = GLOSS_RE.sub(
        lambda match: GLOSS_OVERRIDES.get(match.group(1), match.group(1).upper()),
        text,
    )
    # The example bodies have already been extracted. Remove gb4e's structural
    # commands so detex cannot consume a following START_EXAMPLE marker.
    text = re.sub(r"\\(?:ea|ex[ANC]?|z)(?![A-Za-z])(?:\[[^\]\n]*\])?", "", text)
    text = re.sub(r"\\textsc\{(.*?)\}", lambda match: match.group(1).upper(), text, flags=re.DOTALL)

    text = re.sub(r"\\db(?![A-Za-z])", "", text)
    text = re.sub(r"\$?\\emptyset\$?", "∅", text)
    text = re.sub(r"\$?\\rightarrow\$?", "→", text)
    text = re.sub(r"\\textemdash(?![A-Za-z])", "—", text)
    text = re.sub(r"\\_", "_", text)
    text = re.sub(r" +", " ", text)
    return text


def process_text(text, keep_pct_examples=1.0):
    text = strip_comments(text)
    text = EXAMPLE_RE.sub(make_sub_gll(keep_pct_examples), text)
    text = re.sub(
        r"\\begin\{sidewaystable\}.*?\\end\{sidewaystable\}",
        sub_sidewaystable_fn,
        text,
        flags=re.DOTALL,
    )
    # Some \ea[*]{...}/\ex[*]{...} wrappers leave braces around the newly
    # formatted block. They are purely structural and can hide it from detex.
    text = re.sub(r"\{\s*\n(?=START_EXAMPLE)", "", text)
    text = re.sub(r"\}(?=\s*\nEND_EXAMPLE)", "", text)
    return common_clean(text)


def normalize_example_text(text):
    """Normalize an example field for detecting reuse in the appendix."""
    text = re.sub(r"\s*\[lit\.[^\]]*\]", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*\([^()]*\blit\.[^()]*\)", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*\(lit\.[^)]*$", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\\[A-Za-z]+", "", text)
    text = re.sub(r"[\[\]{}$]", "", text)
    text = unicodedata.normalize("NFC", text).casefold()
    return re.sub(r"[\s\.,!?;:\'\"“”‘’`]+", "", text)


def example_block_key(block):
    fields = {}
    for line in block.strip().splitlines():
        if ": " in line:
            field, content = line.split(": ", 1)
            fields[field] = content
    source = fields.get("SURFACE") or fields.get("SEGMENTED", "")
    return normalize_example_text(source), normalize_example_text(fields.get("ENGLISH", ""))


def redact_appendix_overlap(text, appendix_text):
    """Redact main-body examples that also occur in the heldout/test appendix."""
    appendix_keys = {
        example_block_key(match.group(1))
        for match in re.finditer(r"START_EXAMPLE\n(.*?)END_EXAMPLE", appendix_text, flags=re.DOTALL)
    }

    def redact(match):
        if example_block_key(match.group(1)) in appendix_keys:
            return "REDACTED"
        return match.group(0)

    return re.sub(r"START_EXAMPLE\n(.*?)END_EXAMPLE", redact, text, flags=re.DOTALL)


def main():
    random.seed(0)

    parser = argparse.ArgumentParser(description="Convert Gyeli LaTeX source for the dataset pipeline.")
    parser.add_argument("mode", choices=("grammar", "wordlist"), help="'grammar' or 'wordlist'")
    parser.add_argument("tex_file", type=Path, help=".tex file containing the expanded grammar or lexicon")
    parser.add_argument(
        "--keep-pct-examples",
        "--keep_pct_examples",
        dest="keep_pct_examples",
        type=float,
        default=1.0,
        help="proportion of parallel examples to keep (between 0 and 1)",
    )
    parser.add_argument(
        "--appendix-tex",
        type=Path,
        help="appendix .tex file whose examples must be redacted from the grammar",
    )
    args = parser.parse_args()
    if not 0 <= args.keep_pct_examples <= 1:
        parser.error("--keep-pct-examples must be between 0 and 1")

    text = args.tex_file.read_text(encoding="utf-8")
    if args.mode == "grammar":
        text = process_text(text, args.keep_pct_examples)
        if args.appendix_tex:
            appendix_text = args.appendix_tex.read_text(encoding="utf-8")
            appendix_text = process_text(appendix_text)
            text = redact_appendix_overlap(text, appendix_text)
        print(text)
    else:
        text = common_clean(strip_comments(text))
        print(get_wordlist(text))


if __name__ == "__main__":
    main()
