import argparse

from piicz import llm
from piicz.data import read
from piicz.prompt import worked_examples


def main() -> None:
    parser = argparse.ArgumentParser(description='Extract identifiers with a base model, with worked examples in '
                                                 'the prompt, or with a LoRA adapter.')
    parser.add_argument('--model', required=True)
    parser.add_argument('--adapter', help='directory of a LoRA adapter; without it the base model runs untuned')
    parser.add_argument('--data', nargs='+', default=['data/v3/test.jsonl'])
    parser.add_argument('--out', required=True, help='directory for one result file per data file')
    parser.add_argument('--shots', type=int, default=0, help='worked examples in the prompt, taken from --shots-from')
    parser.add_argument('--shots-from', default='data/v3/train.jsonl')
    parser.add_argument('--batch-size', type=int, default=16)
    parser.add_argument('--max-new-tokens', type=int, default=1024)
    parser.add_argument('--limit', type=int, help='use only the first N documents of every file')
    args = parser.parse_args()

    model, tokenizer = llm.load(args.model, args.adapter)
    print('device:', llm.device_name(), flush=True)
    shots = worked_examples(read(args.shots_from), args.shots) if args.shots else None
    llm.tag_files(
        lambda docs: llm.extract(model, tokenizer, docs, shots, args.batch_size, args.max_new_tokens),
        args.data, args.out, args.limit, batch_size=args.batch_size,
    )


if __name__ == '__main__':
    main()
