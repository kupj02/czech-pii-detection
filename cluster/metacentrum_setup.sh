#!/usr/bin/env bash
# One-time setup on a MetaCentrum frontend: a Python environment next to the repository.
#   bash -l cluster/metacentrum_setup.sh
set -euo pipefail
cd "$(dirname "$0")/.."
module add mambaforge
export TMPDIR="$PWD/.tmp" PIP_CACHE_DIR="$PWD/.tmp/pip"  # /tmp on a frontend holds only about 1 GB
mkdir -p "$TMPDIR"
[ -x .venv/bin/python ] || mamba create -y -q -p ./.venv python=3.11 pip
# the versions the scripts were tested with
.venv/bin/pip install -q torch==2.15.0 transformers==5.26.0 peft==0.22.0 accelerate
.venv/bin/python -c "import torch, transformers, peft; print('torch', torch.__version__, '| transformers', transformers.__version__, '| peft', peft.__version__)"
rm -rf "$TMPDIR"
