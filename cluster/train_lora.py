import argparse
import json
import time
from pathlib import Path

from peft import LoraConfig, get_peft_model
from transformers import DataCollatorForSeq2Seq, Trainer, TrainingArguments

from piicz import llm
from piicz.data import Doc, Span, read
from piicz.prompt import target
from piicz.score import micro_f1
from piicz.training import outcome, schedule


def encode(doc: Doc, tokenizer, end: str) -> dict:
    # prompt tokens are labelled -100, so the loss covers only the answer the model has to learn to write
    question = tokenizer(llm.prompt(tokenizer, doc.text), add_special_tokens=False)['input_ids']
    answer = tokenizer(target(doc) + end, add_special_tokens=False)['input_ids']
    return {'input_ids': question + answer, 'attention_mask': [1] * len(question + answer),
            'labels': [-100] * len(question) + answer}


def encoded(docs: list[Doc], tokenizer, max_length: int) -> list[dict]:
    """Training examples; a document that does not fit is left out, since cutting it would cut the answer too."""
    examples = [encode(doc, tokenizer, llm.end_of_answer(tokenizer)) for doc in docs]
    fitting = [e for e in examples if len(e['input_ids']) <= max_length]
    print(f'{len(fitting)} examples, {len(examples) - len(fitting)} longer than {max_length} tokens left out')
    return fitting


class ExtractionTrainer(Trainer):
    """A Trainer whose evaluation also extracts from the development documents, so that a run is selected by the F1
    it will be scored with, not by its loss."""

    def __init__(self, *args, dev_docs: list[Doc], tokenizer, **kwargs):
        super().__init__(*args, **kwargs)
        self.dev_docs, self.chat_tokenizer = dev_docs, tokenizer

    def evaluate(self, *args, **kwargs) -> dict[str, float]:
        metrics = super().evaluate(*args, **kwargs)
        rows = llm.extract(self.model, self.chat_tokenizer, self.dev_docs, max_new_tokens=512)
        metrics['eval_f1'] = micro_f1(self.dev_docs, {row['id']: [Span(*s) for s in row['spans']] for row in rows})
        self.log({'eval_f1': metrics['eval_f1']})
        return metrics


def main() -> None:
    parser = argparse.ArgumentParser(description='Fine-tune a causal LM with LoRA to extract identifiers as JSON, '
                                                 'then extract them from the test files.')
    parser.add_argument('--model', required=True)
    parser.add_argument('--train', default='data/v3/train.jsonl')
    parser.add_argument('--dev', default='data/v3/dev.jsonl')
    parser.add_argument('--test', nargs='*', default=[], help='files to tag with the trained model')
    parser.add_argument('--out', required=True)
    parser.add_argument('--epochs', type=float, default=2)
    parser.add_argument('--min-steps', type=int, default=600, help='train at least this long, also on little data')
    parser.add_argument('--lr', type=float, default=2e-4)
    parser.add_argument('--rank', type=int, default=16)
    parser.add_argument('--batch-size', type=int, default=8)
    parser.add_argument('--accumulate', type=int, default=1, help='gradient accumulation steps')
    parser.add_argument('--max-length', type=int, default=1536)
    parser.add_argument('--seed', type=int, default=0)
    parser.add_argument('--limit', type=int, help='train on the first N documents only; the files are shuffled')
    parser.add_argument('--dev-limit', type=int, default=200, help='development documents the checkpoint is chosen on')
    parser.add_argument('--source', default='', help="train only on documents from 'openpii' or 'generated'")
    args = parser.parse_args()

    model, tokenizer = llm.load(args.model)
    model = get_peft_model(model, LoraConfig(r=args.rank, lora_alpha=2 * args.rank, lora_dropout=0.05,
                                             target_modules='all-linear', task_type='CAUSAL_LM'))
    train = encoded([d for d in read(args.train) if d.source.startswith(args.source)][: args.limit], tokenizer,
                    args.max_length)
    dev_docs = read(args.dev)[: args.dev_limit]
    dev = encoded(dev_docs, tokenizer, args.max_length)

    settings = schedule(len(train), args.batch_size * args.accumulate, args.epochs, args.min_steps)
    trainer = ExtractionTrainer(
        dev_docs=dev_docs,
        tokenizer=tokenizer,
        model=model,
        train_dataset=train,
        eval_dataset=dev,
        data_collator=DataCollatorForSeq2Seq(tokenizer, padding=True, label_pad_token_id=-100),
        args=TrainingArguments(
            **settings, learning_rate=args.lr, seed=args.seed, per_device_train_batch_size=args.batch_size,
            per_device_eval_batch_size=2 * args.batch_size, gradient_accumulation_steps=args.accumulate,
            lr_scheduler_type='cosine', warmup_steps=int(0.03 * settings['max_steps']), bf16=llm.device() == 'cuda',
        ),
    )
    started = time.time()
    trainer.train()
    record = vars(args) | outcome(trainer, started) | {
        'train_documents': len(train), 'dev_documents': len(dev),
        'trainable_parameters': sum(p.numel() for p in model.parameters() if p.requires_grad),
    }
    Path(args.out).mkdir(parents=True, exist_ok=True)
    Path(args.out, 'train.json').write_text(json.dumps(record, indent=2))
    print(json.dumps(record, indent=2))
    model.save_pretrained(f'{args.out}/adapter')
    llm.tag_files(lambda docs: llm.extract(model, tokenizer, docs), args.test, args.out, batch_size=16)


if __name__ == '__main__':
    main()
