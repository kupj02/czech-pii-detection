import argparse
import json
import re
from collections import Counter
from pathlib import Path

from .data import Doc, read, read_predictions
from .labels import LABELS
from .score import count, difference, evaluate_runs, summarize

SETS = {  # name -> (gold file, result file of a system, labels only partly annotated)
    'test': ('data/v3/test.jsonl', 'v3-test.jsonl', False),
    'real invoices': ('data/external/invoices-real.jsonl', 'external-all.jsonl', True),
    'OCR invoices': ('data/external/invoices-rendered.jsonl', 'external-all.jsonl', True),
    'CNEC': ('data/external/cnec.jsonl', 'external-all.jsonl', True),
    'WikiANN': ('data/external/wikiann.jsonl', 'external-wikiann.jsonl', True),
}


def systems(runs: Path) -> dict[str, list[Path]]:
    """Result directories grouped into systems: the runs of one system differ only in the seed."""
    groups: dict[str, list[Path]] = {}
    for directory in sorted(p for p in runs.iterdir() if p.is_dir()):
        groups.setdefault(re.sub(r'-seed\d+$', '', directory.name), []).append(directory)
    return groups


# how many rows a finished result file has
EXPECTED = {'v3-test.jsonl': 'data/v3/test.jsonl', 'external-all.jsonl': 'data/external/all.jsonl',
            'external-wikiann.jsonl': 'data/external/wikiann.jsonl'}
LINES = {file: len(Path(gold).read_text(encoding='utf-8').splitlines()) for file, gold in EXPECTED.items()}


def finished(directories: list[Path], file: str) -> list[Path]:
    paths = [d / file for d in directories]
    return [p for p in paths if p.exists() and len(p.read_text(encoding='utf-8').splitlines()) == LINES[file]]


def scores(docs: list[Doc], directories: list[Path], file: str, partial: bool) -> dict | None:
    done = finished(directories, file)
    if not done:
        return None
    labels = {s.label for d in docs for s in d.spans} if partial else None
    return evaluate_runs(docs, [read_predictions(path) for path in done], labels=labels) | {'runs': len(done)}


def cell(score: dict, digits: int = 3) -> str:
    """Mean, and for several seeds also the standard deviation and the lowest and highest seed."""
    text = f'{score["mean"]:.{digits}f}'
    if score['min'] == score['max']:
        return text
    return f'{text} ± {score["sd"]:.{digits}f} ({score["min"]:.{digits}f}–{score["max"]:.{digits}f})'


def table(title: str, header: list[str], rows: list[list[str]]) -> None:
    print(f'\n### {title}\n\n| ' + ' | '.join(header) + ' |\n|' + '---|' * len(header))
    for row in rows:
        print('| ' + ' | '.join(row) + ' |')


LLMS = ('qwen3.5-0.8b', 'qwen3.5-2b', 'qwen3.5-4b', 'gemma-4-e4b-it')
ENCODERS = ('robeczech', 'xlm-r-base', 'xlm-r-large')


def planned() -> list[tuple[str, str, str]]:
    """The comparisons fixed before the results: (test set, system A, system B), each reported as A minus B."""
    pairs = [('test', 'qwen3.5-2b-lora', 'xlm-r-large'), ('test', 'gemma-4-e4b-it-lora', 'xlm-r-large')]
    pairs += [('test', f'{m}-lora', f'{m}-{other}') for m in LLMS for other in ('zeroshot', 'fewshot')]
    pairs += [('test', f'{m}+{kind}', m) for m in (*(f'{x}-lora' for x in LLMS), *ENCODERS) for kind in ('patterns', 'checks')]
    pairs += [('test', f'{a}-n{n}', f'{b}-n{n}') for n in (200, 1000, 5000)
              for a, b in (('qwen3.5-2b-lora', 'xlm-r-large'), ('qwen3.5-2b-lora', 'robeczech'))]
    for set_name in ('real invoices', 'OCR invoices', 'CNEC', 'WikiANN'):
        pairs += [(set_name, llm, enc) for llm in ('qwen3.5-2b-lora', 'gemma-4-e4b-it-lora') for enc in ('xlm-r-large', 'robeczech')]
    for set_name in ('CNEC', 'WikiANN'):
        pairs += [(set_name, f'{m}-cnec', m) for m in ('qwen3.5-2b-lora', 'robeczech', 'xlm-r-large')]
    return pairs


