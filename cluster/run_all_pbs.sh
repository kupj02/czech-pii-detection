#!/usr/bin/env bash
# Submit the experiment on MetaCentrum: per model zero-shot, LoRA training, and prediction with the adapter after it.
#   bash cluster/run_all_pbs.sh
#   MODELS="Qwen/Qwen3.5-2B" bash cluster/run_all_pbs.sh
set -euo pipefail
MODELS=${MODELS:-"Qwen/Qwen3.5-0.8B Qwen/Qwen3.5-2B Qwen/Qwen3.5-4B google/gemma-4-E4B-it"}
DATA=${DATA:-data}  # directory with train.jsonl, dev.jsonl and test.jsonl
RUNS=${RUNS:-runs}
BATCH=${BATCH:-"--batch-size 2 --accumulate 4"}  # effective batch 8; Gemma 4 E4B needs 1 x 8 on a 44 GB GPU
mkdir -p "$RUNS"

# submit NAME WALLTIME "python arguments" [more qsub options]
submit() { qsub -N "piicz-$1" -l walltime="$2" "${@:4}" -v ARGS="$3" cluster/metacentrum.pbs; }

for model in $MODELS; do
    name=$(basename "$model" | tr '[:upper:]' '[:lower:]')
    submit "$name-zeroshot" 12:00:00 "cluster/predict.py --model $model --data $DATA/test.jsonl --out $RUNS/$name-zeroshot.jsonl"
    train=$(submit "$name-train" 24:00:00 \
        "cluster/train_lora.py --model $model --train $DATA/train.jsonl --dev $DATA/dev.jsonl --out $RUNS/$name-lora $BATCH")
    submit "$name-lora" 12:00:00 \
        "cluster/predict.py --model $model --adapter $RUNS/$name-lora/adapter --data $DATA/test.jsonl --out $RUNS/$name-lora.jsonl" \
        -W "depend=afterok:$train"
done
