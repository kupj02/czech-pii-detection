import argparse
import json

from .data import Span, read
from .score import evaluate


def main() -> None:
    parser = argparse.ArgumentParser(
        description='Score a predictions file against gold documents, overall and per data source.'
    )
    parser.add_argument('gold')
    parser.add_argument('predictions')
    parser.add_argument('--out', help='write the full result as JSON')
    args = parser.parse_args()

    docs = read(args.gold)
    with open(args.predictions, encoding='utf-8') as f:
        rows = [json.loads(line) for line in f]
    predictions = {row['id']: [Span(*s) for s in row['spans']] for row in rows}
    groups = {'all': docs} | {
        source: [d for d in docs if d.source.split(':')[0] == source]
        for source in sorted({d.source.split(':')[0] for d in docs})
    }
    results = {name: evaluate(group, predictions) for name, group in groups.items()}
    results['unusable_items'] = sum(row.get('unusable', 0) for row in rows)

    for name, r in results.items():
        if name == 'unusable_items':
            continue
        print(f'\n== {name}: {len(groups[name])} documents')
        print(f'{"label":<16}{"P":>7}{"R":>7}{"F1":>7}{"n":>7}')
        for label, v in (r['labels'] | {'micro': r['micro']}).items():
            print(f'{label:<16}{v["precision"]:>7.3f}{v["recall"]:>7.3f}{v["f1"]:>7.3f}{v["support"]:>7}')
        for key in ('micro_f1', 'leak_rate', 'over_mask_rate'):
            value = r['micro']['f1'] if key == 'micro_f1' else r[key]
            low, high = r[f'{key}_ci95']
            print(f'{key:<16}{value:>7.3f}   95% CI [{low:.3f}, {high:.3f}]')
    print(f'\nunusable items in model output: {results["unusable_items"]}')
    if args.out:
        with open(args.out, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2)


if __name__ == '__main__':
    main()
