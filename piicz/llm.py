import json
import resource
import sys
import time
from collections.abc import Callable, Iterable, Iterator
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, PreTrainedModel, PreTrainedTokenizerBase

from .data import Doc, read
from .prompt import messages, parse

# the exact versions of the models on Hugging Face that every run loads
REVISIONS = {
    'Qwen/Qwen3.5-0.8B': '2fc06364715b967f1860aea9cf38778875588b17',
    'Qwen/Qwen3.5-2B': '15852e8c16360a2fea060d615a32b45270f8a8fc',
    'Qwen/Qwen3.5-4B': '851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a',
    'google/gemma-4-E4B-it': '4ecc2ba63bcac23ba4a767fc87025b1450f84c9c',
    'ufal/robeczech-base': '98c2170e7b81703dce391ed4c43ac31460a80b1c',
    'FacebookAI/xlm-roberta-base': 'e73636d4f797dec63c3081bb6ed5c7b0bb3f2089',
    'FacebookAI/xlm-roberta-large': 'c23d21b0620b635a76227c604d44e43a9f0ee389',
    'openai/privacy-filter': '7ffa9a043d54d1be65afb281eddf0ffbe629385b',
    'urchade/gliner_multi_pii-v1': '1fcf13e85f4eef5394e1fcd406cf2ca9ea82351d',
}


def device() -> str:
    return 'cuda' if torch.cuda.is_available() else 'mps' if torch.backends.mps.is_available() else 'cpu'


def device_name() -> str:
    return torch.cuda.get_device_name(0) if torch.cuda.is_available() else device()


def peak_memory_gb() -> float:
    """The most memory this process has held: on the GPU if there is one, otherwise RAM."""
    if torch.cuda.is_available():
        return torch.cuda.max_memory_allocated() / 2**30
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (2**30 if sys.platform == 'darwin' else 2**20)


def cost(documents: int, seconds: float) -> dict:
    """What a run cost: time per document, peak memory, and the hardware it ran on."""
    return {'documents': documents, 'seconds_per_document': round(seconds / documents, 3),
            'peak_memory_gb': round(peak_memory_gb(), 1), 'device': device_name(), 'threads': torch.get_num_threads()}


def load(name: str, adapter: str | None = None) -> tuple[PreTrainedModel, PreTrainedTokenizerBase]:
    """A causal LM with its tokenizer, optionally with a LoRA adapter merged in: bf16, or float32 on a CPU."""
    tokenizer = AutoTokenizer.from_pretrained(name, revision=REVISIONS.get(name))
    tokenizer.pad_token = tokenizer.pad_token or tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(
        name, revision=REVISIONS.get(name), dtype=torch.float32 if device() == 'cpu' else torch.bfloat16
    )
    if adapter:
        from peft import PeftModel

        model = PeftModel.from_pretrained(model, adapter).merge_and_unload()
    return model.to(device()), tokenizer


def prompt(tokenizer: PreTrainedTokenizerBase, text: str, shots: list[Doc] | None = None) -> str:
    """The chat prompt for one document, ending where the model's answer starts. Models with a thinking mode get it
    switched off; other chat templates ignore the flag."""
    chat = messages(text, shots)
    return tokenizer.apply_chat_template(chat, tokenize=False, add_generation_prompt=True, enable_thinking=False)


def end_of_answer(tokenizer: PreTrainedTokenizerBase) -> str:
    """What the chat template puts after an assistant message, e.g. <|im_end|> or <end_of_turn>."""
    chat = [{'role': 'user', 'content': 'x'}, {'role': 'assistant', 'content': 'y'}]
    rendered = tokenizer.apply_chat_template(chat, tokenize=False)
    return rendered[rendered.rindex('y') + 1 :].strip()


def extract(
    model: PreTrainedModel, tokenizer: PreTrainedTokenizerBase, docs: list[Doc], shots: list[Doc] | None = None,
    batch_size: int = 16, max_new_tokens: int = 1024,
) -> Iterator[dict]:
    """The model's answer for every document, read into spans. Greedy decoding; documents of similar length share a
    batch."""
    model.eval()
    ordered = sorted(docs, key=lambda d: len(d.text))
    with torch.inference_mode():
        for i in range(0, len(ordered), batch_size):
            batch = ordered[i : i + batch_size]
            prompts = [prompt(tokenizer, d.text, shots) for d in batch]
            # padding on the left, since generation continues from the right end of every row
            inputs = tokenizer(prompts, return_tensors='pt', padding=True, padding_side='left',
                               add_special_tokens=False).to(model.device)
            generated = model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False)
            answers = tokenizer.batch_decode(generated[:, inputs['input_ids'].shape[1] :], skip_special_tokens=True)
            for doc, answer in zip(batch, answers, strict=True):
                spans, unusable = parse(answer, doc.text)
                yield {'id': doc.id, 'spans': spans, 'unusable': unusable, 'output': answer}


def tag_files(
    detect: Callable[[list[Doc]], Iterable[dict]], paths: list[str], out: str, limit: int | None = None, **settings
) -> None:
    """Run a detector over every file of `paths`. The rows go to `<out>/<directory>-<file>.jsonl`, the time and
    memory they took to a `.cost.json` beside it."""
    for path in paths:
        docs = read(path)[:limit]
        target = Path(out, f'{Path(path).parent.name}-{Path(path).stem}.jsonl')
        target.parent.mkdir(parents=True, exist_ok=True)
        if torch.cuda.is_available():
            torch.cuda.reset_peak_memory_stats()
        started = time.time()
        with open(target, 'w', encoding='utf-8') as f:
            for row in detect(docs):
                f.write(json.dumps(row, ensure_ascii=False) + '\n')
                f.flush()  # finished rows survive a job that runs out of time
        target.with_suffix('.cost.json').write_text(json.dumps(cost(len(docs), time.time() - started) | settings, indent=2))
        print(f'{target}: {len(docs)} documents', flush=True)
