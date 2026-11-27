Here are the steps for processing the Moloko data

```
BASE_DIR=$PWD
MOLOKO_SRC_DIR=$PWD/src/moloko
OUTPUT_DIR=$PWD/moloko
INPUT_DIR=$PWD/118

mkdir -p $OUTPUT_DIR
git clone git@github.com:langsci/118.git

# Temporary
(cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl main.tex > $INPUT_DIR/main_combined.tex)
python $MOLOKO_SRC_DIR/process_tex.py grammar

# Process grammar book
cp $MOLOKO_SRC_DIR/tex/main_grammar.tex $INPUT_DIR/main.tex && \
(cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl main.tex \
 | python $MOLOKO_SRC_DIR/process_tex.py grammar \
 | detex \
 | python $MOLOKO_SRC_DIR/process_grammar.py > $OUTPUT_DIR/grammar.txt)

(cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl main.tex \
 | python $MOLOKO_SRC_DIR/process_tex.py grammar --keep-pct-examples=0.5 \
 | detex \
 | python $MOLOKO_SRC_DIR/process_grammar.py > $OUTPUT_DIR/grammar_redacted_0.5.txt)

(cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl main.tex \
 | python $MOLOKO_SRC_DIR/process_tex.py grammar --keep-pct-examples=0.25 \
 | detex \
 | python $MOLOKO_SRC_DIR/process_grammar.py > $OUTPUT_DIR/grammar_redacted_0.25.txt)

(cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl main.tex \
 | python $MOLOKO_SRC_DIR/process_tex.py grammar --keep-pct-examples=0.0 \
 | detex \
 | python $MOLOKO_SRC_DIR/process_grammar.py > $OUTPUT_DIR/grammar_redacted_0.0.txt)

# Process examples
(cd $INPUT_DIR && cat $OUTPUT_DIR/grammar.txt \
 | python $MOLOKO_SRC_DIR/process_examples.py) > $OUTPUT_DIR/examples.jsonl

# Process heldout examples
cp $MOLOKO_SRC_DIR/tex/heldout_and_test.tex $INPUT_DIR/heldout_and_tex.tex
(cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl heldout_and_tex.tex \
 | python $MOLOKO_SRC_DIR/process_tex.py grammar \
 | detex \
 | python $MOLOKO_SRC_DIR/process_examples.py $OUTPUT_DIR) > $OUTPUT_DIR/heldout_and_test_examples.jsonl
python $MOLOKO_SRC_DIR/format_test_examples.py $OUTPUT_DIR
rm $OUTPUT_DIR/heldout_and_test_examples.jsonl

cp $MOLOKO_SRC_DIR/tex/wordlist.tex $INPUT_DIR/wordlist.tex
(cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl wordlist.tex \
 | python $MOLOKO_SRC_DIR/process_tex.py wordlist \
 | detex \
 | python $MOLOKO_SRC_DIR/process_wordlist.py) > $OUTPUT_DIR/wordlist.json

```