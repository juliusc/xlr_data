Here are the steps for processing the Moloko data

```
BASE_DIR=$PWD
KALAMANG_SRC_DIR=$PWD/src/kalamang
OUTPUT_DIR=$PWD/kalamang
INPUT_DIR=$PWD/344

mkdir -p $OUTPUT_DIR
git clone git@github.com:langsci/344.git

# Temporary
(cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl main.tex > $INPUT_DIR/main_combined.tex)
python $KALAMANG_SRC_DIR/process_tex.py grammar

# Process grammar book
cp $KALAMANG_SRC_DIR/tex/main_grammar.tex $INPUT_DIR/main.tex && \
(cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl main.tex \
 | python $KALAMANG_SRC_DIR/process_tex.py grammar \
 | detex \
 | python $KALAMANG_SRC_DIR/process_grammar.py > $OUTPUT_DIR/grammar.txt)

(cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl main.tex \
 | python $KALAMANG_SRC_DIR/process_tex.py grammar --keep-pct-examples=0.5 \
 | detex \
 | python $KALAMANG_SRC_DIR/process_grammar.py > $OUTPUT_DIR/grammar_redacted_0.5.txt)

(cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl main.tex \
 | python $KALAMANG_SRC_DIR/process_tex.py grammar --keep-pct-examples=0.25 \
 | detex \
 | python $KALAMANG_SRC_DIR/process_grammar.py > $OUTPUT_DIR/grammar_redacted_0.25.txt)

(cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl main.tex \
 | python $KALAMANG_SRC_DIR/process_tex.py grammar --keep-pct-examples=0.0 \
 | detex \
 | python $KALAMANG_SRC_DIR/process_grammar.py > $OUTPUT_DIR/grammar_redacted_0.0.txt)


# Process examples
(cd $INPUT_DIR && cat $OUTPUT_DIR/grammar.txt \
 | python $KALAMANG_SRC_DIR/process_examples.py) > $OUTPUT_DIR/examples.jsonl

# Process heldout examples
cp $KALAMANG_SRC_DIR/tex/heldout_and_test.tex $INPUT_DIR/heldout_and_tex.tex
(cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl heldout_and_tex.tex \
 | python $KALAMANG_SRC_DIR/process_tex.py grammar \
 | detex \
 | python $KALAMANG_SRC_DIR/process_examples.py $OUTPUT_DIR) > $OUTPUT_DIR/heldout_and_test_examples.jsonl
python $KALAMANG_SRC_DIR/format_test_examples.py $OUTPUT_DIR


cp $KALAMANG_SRC_DIR/tex/wordlist.tex $INPUT_DIR/wordlist.tex
(cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl wordlist.tex \
 | python $KALAMANG_SRC_DIR/process_tex.py wordlist \
 | detex \
 | python $KALAMANG_SRC_DIR/process_wordlist.py) > $OUTPUT_DIR/wordlist.json

```