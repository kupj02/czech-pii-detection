# Download the models into HF_HOME. Run on a login node, which has internet; jobs then run offline.
import sys

from huggingface_hub import snapshot_download

MODELS = ['Qwen/Qwen3.5-0.8B', 'Qwen/Qwen3.5-2B', 'Qwen/Qwen3.5-4B', 'google/gemma-4-E4B-it']

for name in sys.argv[1:] or MODELS:
    print(name, '->', snapshot_download(name))
