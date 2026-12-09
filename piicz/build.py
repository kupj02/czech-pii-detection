import argparse
import hashlib
import json
import random
from collections import Counter

from . import mf, openpii, templates
from .data import Doc, Span, write
from .names import held_out
from .world import World


def bucket(key: str, buckets: int) -> int:
    return int(hashlib.sha1(key.encode()).hexdigest(), 16) % buckets


def generated(families: dict, n: int, split: str, companies: list[tuple[str, str]], test: bool = False) -> list[Doc]:
    docs = []
    for i in range(n):
        name = list(families)[i % len(families)]
        doc = families[name](World(f'{split}-{name}-{i}', companies, test_names=test))
        docs.append(Doc(f'gen-{split}-{i}', doc.text, sorted(Span(*s) for s in doc.spans), 'cs', f'generated:{name}'))
    return docs


def main() -> None:
    parser = argparse.ArgumentParser(description='Build train.jsonl, dev.jsonl and test.jsonl from Czech OpenPII and '
                                                 'generated documents.')
    parser.add_argument('--openpii', default='data/raw/openpii-validation.jsonl', help='texts for training')
    parser.add_argument('--openpii-test', default='data/raw/openpii-train.jsonl', help='another file, for the test')
    parser.add_argument('--suppliers', default='data/raw/mf-faktury.csv', help='Ministry of Finance invoice records')
    parser.add_argument('--openpii-test-size', type=int, default=1000)
    parser.add_argument('--generated-train', type=int, default=4000)
    parser.add_argument('--generated-test', type=int, default=600)
    parser.add_argument('--out', default='data/v3')
    args = parser.parse_args()

    rng, audit = random.Random(0), Counter()
    splits: dict[str, list[Doc]] = {'train': [], 'dev': [], 'test': []}
    texts = set()
    for row in openpii.rows(args.openpii):
        texts.add(row['source_text'])
        doc = openpii.with_valid_ids(openpii.convert(row), rng, audit)
        part = bucket(doc.id, 100)  # 85 % train, 5 % dev; the remaining 10 % were the pilot's test set and stay unused
        if part >= 10:
            splits['dev' if part < 15 else 'train'].append(doc)
    # the test texts come from a file of OpenPII that no earlier run has read: those with the smallest hash of the id
    fresh = [row for row in openpii.rows(args.openpii_test) if row['source_text'] not in texts]
    fresh.sort(key=lambda row: hashlib.sha1(str(row['uid']).encode()).hexdigest())
    splits['test'] += [openpii.with_valid_ids(openpii.convert(row), rng, audit) for row in fresh[: args.openpii_test_size]]

    # real companies with a valid IČO; a fifth of them, and a quarter of the names of people, are kept for the test
    companies, supplier_audit = mf.suppliers(args.suppliers)
    seen = sorted((ico, name) for ico, name in companies.items() if bucket(ico, 5) != 0)
    unseen = sorted((ico, name) for ico, name in companies.items() if bucket(ico, 5) == 0)
    splits['train'] += generated(templates.TRAIN, args.generated_train, 'train', seen)
    splits['dev'] += generated(templates.TRAIN, args.generated_train // 20, 'dev', seen)
    splits['test'] += generated(templates.TEST, args.generated_test, 'final', unseen, test=True)

    stats = {'id_audit': {f'{label} {"valid" if ok else "invalid"}': n for (label, ok), n in sorted(audit.items())}}
    stats['suppliers'] = dict(supplier_audit) | {'train companies': len(seen), 'test companies': len(unseen)}
    stats['openpii'] = {'texts in the training file': len(texts), 'unread texts in the test file': len(fresh)}
    for name, docs in splits.items():
        random.Random(0).shuffle(docs)
        write(f'{args.out}/{name}.jsonl', docs)
        stats[name] = {
            'documents': len(docs),
            'sources': dict(Counter(d.source for d in docs).most_common()),
            'mentions': dict(Counter(s.label for d in docs for s in d.spans).most_common()),
        }
    # a person in a generated test document must not carry a surname that training documents use
    surnames = {
        name: {d.text[s.start : s.end].split()[-1] for d in docs if d.source != 'openpii' for s in d.spans if s.label == 'PERSON'}
        for name, docs in splits.items()
    }
    stats['checks'] = {
        'test surnames also in training documents': len(surnames['test'] & (surnames['train'] | surnames['dev'])),
        'test surnames not kept for the test': sum(not held_out(s) for s in surnames['test']),
        'test texts also in train or dev': len({d.text for d in splits['test']} & {d.text for d in splits['train'] + splits['dev']}),
    }
    with open(f'{args.out}/stats.json', 'w', encoding='utf-8') as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
