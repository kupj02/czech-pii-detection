import argparse
from pathlib import Path

from .data import read, read_predictions
from .score import difference


def main() -> None:
    parser = argparse.ArgumentParser(description='Differences between a reference system and others, with intervals.')
    parser.add_argument('gold')
    parser.add_argument('reference')
    parser.add_argument('others', nargs='+')
    parser.add_argument('--annotated-only', action='store_true',
                        help='score detection only on the labels the gold file annotates (external test sets)')
    args = parser.parse_args()

    docs = read(args.gold)
    labels = {s.label for d in docs for s in d.spans} if args.annotated_only else None
    reference = read_predictions(args.reference)
    print(f'Reference: {Path(args.reference).stem}. Each cell: other minus reference, 95 % interval, * if it excludes 0.')
    print('| System | F1 | Leak | Over-masking |')
    print('|---|---|---|---|')
    for path in args.others:
        d = difference(docs, read_predictions(path), reference, labels=labels)
        cells = []
        for name in ('micro_f1', 'leak_rate', 'over_mask_rate'):
            low, high = d[name]['ci95']
            cells.append(f'{d[name]["difference"]:+.3f} ({low:+.3f} to {high:+.3f}){"" if low <= 0 <= high else " *"}')
        print(f'| {Path(path).stem} | ' + ' | '.join(cells) + ' |')


if __name__ == '__main__':
    main()
