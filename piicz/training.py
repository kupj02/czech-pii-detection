import math
import tempfile
import time
from pathlib import Path

import torch
import transformers
from transformers import Trainer

from . import llm


def schedule(examples: int, batch: int, epochs: float, min_steps: int) -> dict:
    """Trainer settings for a run of `epochs` over the data, but of at least `min_steps` optimisation steps. The
    run is scored on development documents ten times along the way and ends with the checkpoint whose F1 was
    highest, so a budget that is too long for a small training set does no harm."""
    steps = max(min_steps, math.ceil(examples / batch * epochs))
    every = max(1, steps // 10)
    return {
        'max_steps': steps, 'eval_strategy': 'steps', 'eval_steps': every, 'save_strategy': 'steps',
        'save_steps': every, 'save_total_limit': 1, 'load_best_model_at_end': True,
        'metric_for_best_model': 'eval_f1', 'greater_is_better': True,
        'output_dir': tempfile.mkdtemp(prefix='checkpoints-'), 'report_to': 'none', 'logging_steps': 50,
    }  # fmt: skip


def outcome(trainer: Trainer, started: float) -> dict:
    """What a finished run records about itself."""
    best = trainer.state.best_model_checkpoint
    return {
        'steps': trainer.state.max_steps, 'best_step': int(Path(best).name.split('-')[-1]) if best else None,
        'dev_f1': trainer.state.best_metric, 'minutes': round((time.time() - started) / 60, 1),
        'device': llm.device_name(), 'transformers': transformers.__version__, 'torch': torch.__version__,
    }  # fmt: skip
