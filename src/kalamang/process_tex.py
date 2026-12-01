import argparse
import json
import random
import re
import sys

from TexSoup import TexSoup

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

def get_surface(segmentation):
    return re.sub("[-=∼ˈ*]", "", segmentation)


def make_sub_example_block_fn(keep_pct_examples):

    def format_example_lines(segmentation, gloss, english, surface=None):
        if surface is None:
            surface = get_surface(segmentation)
        if random.random() <= keep_pct_examples:
            return f"\nSURFACE: {surface}\nSEGMENTATION: {segmentation}\nGLOSS: {gloss}\nENGLISH: {english}"
        else:
            return "REDACTED"


    def format_standard_example(text):
        lines = text.split("\\\\")
        if len(lines) == 3:
            return format_example_lines(lines[0], lines[1], lines[2])
        elif len(lines) == 4:
            return format_example_lines(lines[1], lines[2], lines[3], lines[0])
        else:
            print(text)
            raise ValueError("Unknown case")

    def sub_example_fn(m):
        orig_text = m.group(0)

        text = re.sub(r"\s+", " ", orig_text)

        if "zlast" in text:
            print(text)
            print(re.sub(r"\\zlast", r"\\end{exe}", text))
            fdg

        try:
            soup = TexSoup(text)
        except:
            print(text)
            dfgsdfkghsdhfg

        output_parts = []

        # soup = TexSoup(r"\begin{exe} \ex \gll bal se sor=at koraru\\ dog IAM fish=OBJ bite\\ \glt `The dog has bitten the fish.' } \ex \gll mu kiem\\ 3PL run\\ \glt `They run.' } \ex \gll ma reitkon purap-i an=at kamat=et\\ 3SG hundred fifty-OBJQNT 1SG=OBJ send=IRR\\ \glt `He sent me one hundred and fifty [thousand rupiah].' } \end{exe}")
        # s2 = TexSoup(r"\begin{exe} \ex \begin{xlist} \exi{A:}{\gll naman=a se bot\\ who=FOC IAM go\\ \glt `Who has already gone?' } \exi{B:}{\gll *an se\\ 1SG IAM\\ \glt `Me.' } \end{xlist} \end{exe}")


        def process_chunks(chunks):
            s = " ".join(chunks)
            if len(s.split("\\\\")) in [3, 4]:
                return format_standard_example(s)
            else:
                return s

        def iter_soup():
            """Iterate nodes, flattening the contents of xlist nodes."""
            for item in soup.find("exe").contents:
                if item.name == "xlist":
                    for subitem in item.contents:
                        yield subitem
                else:
                    yield item

        chunks = []
        for item in iter_soup():
            if item.name in ["ex", "exi"]:
                output_parts.append(process_chunks(chunks))
                chunks = [str(item)]
            else:
                chunks.append(str(item))
        output_parts.append(process_chunks(chunks))

        # print("\n".join(output_parts))


        return "\n".join(output_parts)

        # for item in soup.find("exe").contents:
        #     if item.name in ["ex", "exi", "xlist"]:
        #         s = " ".join(chunks)
        #         if len(s.split("\\\\")) in [3, 4]:
        #             output_parts.append(format_standard_example(s))
        #         else:
        #             output_parts.append(s)


        #         chunks = []
        #         if item.name in ["ex", "exi"]:
        #             chunks.append(str(item))
        #         else:
        #             for subitem in item.contents:
        #                 if subitem.name in ["ex", "exi"]:



            # else:
            #     chunks.append(str(item))

        # Flatten xlist
        # if soup.find("xlist"):
        #     breakpoint()

        # if soup.find("exi"):
        #     # print(soup.find("xlist").contents)
        #     # breakpoint()

        #     for ex in soup.find_all("exi"):
        #         if len(ex.args) < 2:
        #             print(text)
        #             breakpoint()
        #         else:
        #             contents = ex.args[1].string
        #             if len(contents.split("\\\\")) in [3, 4]:
        #                 output_parts.append(format_standard_example(contents))
        #             else:
        #                 output_parts.append(contents)

            # print("\n".join(output_parts))

        if False:
            if "\\begin{xlist}" in text:
                if "\\exi" in text:
                    parts = re.split(r"\\exi\{.*?\}", text, flags=re.DOTALL)
                    output_parts.append(parts[0])
                    for part in parts[1:]:
                        part = re.sub(r"^\s*\{(.*)\}", lambda m: m.group(1), part, flags=re.DOTALL)
                        output_parts.append(format_standard_example(part))
                    # if "naman=a se bot" in text:
                    #     breakpoint()
                    print("\n".join(output_parts))

                else:
                    parts = re.split(r"\\ex", text, flags=re.DOTALL)

                    output_parts.append(parts[0])
                    if "He and his wife want to go to the market to buy stuff" in text:
                        breakpoint()
                        output_parts.append(format_standard_example(parts[1]))
                    else:
                        output_parts.append(parts[1])

                    for part in parts[2:]:
                        if len(part.split("\\\\")) not in [3, 4]:
                            output_parts.append(part)                   
                        else:
                            output_parts.append(format_standard_example(part))


        return ""
        # if output_texts:
        #     return "\n".join(output_texts)
        # else:
        #     return orig_text

    return sub_example_fn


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

    text = re.sub(r"\(\w\w\w\w\w\w\d\d\)", "", text)
    text = re.sub(r"\(\w\w\\_\w\w\w\w\d\d\)", "", text)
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
    text = re.sub(r"\\textbf\{(.*?)\}", lambda m: m.group(1), text)
    # text = re.sub(r"\[\w* \d\d\d\]", "", text)
    # text = re.sub(r"\(\wF.*?\)", "", text)
    text = re.sub(r" +", " ", text)
    return text


def main():
    random.seed(0)

    parser = argparse.ArgumentParser(description="Translate sentences using vLLM")
    parser.add_argument("mode", help="'grammar' or 'examples'")
    parser.add_argument("--keep-pct-examples", type=float, default=1.0, help="Percentage of parallel examples to random keep")
    args = parser.parse_args()


    # lines = []
    # for line in sys.stdin:
    #     lines.append(line.strip())

    # text = "\n".join(lines)

    text = open("344/main_combined.tex").read()

    # Fix an example with a missing closing tag 
    # text = re.sub(r"\\zlast", r"\\end{exe}", text)


    if args.mode == "grammar":
        text = common_clean(text)
        # text = re.sub(r"\\ex.*?", make_sub_example_fn(args.keep_pct_examples), text, flags=re.DOTALL)
        # text = re.sub(r"\\ex\b.*?(?=\\ex\b|\\end\{exe\})", make_sub_example_fn(args.keep_pct_examples), text, flags=re.DOTALL)
        text = re.sub(r"\\begin{exe}.*?\\end{exe}", make_sub_example_block_fn(args.keep_pct_examples), text, flags=re.DOTALL)
        # print(text)
    elif args.mode == "wordlist":
        text = common_clean(text)
        print(get_wordlist(text))
if __name__ == "__main__":
    main()

