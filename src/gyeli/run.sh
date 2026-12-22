BASE_DIR=$PWD
SRC_DIR=$PWD/src
GYELI_SRC_DIR=$SRC_DIR/gyeli
OUTPUT_DIR=$PWD/outputs/gyeli
WORK_DIR=$PWD/work
INPUT_DIR=$WORK_DIR/298
mkdir -p $OUTPUT_DIR $WORK_DIR

# # Download grammar book
# (
#     cd $WORK_DIR
#     git clone git@github.com:langsci/298.git
#     cd 298
#     git checkout fbcdc58811049568454fa80990e36af940e56ad1
# )

# Replace the top-level grammar with our own, which removes certain sections and chapters
cp $GYELI_SRC_DIR/tex/main_grammar.tex $INPUT_DIR/main.tex

# Process grammar book
python $GYELI_SRC_DIR/process_tex.py grammar <(cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl main.tex) \
 --appendix-tex $INPUT_DIR/chapters/AppII.tex \
 | detex \
 | python $SRC_DIR/remove_whitespace.py > $WORK_DIR/intermediate_grammar.txt
# Get training / in-context examples
python $GYELI_SRC_DIR/extract_examples.py $WORK_DIR/intermediate_grammar.txt $OUTPUT_DIR/examples_train.jsonl
# Finishing processing grammar book
python $SRC_DIR/postprocess_grammar.py $WORK_DIR/intermediate_grammar.txt $OUTPUT_DIR/grammar.txt

# Create heldout and test splits from the appendix texts
python $GYELI_SRC_DIR/process_tex.py grammar <(cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl chapters/AppII.tex) \
 | detex \
 | python $SRC_DIR/remove_whitespace.py > $WORK_DIR/intermediate_heldout_and_test.txt

python $GYELI_SRC_DIR/extract_examples.py $WORK_DIR/intermediate_heldout_and_test.txt $WORK_DIR/examples_heldout_and_test.jsonl
python $GYELI_SRC_DIR/split_heldout_and_test.py $WORK_DIR/examples_heldout_and_test.jsonl $OUTPUT_DIR

# Create wordlist
python $GYELI_SRC_DIR/process_tex.py wordlist <(cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl chapters/AppIII.tex) \
 | detex \
 | python $SRC_DIR/remove_whitespace.py \
 | python $GYELI_SRC_DIR/postprocess_wordlist.py > $OUTPUT_DIR/wordlist.json