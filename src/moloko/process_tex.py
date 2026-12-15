import argparse
import json
import random
import re
import sys


from pprint import pprint


def strip_tag(line, tag):
    """Replace a latex tag with one set of brackets {} with the bracket contents."""
    pattern = r"\\" + tag + r"\{(.*?)\}"
    return re.sub(pattern, lambda m: m.group(1), line, flags=re.DOTALL)


def remove_tag(line, tag):
    """Delete a latex tag including its contents."""
    result = re.sub(r"\\" + tag + r"\{(.*?)\}", "", line, flags=re.DOTALL)
    result = re.sub(r"\\" + tag, "", result, flags=re.DOTALL)
    return result


def format_example_lines(surface, segmentation, gloss, english, keep_pct_examples=1.0):
    if random.random() > keep_pct_examples:
        return "REDACTED"

    # Remove quotes around English sentences
    english = re.sub(r"``(.*?)''", lambda m: m.group(1), english)
    # This may fail if there are plural possessives, but it's
    # not worth the effort to be smarter since this is ingested by LLMs.
    english = re.sub(r"`(.*?)'(?=\s|}|$)", lambda m: m.group(1), english)
    # Some are missing the close quote
    english = re.sub(r"`", "", english)

    parts = ["START_EXAMPLE"]
    if surface:
        parts.append(f"SURFACE: {surface}")
    if segmentation:
        parts.append(f"SEGMENTED: {segmentation}")
    if gloss:
        parts.append(f"GLOSS: {gloss}")
    if english:
        parts.append(f"ENGLISH: {english}")
    parts.append("END_EXAMPLE")
    parts = [re.sub(r"\n", "", part) for part in parts]
    parts = [re.sub(r"\\\\", "", part) for part in parts]

    return "\n".join(parts) + "\n"


def sub_table_fn(m):
    orig_text = m.group(0)
    text = orig_text
    text = re.sub(r"\\midrule", "", text)

    # Special tables in Chapter 9 that have segmentation, gloss, and English
    if re.search(r"\\label\{tab:(70|71|72|73|74|75|76|77|78|79|80)\}", orig_text):
        lines = text.split("\n")
        while not lines[0].startswith("{"):
            del lines[0]

        output_segments = [lines[0]]
        del lines[0]

        lines = [line for line in " ".join(lines).split("\\\\") if line.strip()]

        segmentation_lines = []
        gloss_lines = []
        english_lines = []

        while len(lines) >= 3:
            if not lines[0].strip().startswith("\\textit"):
                del lines[0]
            else:
                segmentation_lines.extend(lines[0].split("&"))
                gloss_lines.extend(lines[1].split("&"))
                english_lines.extend(lines[2].split("&"))
                del lines[:3]

        for seg, gloss, english in zip(segmentation_lines, gloss_lines, english_lines):
            if seg.strip():
                output_segments.append(format_example_lines(None, seg, gloss, english))

        return "\n".join(output_segments)
    else:
        return orig_text


def split_hspace(s):
    return re.split(r"\\hspace{.*?}", s)


