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


def make_sub_example_fn(keep_pct_examples):
    def sub_example_fn(m):
        orig_text = m.group(0)
        
        # do_break = False
        # if "‘Well, all these particular things" in orig_text:
        #     do_break=True
        
        text = re.sub(r"\\medskip", r"\\\\", orig_text)
        # if text != orig_text:
        #     breakpoint()
        text = re.sub(r"\n", " ", text)

        if "\\corpussource" in orig_text or random.random() > keep_pct_examples:
            return "REDACTED"

        input_lines = [s.strip() for s in text.split("\\\\") if s.strip()]
        # input_lines = [text.split("\\\\")
        output_texts = []

        chunk_lines = []
        for i, line in enumerate(input_lines): 
            chunk_lines.append(line)
            if "\\glt" in line:
                if len(chunk_lines) == 3:
                    # The format of 3-line segments can't be determined by latex code alone
                    # These conditions are determined by inspection
                    if re.search(r"\\label\{ex:(3|4):", orig_text):
                        output_texts.append(f"\nSURFACE: {chunk_lines[-3]}\nSEGMENTATION: {chunk_lines[-2]}\nENGLISH: {chunk_lines[-1]}")
                    else:
                        output_texts.append(f"\nSEGMENTATION: {chunk_lines[-3]}\nGLOSS: {chunk_lines[-2]}\nENGLISH: {chunk_lines[-1]}")
                elif len(chunk_lines) >= 4:
                    gll_count = (" ".join(chunk_lines).count("\\gll"))
                    # Special handling of examples that are spread out across multiple lines, e.g.:
                    # Moloko
                    # Segmentation line 1
                    # Gloss 2
                    # Segmentation line 2
                    # Gloss line 2
                    # English
                    if gll_count < 2:
                        output_texts.append(f"\nSURFACE FORM: {chunk_lines[-4]}\nSEGMENTATION: {chunk_lines[-3]}\nGLOSS: {chunk_lines[-2]}\nENGLISH: {chunk_lines[-1]}")
                    elif gll_count == 2:
                        if len(chunk_lines) == 6:
                            output_texts.append(
                                f"\nSURFACE FORM: {chunk_lines[-6]}\n"
                                f"SEGMENTATION: {chunk_lines[-5]} {chunk_lines[-3]}\n"
                                f"GLOSS: {chunk_lines[-4]} {chunk_lines[-2]}\n"
                                f"ENGLISH: {chunk_lines[-1]}")
                        elif len(chunk_lines) == 7:
                            output_texts.append(
                                f"\nSURFACE FORM: {chunk_lines[-7]} {chunk_lines[-4]}\n"
                                f"SEGMENTATION: {chunk_lines[-6]} {chunk_lines[-3]}\n"
                                f"GLOSS: {chunk_lines[-5]} {chunk_lines[-2]}\n"
                                f"ENGLISH: {chunk_lines[-1]}")
                            # print(output_texts[-1])
                            # breakpoint()
                    else:
                        raise Exception("Unhandled example")
                chunk_lines = []

        if output_texts:
            return "\n".join(output_texts)
        else:
            return orig_text
    return sub_example_fn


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
            output_segments.append(f"SEGMENTATION: {seg}\nGLOSS:{gloss}\nENGLISH:{english}")

        return "\n".join(output_segments)
    else:
        return orig_text


def get_wordlist(text):
    regex = r"\\begin\{styleEntryParagraph\}.*?\\end\{styleEntryParagraph\}"
    segments = []
    for entry in re.findall(r"\\begin\{styleEntryParagraph\}.*?\\end\{styleEntryParagraph\}", text, flags=re.DOTALL):
        # English-Moloko
        if "textstyleDefinitionnEM" in entry:
            english = re.search(r"\\textstyleDefinitionnEM\{(.*?)\}", entry).group(1)
            moloko = (
                re.search(r"\\textstyleLexemeEM\{(.*?)\}", entry) or
                re.search(r"\\textstylefstandard\{(.*?)\}", entry)
            ).group(1)
            segments.append(f"\nE-M\nENGLISH:{english}\nMOLOKO:{moloko}")
        else:
            if "nendəye, nəngehe" in entry:
                moloko = "nendəye, nəngehe"
                pos = ""
                english = "there"
            else:
                moloko = (
                    re.search(r"\\textstyleLexeme\{(.*?)\}", entry) or
                    re.search(r"\\textstyleExamplev\{(.*?)\}", entry) or
                    re.search(r"\\textbf\{(.*?)\}", entry)
                ).group(1)
                if "\\textstylePartofspeech" not in entry:
                    pos = ""
                else:
                    pos = re.search(r"\\textstylePartofspeech\{(.*?)\}", entry).group(1)

                english = (
                    re.search(r"\\textstyleDefinitionn\{(.*?)\}", entry) or
                    re.search(r"\\textstyleflabel\{(.*?)\}", entry) or
                    re.search(r"\\textstyleSensenumber\{(.*?)\}", entry)
                ).group(1)
            segments.append(f"\nM-E\nMOLOKO:{moloko}\nPOS:{pos}\nENGLISH:{english}")

    return "\n".join(segments)


def common_clean(text):
    text = remove_tag(text, "is")
    text = remove_tag(text, "hypertarget")
    text = remove_tag(text, "label")
    text = remove_tag(text, "ea")
    text = remove_tag(text, "z")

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
    parser.add_argument("mode", help="'grammar' or 'examples'")
    parser.add_argument("--keep-pct-examples", type=float, default=1.0, help="Percentage of parallel examples to random keep")
    args = parser.parse_args()


    lines = []
    for line in sys.stdin:
        lines.append(line.strip())
    # lines = open("/home/jncc3/xlr_data/118/main_combined.tex").readlines()

    text = "\n".join(lines)

    if args.mode == "grammar":
        text = re.sub(r"\\ea.*?\\z", make_sub_example_fn(args.keep_pct_examples), text, flags=re.DOTALL)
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

