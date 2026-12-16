BASE_DIR=$PWD
SRC_DIR=$PWD/src
MOLOKO_SRC_DIR=$SRC_DIR/moloko
OUTPUT_DIR=$PWD/outputs/moloko
WORK_DIR=$PWD/work
INPUT_DIR=$WORK_DIR/118
mkdir -p $OUTPUT_DIR $WORK_DIR

# # Download grammar book
# (
#     cd $WORK_DIR
#     git clone git@github.com:langsci/118.git
#     cd 118
#     git checkout 8c84b650c980d24d0811b9ea6e5106ebf1e67b0f
# )

# Replace the top-level grammar with our own, which removes certain sections and chapters
cp $MOLOKO_SRC_DIR/tex/main_grammar.tex $INPUT_DIR/main.tex

# Process grammar book
python $MOLOKO_SRC_DIR/process_tex.py grammar <(cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl main.tex) \
 | detex \
 | python $SRC_DIR/remove_whitespace.py > $WORK_DIR/intermediate_grammar.txt
# Get training / in-context examples
python $SRC_DIR/extract_examples.py $WORK_DIR/intermediate_grammar.txt $OUTPUT_DIR/examples_train.jsonl
# Finishing processing grammar book
python $SRC_DIR/postprocess_grammar.py $WORK_DIR/intermediate_grammar.txt $OUTPUT_DIR/grammar.txt

# Create heldout and test splits from chapter 1
cp $MOLOKO_SRC_DIR/tex/heldout_and_test.tex $INPUT_DIR
python $MOLOKO_SRC_DIR/process_tex.py grammar <(cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl heldout_and_test.tex) \
 | detex \
 | python $SRC_DIR/remove_whitespace.py > $WORK_DIR/intermediate_heldout_and_test.txt

python $SRC_DIR/extract_examples.py $WORK_DIR/intermediate_heldout_and_test.txt $WORK_DIR/examples_heldout_and_test.jsonl
python $MOLOKO_SRC_DIR/split_heldout_and_test.py $WORK_DIR/examples_heldout_and_test.jsonl $OUTPUT_DIR

# Create wordlist
cp $MOLOKO_SRC_DIR/tex/wordlist.tex $INPUT_DIR
python $MOLOKO_SRC_DIR/process_tex.py wordlist <(cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl wordlist.tex) \
 | detex \
 | python $SRC_DIR/remove_whitespace.py \
 | python $MOLOKO_SRC_DIR/postprocess_wordlist.py > $OUTPUT_DIR/wordlist.json