def make_sub_unnested_fn(keep_pct_examples):
    def fn(m):
        text = m.group(0)
        if "\\corpussource" in text and "Race Story" not in text:
            return "REDACTED"

        results = []
        lines = [line for line in text.split("\n") if "\\\\" in line or "\\glt" in line]

        # This book has a lot of inconsistent and one-off formatting of examples.
        # Unfortunately have to handle them case-by-case.
        if re.search(
            r"\\label{ex:2:(5|6|7|8|9|10|22|23|24|25|26|27|33|34|35|36|37|38|39|40|41|42|43|44|45|46|47)}", text
        ):
            if re.search(r"\\label{ex:2:9}", text):
                lines[1] = re.sub("'", "’", lines[1])
            en = re.findall(r"‘.*?’", lines[1])[-1]
            results.append(format_example_lines(None, re.findall(r"\[.*?\]", lines[0])[0], None, en))
        elif re.search(r"\\label{ex:2:(11|12|13|14|15)}", text):
            results.append(format_example_lines(None, re.findall(r"\[.*?\]", lines[0])[0], lines[1], lines[2]))
        elif re.search(r"\\label{ex:2:(16|17)}", text):
            se = split_hspace(lines[0])[0]
            results.append(format_example_lines(None, se, lines[1], lines[2]))
        elif re.search(r"\\label{ex:2:(18|19|20|21)}", text):
            for se in re.findall(r"\[.*?\]", lines[0]):
                results.append(format_example_lines(None, se, None, lines[1]))
        elif re.search(r"\\label{ex:2:(50|51|52)}", text):
            results.append(format_example_lines(None, lines[0], None, lines[1]))
        elif re.search(r"\\label{ex:2:(56|57|58|59|60|61|62|63)}", text):
            se = "".join(re.findall(r"\\textup{(.*?)}", lines[0]))
            se = re.sub(r"\.", "", se)
            results.append(format_example_lines(None, se, None, lines[1]))
        elif re.search(r"\\label{ex:2:(64|65|67|68|69|70|71)}", text):
            segs = re.findall(r"\[.*?\]", lines[0])
            engs = re.findall(r"‘.*?’", lines[1])
            engs = [engs[0], engs[-1]]
            for se, en in zip(segs, engs):
                results.append(format_example_lines(None, se, None, en))
        elif re.search(r"\\label{ex:2:(72|73|74|75|76|77|78|79)}", text):
            pass
        elif re.search(r"\\label{ex:3:(114|164)}", text):
            m = re.search(r"(.*?)\\\\\s*\\glt(.*?)\n", text)
            sursegs = split_hspace(m.group(1))
            engs = split_hspace(m.group(2))
            for surseg, eng in zip(sursegs, engs):
                results.append(format_example_lines(surseg, surseg, None, eng))
        elif re.search(r"\\label{ex:7:(3|6|7|8|9|10)}", text):
            results.append(format_example_lines(lines[0], lines[2], lines[3], lines[4]))
        elif re.search(r"\\label{ex:11:(6|7|8|9|10|11)}", text):
            results.append(format_example_lines(lines[0], lines[1], lines[2], lines[3]))
        elif (
            re.search(r"\\label{ex:3:151}", text)
            or re.search(r"\\label{ex:5:(59|84|104|117|130|131)}", text)
            or re.search(r"\\label{ex:7:(73|84)}", text)
            or re.search(r"\\label{ex:8:37}", text)
            or re.search(r"\\label{ex:9:59}", text)
            or re.search(r"\\label{ex:11:(17|18|20)}", text)
        ):
            result = format_example_lines(lines[0], f"{lines[1]} {lines[3]}", f"{lines[2]} {lines[4]}", lines[5])
            results.append(result)
        elif re.search(r"\\label{ex:4:(13|14)}", text):
            results.append(format_example_lines(lines[0], lines[1], lines[2], lines[2]))
        elif re.search(r"\\label{ex:4:15}", text):
            results.append(format_example_lines(lines[0], lines[0], lines[1], lines[1]))
        elif re.search(r"\\label{ex:4:(18|19)}", text):
            lines = text.split("\n")
            for su, se, gl, en in zip(*[split_hspace(line)[1:] for line in lines[1:5]]):
                results.append(format_example_lines(su, se, gl, en))
        elif (
            re.search(r"\\label{ex:4:(20|21|22|23|24)}", text)
            or re.search(r"\\label{ex:6:(1|2|3|4)}", text)
            or re.search(r"\\label{ex:7:(145|146|147|148|149|150|151|152|153)}", text)
        ):
            if re.search(r"\\label{ex:4:21}", text):
                seg = re.findall(r"\\textup{(.*?)}", lines[0])[-1]
            else:
                seg = re.findall(r"\[.*?\]", lines[0])[0]
            eng = re.findall(r"‘.*?’", lines[1])[0]
            results.append(format_example_lines(None, seg, None, eng))
            # print(results[0])
        elif re.search(r"\\label{ex:(5:71)}", text):
            seg = re.findall(r"\\textup{(.*?)}", lines[0])[-1]
            _, seg = lines[0].split("$\\rightarrow$")
            gloss, eng = lines[1].split("\\hspace{3pt}")
            results.append(format_example_lines(None, seg, gloss, eng))
        elif re.search(r"\\label{ex:6:(9|10|11|12)}", text):
            eng = re.search(r"‘(.*?)’", lines[1]).group(1)
            results.append(format_example_lines(None, lines[0], None, eng))
        elif re.search(r"\\label{ex:7:31}", text):
            results.append(format_example_lines(lines[1], lines[2], lines[3], lines[4]))
        # 7 lines: sur1, seg1, glo1, sur2, seg2, glo2, eng
        elif re.search(r"\\label{ex:(5:112|10:48)}", text):
            results.append(
                format_example_lines(
                    f"{lines[-7]} {lines[-4]}", f"{lines[-6]} {lines[-3]}", f"{lines[-5]} {lines[-2]}", lines[-1]
                )
            )
        # 7 lines: sur, seg1, glo1, eng1, seg2, glo2, eng2
        elif re.search(r"\\label{ex:(7:85|12:25)}", text):
            results.append(
                format_example_lines(
                    lines[-7], f"{lines[-6]} {lines[-3]}", f"{lines[-5]} {lines[-2]}", f"{lines[-4]} {lines[-1]}"
                )
            )
        elif len(lines) == 3:
            # surface, seg, english
            if re.search(r"\\label\{ex:(3|4):", text):
                results.append(format_example_lines(lines[-3], lines[-2], None, lines[-1]))
            # segmentation, gloss, english
            else:
                results.append(format_example_lines(None, lines[-3], lines[-2], lines[-1]))
        else:
            chunk = []
            for i, line in enumerate(lines):
                chunk.append(line)
                if re.search(r"\\glt(?![A-Za-z])", line):
                    # Most examples; sur, seg, glo, eng
                    if len(chunk) == 4:
                        results.append(format_example_lines(chunk[-4], chunk[-3], chunk[-2], chunk[-1]))
                    # sur, seg1, glo1, seg2, glo2, eng
                    elif len(chunk) == 6:
                        results.append(
                            format_example_lines(
                                chunk[-6], f"{chunk[-5]} {chunk[-3]}", f"{chunk[-4]} {chunk[-2]}", chunk[-1]
                            )
                        )
                    chunk = []

        return "".join(results)

    return fn


