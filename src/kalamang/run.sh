BOOK_COMMIT_HASH=108c0af624216a3845429eeb83f2de5ad0d69633
BASE_DIR=$PWD
KALAMANG_SRC_DIR=$PWD/src/kalamang
OUTPUT_DIR=$PWD/kalamang
WORK_DIR=$PWD/work
INPUT_DIR=$WORK_DIR/344

mkdir -p $OUTPUT_DIR $WORK_DIR
(
    cd $WORK_DIR
    git clone git@github.com:langsci/344.git
    cd 344
    git checkout $BOOK_COMMIT_HASH
)

# # Temporary
# (cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl main.tex > $INPUT_DIR/main_combined.tex)
# python $KALAMANG_SRC_DIR/process_tex.py $INPUT_DIR/main_combined.tex

# Replace the top-level grammar with our own
cp $KALAMANG_SRC_DIR/tex/main_grammar.tex $INPUT_DIR/main.tex

# Process grammar book

 python $KALAMANG_SRC_DIR/process_tex.py <(cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl main.tex) \
 | detex \
 | python $KALAMANG_SRC_DIR/remove_whitespace.py > $OUTPUT_DIR/grammar.txt

 python $KALAMANG_SRC_DIR/process_tex.py <(cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl main.tex) \
 | detex  > $OUTPUT_DIR/grammar.txt


# # Process examples
# (cd $INPUT_DIR && cat $OUTPUT_DIR/grammar.txt \
#  | python $KALAMANG_SRC_DIR/process_examples.py) > $OUTPUT_DIR/examples.jsonl

# # Process heldout examples
# cp $KALAMANG_SRC_DIR/tex/heldout_and_test.tex $INPUT_DIR/heldout_and_tex.tex
# (cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl heldout_and_tex.tex \
#  | python $KALAMANG_SRC_DIR/process_tex.py grammar \
#  | detex \
#  | python $KALAMANG_SRC_DIR/process_examples.py $OUTPUT_DIR) > $OUTPUT_DIR/heldout_and_test_examples.jsonl
# python $KALAMANG_SRC_DIR/format_test_examples.py $OUTPUT_DIR


# cp $KALAMANG_SRC_DIR/tex/wordlist.tex $INPUT_DIR/wordlist.tex
# (cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl wordlist.tex \
#  | python $KALAMANG_SRC_DIR/process_tex.py wordlist \
#  | detex \
#  | python $KALAMANG_SRC_DIR/process_wordlist.py) > $OUTPUT_DIR/wordlist.json

