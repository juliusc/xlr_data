BASE_DIR=$PWD
SRC_DIR=$PWD/src
FWE_SRC_DIR=$SRC_DIR/fwe
OUTPUT_DIR=$PWD/outputs/fwe
WORK_DIR=$PWD/work
INPUT_DIR=$WORK_DIR/351
mkdir -p $OUTPUT_DIR $WORK_DIR

# # Download grammar book
# (
#     cd $WORK_DIR
#     git clone git@github.com:langsci/351.git
#     cd 351
#     # Pin to a known commit on a local branch so the checkout is not in
#     # detached HEAD state.
#     git checkout -B xlr-data 9134466812515305638fb6afa32e757cbb665338
# )

# Replace the top-level grammar with our own, which removes certain sections and chapters
cp $FWE_SRC_DIR/tex/main_grammar.tex $INPUT_DIR/main.tex

# Process grammar book
(cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl main.tex) \
 | python $FWE_SRC_DIR/process_tex.py grammar \
 --appendix-tex $INPUT_DIR/chapters/appendixA.tex $INPUT_DIR/chapters/appendixB.tex \
 | python $SRC_DIR/detex.py \
 | python $SRC_DIR/remove_whitespace.py > $WORK_DIR/intermediate_grammar.txt
# Get training / in-context examples
(cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl main.tex) \
 | python $FWE_SRC_DIR/process_tex.py examples \
 --appendix-tex $INPUT_DIR/chapters/appendixA.tex $INPUT_DIR/chapters/appendixB.tex \
 | python $SRC_DIR/detex.py \
 | python $SRC_DIR/remove_whitespace.py > $WORK_DIR/intermediate_train.txt
python $SRC_DIR/extract_examples.py $WORK_DIR/intermediate_train.txt $OUTPUT_DIR/examples_train.jsonl
# Finishing processing grammar book
python $SRC_DIR/postprocess_grammar.py $WORK_DIR/intermediate_grammar.txt $OUTPUT_DIR/grammar.txt

# Create heldout and test splits directly from the appendix .tex files
# (Appendix A -> heldout, Appendix B -> test)
(cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl chapters/appendixA.tex; perl $BASE_DIR/src/latexpand.pl chapters/appendixB.tex) \
 | python $FWE_SRC_DIR/process_tex.py heldout \
 | python $SRC_DIR/detex.py \
 | python $SRC_DIR/remove_whitespace.py > $WORK_DIR/intermediate_heldout_and_test.txt
python $SRC_DIR/extract_examples.py $WORK_DIR/intermediate_heldout_and_test.txt $WORK_DIR/examples_heldout_and_test.jsonl
python $FWE_SRC_DIR/split_heldout_and_test.py $WORK_DIR/examples_heldout_and_test.jsonl $OUTPUT_DIR

# Create wordlist
(cd $INPUT_DIR && perl $BASE_DIR/src/latexpand.pl chapters/appendixC.tex) \
 | python $FWE_SRC_DIR/process_tex.py wordlist \
 | python $SRC_DIR/detex.py \
 | python $SRC_DIR/remove_whitespace.py \
 | python $FWE_SRC_DIR/postprocess_wordlist.py > $OUTPUT_DIR/wordlist.json