def make_sub_nested_fn(keep_pct_examples):

    def fn(m):
        text = m.group(0)
        if "\\corpussource" in text:
            return "REDACTED"
        result = []

        for match in re.findall(r"(.*?)\\\\\s*?\\gll(.*?)\\\\\s(.*?)\\\\\s*?\\glt(.*?)(?:\\ex|\n)", text):
            if random.random() > keep_pct_examples:
                result.append("REDACTED")
            else:
                result.append(format_example_lines(match[0], match[1], match[2], match[3]))

        return "\n".join(result)

    return fn


def get_wordlist(text):
    regex = r"\\begin\{styleEntryParagraph\}.*?\\end\{styleEntryParagraph\}"
    segments = []
    for entry in re.findall(r"\\begin\{styleEntryParagraph\}.*?\\end\{styleEntryParagraph\}", text, flags=re.DOTALL):
        # English-Moloko
        if "textstyleDefinitionnEM" in entry:
            english = re.search(r"\\textstyleDefinitionnEM\{(.*?)\}", entry).group(1)
            moloko = (
                re.search(r"\\textstyleLexemeEM\{(.*?)\}", entry) or re.search(r"\\textstylefstandard\{(.*?)\}", entry)
            ).group(1)
            segments.append(f"\nE-M\nENGLISH:{english}\nMOLOKO:{moloko}")
        else:
            if "nendəye, nəngehe" in entry:
                moloko = "nendəye, nəngehe"
                pos = ""
                english = "there"
            else:
                moloko = (
                    re.search(r"\\textstyleLexeme\{(.*?)\}", entry)
                    or re.search(r"\\textstyleExamplev\{(.*?)\}", entry)
                    or re.search(r"\\textbf\{(.*?)\}", entry)
                ).group(1)
                if "\\textstylePartofspeech" not in entry:
                    pos = ""
                else:
                    pos = re.search(r"\\textstylePartofspeech\{(.*?)\}", entry).group(1)

                english = (
                    re.search(r"\\textstyleDefinitionn\{(.*?)\}", entry)
                    or re.search(r"\\textstyleflabel\{(.*?)\}", entry)
                    or re.search(r"\\textstyleSensenumber\{(.*?)\}", entry)
                ).group(1)
            segments.append(f"\nM-E\nMOLOKO:{moloko}\nPOS:{pos}\nENGLISH:{english}")

    return "\n".join(segments)