def compare(groups: dict[str, list[Path]], gold: dict[str, list[Doc]]) -> None:
    rows = []
    for set_name, a, b in planned():
        _, file, partial = SETS[set_name]
        runs_a, runs_b = finished(groups.get(a, []), file), finished(groups.get(b, []), file)
        if not runs_a or not runs_b:
            rows.append([set_name, a, b, 'not finished', '', ''])
            continue
        docs = gold[set_name]
        labels = {sp.label for d in docs for sp in d.spans} if partial else None
        d = difference(docs, [read_predictions(x) for x in runs_a], [read_predictions(x) for x in runs_b], labels=labels)
        cells = []
        for name in ('micro_f1', 'leak_rate', 'over_mask_rate'):
            low, high = d[name]['ci95']
            cells.append(f'{d[name]["difference"]:+.3f} ({low:+.3f} to {high:+.3f}){"" if low <= 0 <= high else " *"}')
        rows.append([set_name, f'{a} ({len(runs_a)})', f'{b} ({len(runs_b)})', *cells])
    table('Planned comparisons: A minus B, means over seeds (number of seeds in brackets), 95 % paired bootstrap '
          'interval, * where it excludes 0', ['Set', 'A', 'B', 'F1', 'Leak', 'Over-masking'], rows)


def main() -> None:
    parser = argparse.ArgumentParser(description='Every table of the final run as Markdown, from the result files.')
    parser.add_argument('--runs', default='runs/final')
    parser.add_argument('--train', default='data/v3/train.jsonl')
    args = parser.parse_args()
    groups = systems(Path(args.runs))
    gold = {name: read(path) for name, (path, _, _) in SETS.items()}

    # the test set, also split into its two parts and restricted to texts that share no value with training texts
    test = gold['test']
    trained_on = {pair for d in read(args.train) for pair in d.entities()}
    parts = {
        'all': test, 'OpenPII part': [d for d in test if d.source == 'openpii'],
        'unseen layouts': [d for d in test if d.source != 'openpii'],
        'no value shared with training': [d for d in test if not set(d.entities()) & trained_on],
    }
    rows = []
    for name, directories in groups.items():
        s = scores(test, directories, 'v3-test.jsonl', False)
        if not s:
            continue
        low, high = s['micro_f1']['ci95']
        answers = [path.read_text(encoding='utf-8').splitlines() for path in finished(directories, 'v3-test.jsonl')]
        unusable = [sum(json.loads(line).get('unusable', 0) for line in run) for run in answers]
        split = [scores(docs, directories, 'v3-test.jsonl', False)['micro_f1'] for docs in list(parts.values())[1:]]
        rows.append([name, str(s['runs']), cell(s['micro_f1']), f'{low:.3f}–{high:.3f}', cell(s['leak_rate']),
                     cell(s['entity_leak_rate']), cell(s['over_mask_rate']), cell(s['collateral_rate'], 4),
                     f'{sum(unusable) / len(unusable):.0f}', *(f'{x["mean"]:.3f}' for x in split)])
    table(f'Test set ({len(test)} documents; mean ± standard deviation over seeds, lowest and highest seed in brackets)',
          ['System', 'Seeds', 'F1', '95 % CI of the mean', 'Leak, mentions', 'Leak, entities', 'Over-masking',
           'Other text hidden', 'Unusable items', *(f'F1 {name} ({len(docs)})' for name, docs in list(parts.items())[1:])],
          rows)

    # F1 per label on the test set
    rows = []
    for name, directories in groups.items():
        files = finished(directories, 'v3-test.jsonl')
        if files:
            per_run = [summarize(sum((count(d, p.get(d.id, [])) for d in test), Counter()))['labels']
                       for p in map(read_predictions, files)]
            rows.append([name, *(f'{sum(r.get(label, {}).get("f1", 0.0) for r in per_run) / len(per_run):.2f}' for label in LABELS)])
    table('F1 per label on the test set (mean over seeds)', ['System', *LABELS], rows)

    # text unlike the training data
    for set_name in list(SETS)[1:]:
        _, file, partial = SETS[set_name]
        rows = []
        for name, directories in groups.items():
            s = scores(gold[set_name], directories, file, partial)
            if s:
                rows.append([name, str(s['runs']), cell(s['micro_f1']), cell(s['leak_rate']), cell(s['over_mask_rate'])])
        table(f'{set_name} ({len(gold[set_name])} documents, scored on the labels the set annotates)',
              ['System', 'Seeds', 'F1', 'Leak', 'Over-masking'], rows)

    # cost and training records
    rows = []
    for name, directories in groups.items():
        costs = [json.loads(p.read_text()) for d in directories for p in [d / 'v3-test.cost.json'] if p.exists()]
        trains = [json.loads(p.read_text()) for d in directories for p in [d / 'train.json'] if p.exists()]
        if costs:
            rows.append([
                name, f'{sum(c["seconds_per_document"] for c in costs) / len(costs):.3f}',
                f'{max(c["peak_memory_gb"] for c in costs):.1f}', ', '.join(sorted({c['device'] for c in costs})),
                ' / '.join(f'{t["minutes"]:.0f}' for t in trains) or '–',
                ' / '.join(f'{t["best_step"]} of {t["steps"]}' for t in trains) or '–',
                ' / '.join(f'{t["dev_f1"]:.3f}' for t in trains) or '–',
            ])
    table('Cost: prediction on the test set, and training per seed',
          ['System', 'Seconds per document', 'Peak memory, GB', 'Device', 'Training minutes', 'Chosen step',
           'Development F1 at that step'], rows)
    compare(groups, gold)


if __name__ == '__main__':
    main()
