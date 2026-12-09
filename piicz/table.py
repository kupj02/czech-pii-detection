import argparse
import json
from pathlib import Path

from .data import Span, read
from .score import evaluate


def main() -> None:
    parser = argparse.ArgumentParser(description='A Markdown table of results for several prediction files.')
    parser.add_argument('gold')
    parser.add_argument('predictions', nargs='+')
    parser.add_argument('--annotated-only', action='store_true',
                        help='score detection only on the labels the gold file annotates (external test sets)')
    args = parser.parse_args()

    docs = read(args.gold)
    sources = sorted({d.source.split(':')[0] for d in docs})
    labels = {s.label for d in docs for s in d.spans} if args.annotated_only else None
    print('| System | F1 | 95 % CI | Span F1 | Leak | Over-masking | Unusable | ' + ' | '.join(f'F1 {s}' for s in sources) + ' |')
    print('|---|---|---|---|---|---|---|' + '---|' * len(sources))
    for path in args.predictions:
        with open(path, encoding='utf-8') as f:
            rows = [json.loads(line) for line in f]
        predictions = {row['id']: [Span(*s) for s in row['spans']] for row in rows}
        r = evaluate(docs, predictions, labels=labels)
        low, high = r['micro_f1_ci95']
        parts = [evaluate([d for d in docs if d.source.split(':')[0] == s], predictions, 1, labels=labels) for s in sources]
        print(f'| {Path(path).stem} | {r["micro"]["f1"]:.3f} | {low:.3f}–{high:.3f} | {r["span"]["f1"]:.3f} | {r["leak_rate"]:.3f} | '
              f'{r["over_mask_rate"]:.3f} | {sum(row.get("unusable", 0) for row in rows)} | '
              + ' | '.join(f'{p["micro"]["f1"]:.3f}' for p in parts) + ' |')


if __name__ == '__main__':
    main()