def common_clean(text):
    text = remove_tag(text, "is")
    text = remove_tag(text, "hypertarget")
    text = remove_tag(text, "label")
    text = remove_tag(text, "ea")
    text = remove_tag(text, "z")
    text = remove_tag(text, "hspace")

    # Gloss commands
    text = re.sub(r"\\SSS", "3S", text)
    text = re.sub(r"\\twoS", "2S", text)
    text = re.sub(r"\\oneS", "1S", text)
    text = re.sub(r"\\twoP", "2P", text)
    text = re.sub(r"\\oneP", "1P", text)
    text = re.sub(r"\\onePin", "1PIN", text)

    text = re.sub(r"\\ADJ", "ADJ", text)
    text = re.sub(r"\\ADV", "ADV", text)
    text = re.sub(r"\\CL", "CL", text)
    text = re.sub(r"\\DAT", "DAT", text)
    text = re.sub(r"\\DEM", "DEM", text)
    text = re.sub(r"\\DEP", "DEP", text)
    text = re.sub(r"\\DO", "DO", text)
    text = re.sub(r"\\EXT", "EXT", text)
    text = re.sub(r"\\EX", "EX", text)
    text = re.sub(r"\\HAB", "HAB", text)
    text = re.sub(r"\\GEN", "GEN", text)
    text = re.sub(r"\\IMP", "IMP", text)
    text = re.sub(r"\\IN", "IN", text)
    text = re.sub(r"\\IO", "IO", text)
    text = re.sub(r"\\ID", "ID", text)
    text = re.sub(r"\\IFV", "IFV", text)
    text = re.sub(r"\\IPV", "IPV", text)
    text = re.sub(r"\\IPFV", "IPFV", text)
    text = re.sub(r"\\HOR", "HOR", text)
    text = re.sub(r"\\ITR", "ITR", text)
    text = re.sub(r"\\LOC", "LOC", text)
    text = re.sub(r"\\NEG", "NEG", text)
    text = re.sub(r"\\NOM", "NOM", text)
    text = re.sub(r"\\PBL", "PBL", text)
    text = re.sub(r"\\PFV", "PFV", text)
    text = re.sub(r"\\PLU", "PLU", text)
    text = re.sub(r"\\POSS", "POSS", text)
    text = re.sub(r"\\POT", "POT", text)
    text = re.sub(r"\\QUEST", "QUEST", text)
    text = re.sub(r"\\PRF", "PRF", text)
    text = re.sub(r"\\PERF", "PERF", text)
    text = re.sub(r"\\PRG", "PRG", text)
    text = re.sub(r"\\PROG", "PROG", text)
    text = re.sub(r"\\PSP", "PSP", text)
    text = re.sub(r"\\VOC", "VOC", text)
    text = re.sub(r"\\VP", "VP", text)
    text = re.sub(r"\\singular", "S", text)
    text = re.sub(r"\\plural", "P", text)
    text = re.sub(r"\\realis", "R", text)
    text = re.sub(r"\\sennum", "S.", text)

    # Minor
    text = remove_tag(text, "addbibresource")
    text = remove_tag(text, "proofreader")
    text = remove_tag(text, "lstset")
    text = remove_tag(text, "BackBody")
    text = remove_tag(text, "hyphenation")
    text = remove_tag(text, "corpussource")

    text = re.sub(r"\\textsc\{(.*?)\}", lambda m: m.group(1).upper(), text)
    text = re.sub(r"\[\w* \d\d\d\]", "", text)
    text = re.sub(r"\(\wF.*?\)", "", text)
    text = re.sub(r" +", " ", text)
    return text


def main():
    random.seed(0)

    parser = argparse.ArgumentParser(description="Translate sentences using vLLM")
    parser.add_argument("mode", help="'grammar' or 'wordlist'.")
    parser.add_argument("tex_file", help=".tex file containing the full Moloko grammar book.")
    parser.add_argument(
        "--keep-pct-examples", type=float, default=1.0, help="Percentage of parallel examples to random keep"
    )
    args = parser.parse_args()

    text = open(args.tex_file).read()

    lines = text.split("\n")
    text = "\n".join(lines)

    if args.mode == "grammar":
        # Non-nested examples

        text = re.sub(
            r"\\ea(?![A-Za-z])((?:(?!\\z(?![A-Za-z])).)*?)\\ea(?![A-Za-z]).*?\\z.*?\\z",
            make_sub_nested_fn(args.keep_pct_examples),
            text,
            flags=re.DOTALL,
        )
        text = re.sub(
            r"\\ea(?![A-Za-z])((?:(?!\\ea(?![A-Za-z])).)*?)\\z(?![A-Za-z])",
            make_sub_unnested_fn(args.keep_pct_examples),
            text,
            flags=re.DOTALL,
        )
        text = re.sub(r"\\begin\{table\}.*?\\end\{table\}", sub_table_fn, text, flags=re.DOTALL)
        text = re.sub(r"\\begin\{sidewaystable\}.*?\\end\{sidewaystable\}", sub_table_fn, text, flags=re.DOTALL)
        text = re.sub(r"\\begin\{longtable\}.*?\\end\{longtable\}", sub_table_fn, text, flags=re.DOTALL)
        text = common_clean(text)
        print(text)
    elif args.mode == "wordlist":
        text = common_clean(text)
        print(get_wordlist(text))


if __name__ == "__main__":
    main()
