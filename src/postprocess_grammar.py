import argparse
import re


def main():

    parser = argparse.ArgumentParser(description="Extract examples from the output of a process_tex.py call")
    parser.add_argument("input_file", help="An (intermediate) grammar book text file")
    parser.add_argument("output_file", help="Output path")
    args = parser.parse_args()

    with open(args.input_file) as f:
        text = f.read()
    text = re.sub(r"START_EXAMPLE\n", "----------------\n", text)
    text = re.sub(r"END_EXAMPLE\n", "", text)
    with open(args.output_file, "w") as f:
        f.write(text)


if __name__ == "__main__":
    main()
