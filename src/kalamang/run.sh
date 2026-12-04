BASE_DIR=$PWD
SRC_DIR=$PWD/src
KALAMANG_SRC_DIR=$SRC_DIR/kalamang
OUTPUT_DIR=$PWD/outputs/kalamang
WORK_DIR=$PWD/work
INPUT_DIR=$WORK_DIR/344
mkdir -p $OUTPUT_DIR $WORK_DIR

# Download grammar book
(
    cd $WORK_DIR
    git clone git@github.com:langsci/344.git
    cd 344
    git checkout 108c0af624216a3845429eeb83f2de5ad0d69633
)

# Download MTOB dataset
(
    cd $WORK_DIR
    git clone https://github.com/lukemelas/mtob.git
    cd mtob
    git checkout 0f5c939dc4e7ba7b2092eb115811941b32325667
    unzip -P kalamang dataset-encrypted-with-password-kalamang.zip
)


# # Temporary
# (cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl main.tex > $INPUT_DIR/main_combined.tex)
# python $KALAMANG_SRC_DIR/process_tex.py $INPUT_DIR/main_combined.tex

# Replace the top-level grammar with our own, which removes certain sections and chapters
cp $KALAMANG_SRC_DIR/tex/main_grammar.tex $INPUT_DIR/main.tex

# Process grammar book
python $KALAMANG_SRC_DIR/process_tex.py <(cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl main.tex) \
 | detex \
 | python $SRC_DIR/remove_whitespace.py > $WORK_DIR/intermediate_grammar.txt
# Get training / in-context examples
python $SRC_DIR/extract_examples.py $WORK_DIR/intermediate_grammar.txt $OUTPUT_DIR/examples_train.jsonl
# Finishing processing grammar book
python $SRC_DIR/postprocess_grammar.py $WORK_DIR/intermediate_grammar.txt $OUTPUT_DIR/grammar.txt

# Create heldout and test splits from MTOB
python $KALAMANG_SRC_DIR/process_heldout_and_test.py $WORK_DIR/mtob/splits $OUTPUT_DIR


# cp $KALAMANG_SRC_DIR/tex/wordlist.tex $INPUT_DIR/wordlist.tex
# (cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl wordlist.tex \
#  | python $KALAMANG_SRC_DIR/process_tex.py wordlist \
#  | detex \
#  | python $KALAMANG_SRC_DIR/process_wordlist.py) > $OUTPUT_DIR/wordlist.json

