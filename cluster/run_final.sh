#!/usr/bin/env bash
# Submit the final experiment on MetaCentrum. Run it from a copy of the repository that nothing edits while jobs
# wait in the queue. Every job trains (or loads) one system and tags all test files; a job whose results exist is
# skipped, so the script can be run again after failures.
#   bash cluster/run_final.sh                # everything that needs a GPU
#   ONLY=encoders bash cluster/run_final.sh  # one group: untuned lora encoders curve sources realtext detectors cpu
set -euo pipefail
RUNS=${RUNS:-runs/final}
TEST=${TEST:-"data/v3/test.jsonl data/external/all.jsonl data/external/wikiann.jsonl"}
LAST=$(basename "$(dirname "${TEST##* }")")-$(basename "${TEST##* }" .jsonl).cost.json  # written when a job is done
SMALL="select=1:ncpus=4:ngpus=1:mem=24gb:gpu_mem=20gb:scratch_local=40gb"
BIG="select=1:ncpus=8:ngpus=1:mem=48gb:gpu_mem=40gb:scratch_local=40gb"
SEEDS=${SEEDS:-"0 1 2"}

# submit NAME WALLTIME RESOURCES "python arguments"; QUEUE and VARS (more job variables, ending in a comma) are optional
submit() {
    [ -e "$RUNS/$1/$LAST" ] && return 0
    qsub -N "f-$1" -q "${QUEUE:-gpu}" -l walltime="$2" -l "$3" -v "${VARS:-}ARGS=$4 --out $RUNS/$1" cluster/metacentrum.pbs
}
wanted() { [ -z "${ONLY:-}" ] || [ "$ONLY" = "$1" ]; }

# name @ Hugging Face id @ training batch @ accumulation (effective batch 8) @ resources @ hours
LLMS="qwen3.5-0.8b@Qwen/Qwen3.5-0.8B@4@2@$BIG@5 qwen3.5-2b@Qwen/Qwen3.5-2B@4@2@$BIG@6
      qwen3.5-4b@Qwen/Qwen3.5-4B@2@4@$BIG@10 gemma-4-e4b-it@google/gemma-4-E4B-it@1@8@$BIG@14"
# name @ Hugging Face id @ learning rate
ENCODERS="robeczech@ufal/robeczech-base@5e-5 xlm-r-base@FacebookAI/xlm-roberta-base@5e-5
          xlm-r-large@FacebookAI/xlm-roberta-large@2e-5"

lora() {  # NAME-SUFFIX "extra arguments" [models]: one LoRA run per model and seed
    for row in ${3:-$LLMS}; do
        IFS=@ read -r name model batch accumulate resources hours <<<"$row"
        for seed in $SEEDS; do
            submit "$name-lora$1-seed$seed" "$hours:00:00" "$resources" \
                "cluster/train_lora.py --model $model --batch-size $batch --accumulate $accumulate --seed $seed $2 --test $TEST"
        done
    done
}
encoder() {  # NAME-SUFFIX "extra arguments" [models]
    for row in ${3:-$ENCODERS}; do
        IFS=@ read -r name model lr <<<"$row"
        for seed in $SEEDS; do
            submit "$name$1-seed$seed" 03:00:00 "$SMALL" \
                "cluster/train_encoder.py --model $model --lr $lr --seed $seed $2 --test $TEST"
        done
    done
}
only() { for row in $2; do case "$row" in $1@*) echo "$row" ;; esac; done; }
QWEN2B=$(only qwen3.5-2b "$LLMS")
TWO_ENCODERS="$(only robeczech "$ENCODERS") $(only xlm-r-large "$ENCODERS")"

if wanted untuned; then  # the base models as they are, and with five worked examples in the prompt
    for row in $LLMS; do
        IFS=@ read -r name model _ _ resources _ <<<"$row"
        submit "$name-zeroshot" 10:00:00 "$resources" "cluster/predict.py --model $model --data $TEST"
        submit "$name-fewshot" 10:00:00 "$resources" "cluster/predict.py --model $model --shots 5 --data $TEST"
    done
fi
wanted lora && lora "" ""
wanted encoders && encoder "" "--save-model"
if wanted curve; then  # how much labelled data each family needs; the dev set shrinks with the training set
    for size in 200:50 1000:200 5000:200; do
        lora "-n${size%%:*}" "--limit ${size%%:*} --dev-limit ${size#*:}" "$QWEN2B"
        encoder "-n${size%%:*}" "--limit ${size%%:*} --dev-limit ${size#*:}" "$TWO_ENCODERS"
    done
fi
if wanted sources; then  # one of the two training sources alone
    for source in openpii generated; do
        lora "-$source" "--source $source" "$QWEN2B"
        encoder "-$source" "--source $source" "$(only xlm-r-large "$ENCODERS")"
    done
fi
if wanted realtext; then  # real sentences from CNEC added to the training data
    lora "-cnec" "--train data/v3-cnec/train.jsonl" "$QWEN2B"
    encoder "-cnec" "--train data/v3-cnec/train.jsonl" "$TWO_ENCODERS"
fi
if wanted detectors; then  # ready-made detectors, no training
    for detector in privacy-filter gliner; do  # both live in their own environment
        VARS="PYTHON=.venv-gliner/bin/python," submit "$detector" 03:00:00 "$SMALL" \
            "cluster/predict_detector.py --detector $detector --data $TEST"
    done
fi
if [ "${ONLY:-}" = cpu ]; then  # after the runs above: time and memory on 8 CPU cores, 50 documents, one at a time
    CPU="select=1:ncpus=8:mem=64gb:scratch_local=10gb" QUEUE=default TEST="data/v3/test.jsonl" LAST="v3-test.cost.json"
    for row in $LLMS; do
        IFS=@ read -r name model _ <<<"$row"
        submit "cpu-$name-lora" 08:00:00 "$CPU" \
            "cluster/predict.py --model $model --adapter $RUNS/$name-lora-seed0/adapter --limit 50 --batch-size 1 --data $TEST"
    done
    for row in $ENCODERS; do
        submit "cpu-${row%%@*}" 01:00:00 "$CPU" \
            "cluster/predict_detector.py --detector encoder --model $RUNS/${row%%@*}-seed0 --limit 50 --data $TEST"
    done
    for detector in privacy-filter gliner; do
        VARS="PYTHON=.venv-gliner/bin/python," submit "cpu-$detector" 01:00:00 "$CPU" \
            "cluster/predict_detector.py --detector $detector --limit 50 --data $TEST"
    done
fi
qstat -u "$USER" | grep -c ' f-' || true
