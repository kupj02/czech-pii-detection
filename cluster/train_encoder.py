import argparse
import json
import time
from pathlib import Path

import torch
from transformers import (
    AutoModelForTokenClassification,
    AutoTokenizer,
    DataCollatorForTokenClassification,
    Trainer,
    TrainingArguments,
)

from piicz import llm
from piicz.data import Doc, read
from piicz.tagging import TAGS, dev_f1, tag, windows
from piicz.training import outcome, schedule


def main() -> None:
    parser = argparse.ArgumentParser(description='Fine-tune an encoder as a token classifier and tag the test files.')
    parser.add_argument('--model', required=True)
    parser.add_argument('--train', default='data/v3/train.jsonl')
    parser.add_argument('--dev', default='data/v3/dev.jsonl')
    parser.add_argument('--test', nargs='*', default=[], help='files to tag with the trained model')
    parser.add_argument('--out', required=True)
    parser.add_argument('--epochs', type=float, default=3)
    parser.add_argument('--min-steps', type=int, default=1500, help='train at least this long, also on little data')
    parser.add_argument('--lr', type=float, default=5e-5)
    parser.add_argument('--batch-size', type=int, default=16)
    parser.add_argument('--seed', type=int, default=0)
    parser.add_argument('--limit', type=int, help='train on the first N documents only; the files are shuffled')
    parser.add_argument('--dev-limit', type=int, default=200, help='development documents the checkpoint is chosen on')
    parser.add_argument('--source', default='', help="train only on documents from 'openpii' or 'generated'")
    parser.add_argument('--save-model', action='store_true', help='keep the trained model in the output directory')
    args = parser.parse_args()

    revision = llm.REVISIONS.get(args.model)
    tokenizer = AutoTokenizer.from_pretrained(args.model, revision=revision)
    model = AutoModelForTokenClassification.from_pretrained(
        args.model, revision=revision, num_labels=len(TAGS), id2label=dict(enumerate(TAGS)),
        label2id={t: i for i, t in enumerate(TAGS)},
    )

    def examples(docs: list[Doc]) -> list[dict]:
        return [{k: v for k, v in w.items() if k != 'offsets'} for doc in docs for w in windows(doc, tokenizer)]

    train = examples([d for d in read(args.train) if d.source.startswith(args.source)][: args.limit])
    dev = examples(read(args.dev)[: args.dev_limit])
    settings = schedule(len(train), args.batch_size, args.epochs, args.min_steps)
    trainer = Trainer(
        model=model,
        train_dataset=train,
        eval_dataset=dev,
        data_collator=DataCollatorForTokenClassification(tokenizer),
        compute_metrics=dev_f1,
        args=TrainingArguments(
            **settings, learning_rate=args.lr, seed=args.seed, per_device_train_batch_size=args.batch_size,
            per_device_eval_batch_size=4 * args.batch_size, warmup_steps=int(0.06 * settings['max_steps']),
            fp16=torch.cuda.is_available(),
        ),
    )
    started = time.time()
    trainer.train()
    record = vars(args) | outcome(trainer, started) | {
        'train_windows': len(train), 'dev_windows': len(dev), 'parameters': sum(p.numel() for p in model.parameters()),
    }
    Path(args.out).mkdir(parents=True, exist_ok=True)
    Path(args.out, 'train.json').write_text(json.dumps(record, indent=2))
    print(json.dumps(record, indent=2))
    if args.save_model:
        trainer.save_model(args.out)
        tokenizer.save_pretrained(args.out)
    llm.tag_files(lambda docs: tag(model, tokenizer, docs), args.test, args.out)


if __name__ == '__main__':
    main()
