import argparse
from collections import Counter, defaultdict

from .data import read, read_predictions
from .labels import MASK


def main() -> None:
    parser = argparse.ArgumentParser(description='Where a system leaks, over-masks and mislabels, with examples.')
    parser.add_argument('gold')
    parser.add_argument('predictions')
    parser.add_argument('--examples', type=int, default=3)
    args = parser.parse_args()

    predicted = read_predictions(args.predictions)
    leaks, over, wrong_type = defaultdict(list), defaultdict(list), Counter()
    for doc in read(args.gold):
        spans = predicted.get(doc.id, [])
        hidden = {i for s in spans if s.label in MASK for i in range(s.start, s.end)}
        for gold in doc.spans:
            chars = set(range(gold.start, gold.end))
            context = doc.text[max(0, gold.start - 30) : gold.end + 15].replace('\n', ' ')
            covering = sorted({s.label for s in spans if s.start < gold.end and gold.start < s.end})
            kind = doc.source.split(':')[-1]
            if gold.label in MASK and not chars <= hidden:
                leaks[gold.label, kind].append(context)
            if gold.label not in MASK and chars & hidden:
                over[gold.label, '+'.join(c for c in covering if c in MASK)].append(context)
            if covering and gold.label not in covering:
                wrong_type[gold.label, '+'.join(covering)] += 1

    for title, groups in (('LEAKED (label, kind of document)', leaks), ('OVER-MASKED (label, hidden as)', over)):
        print(f'\n{title}: {sum(map(len, groups.values()))}')
        for key, contexts in sorted(groups.items(), key=lambda item: -len(item[1])):
            print(f'  {len(contexts):>4}  {key[0]} / {key[1]}')
            for context in contexts[: args.examples]:
                print(f'          …{context}…')
    print(f'\nFOUND UNDER ANOTHER LABEL (gold -> predicted): {sum(wrong_type.values())}')
    for (gold, got), n in wrong_type.most_common(12):
        print(f'  {n:>4}  {gold} -> {got}')


if __name__ == '__main__':
    main()
