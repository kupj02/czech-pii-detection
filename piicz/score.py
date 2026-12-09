from collections import Counter

import numpy as np

from .data import Doc, Span
from .labels import MASK

Runs = list[dict[str, list[Span]]]  # the predictions of one system from several training seeds
# the counts behind the headline numbers
TOTALS = ('tp', 'fp', 'fn', 'to_mask', 'leaked', 'to_keep', 'over_masked', 'entities', 'entities_leaked', 'other',
          'other_hidden')


def count(doc: Doc, predicted: list[Span], labels: set[str] | None = None) -> Counter:
    """One document's contribution to the totals.

    Detection is scored on distinct (label, value) pairs: a pair is a true positive when the detector found the same
    value with the same label. The span counts are the usual NER measure: a predicted span is right when its
    position and label both match.

    Masking ignores the label. A mention to mask is leaked if any character of it stays visible; an entity, that is
    a distinct value, is leaked if any of its mentions is. A mention to keep is over-masked if any character of it
    is hidden. Of the remaining text, the characters that are hidden without reason are counted as well.

    `labels` limits detection scores to the labels a test set annotates; masking is still judged on every prediction.
    """
    c = Counter()
    scored = [s for s in predicted if labels is None or s.label in labels]
    gold, found = set(doc.entities()), {(s.label, doc.text[s.start : s.end]) for s in scored}
    for kind, pairs in (('tp', gold & found), ('fp', found - gold), ('fn', gold - found)):
        for label, _ in pairs:
            c[kind, label] += 1
    gold_spans, found_spans = set(doc.spans), set(scored)
    c.update(span_tp=len(gold_spans & found_spans), span_fp=len(found_spans - gold_spans),
             span_fn=len(gold_spans - found_spans))

    hidden = {i for s in predicted if s.label in MASK for i in range(s.start, s.end)}
    leaked_values = set()
    for s in doc.spans:
        chars = set(range(s.start, s.end))
        if s.label in MASK:
            c['to_mask'] += 1
            if not chars <= hidden:
                c['leaked'] += 1
                leaked_values.add(doc.text[s.start : s.end])
        else:
            c['to_keep'] += 1
            c['over_masked'] += bool(chars & hidden)
    c['entities'] = len({doc.text[s.start : s.end] for s in doc.spans if s.label in MASK})
    c['entities_leaked'] = len(leaked_values)
    annotated = {i for s in doc.spans for i in range(s.start, s.end)}
    other = {i for i, ch in enumerate(doc.text) if not ch.isspace()} - annotated
    c.update(other=len(other), other_hidden=len(other & hidden))
    return c


def prf(tp: int, fp: int, fn: int) -> dict[str, float]:
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return {'precision': p, 'recall': r, 'f1': 2 * p * r / (p + r) if p + r else 0.0, 'support': tp + fn}


def totals(c: Counter) -> list[int]:
    """The counts of `TOTALS`, with the detection counts summed over labels."""
    by_kind = Counter()
    for key, n in c.items():
        by_kind[key[0] if isinstance(key, tuple) else key] += n
    return [by_kind[name] for name in TOTALS]


def headline(t) -> dict[str, float]:
    """The numbers every table reports, from a row of `TOTALS`."""
    tp, fp, fn, to_mask, leaked, to_keep, over_masked, entities, entities_leaked, other, other_hidden = map(float, t)
    return {
        'micro_f1': 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else 0.0,
        'leak_rate': leaked / to_mask if to_mask else 0.0,
        'entity_leak_rate': entities_leaked / entities if entities else 0.0,
        'over_mask_rate': over_masked / to_keep if to_keep else 0.0,
        'collateral_rate': other_hidden / other if other else 0.0,
    }


def summarize(c: Counter) -> dict:
    labels = sorted({key[1] for key in c if isinstance(key, tuple)})
    per_label = {label: prf(c['tp', label], c['fp', label], c['fn', label]) for label in labels}
    total = [sum(c[kind, label] for label in labels) for kind in ('tp', 'fp', 'fn')]
    return {
        'labels': per_label,
        'micro': prf(*total),
        'span': prf(c['span_tp'], c['span_fp'], c['span_fn']),
        'macro_f1': sum(v['f1'] for v in per_label.values()) / len(per_label) if per_label else 0.0,
    } | {name: value for name, value in headline(totals(c)).items() if name != 'micro_f1'}


def micro_f1(docs: list[Doc], predictions: dict[str, list[Span]]) -> float:
    return headline(totals(sum((count(d, predictions.get(d.id, [])) for d in docs), Counter())))['micro_f1']


def resampled(per_run: list[np.ndarray], resamples: int, seed: int) -> list[dict[str, float]]:
    """Headline numbers, averaged over runs, for `resamples` bootstrap samples of the documents. Every run is scored
    on the same sample of documents."""
    rng = np.random.default_rng(seed)
    samples = []
    for _ in range(resamples):
        chosen = rng.integers(0, len(per_run[0]), len(per_run[0]))
        rows = [headline(counts[chosen].sum(axis=0)) for counts in per_run]
        samples.append({name: float(np.mean([row[name] for row in rows])) for name in rows[0]})
    return samples


def interval(values: list[float]) -> list[float] | None:
    """The middle 95 % of bootstrap values."""
    values = sorted(values)
    return [values[int(0.025 * len(values))], values[int(0.975 * len(values)) - 1]] if values else None


def counted(docs: list[Doc], runs: Runs, labels: set[str] | None) -> list[np.ndarray]:
    return [np.array([totals(count(d, run.get(d.id, []), labels)) for d in docs]) for run in runs]


def evaluate(
    docs: list[Doc], predictions: dict[str, list[Span]], resamples: int = 1000, seed: int = 0,
    labels: set[str] | None = None,
) -> dict:
    """Scores of one run over `docs`, with 95 % bootstrap intervals over documents for the headline numbers."""
    result = summarize(sum((count(d, predictions.get(d.id, []), labels) for d in docs), Counter()))
    samples = resampled(counted(docs, [predictions], labels), resamples, seed)
    for name in headline([0] * len(TOTALS)):
        result[f'{name}_ci95'] = interval([s[name] for s in samples])
    return result


def evaluate_runs(docs: list[Doc], runs: Runs, resamples: int = 1000, seed: int = 0, labels: set[str] | None = None) -> dict:
    """Headline numbers of a system trained with several seeds: the mean over runs, the sample standard deviation,
    the lowest and the highest run, and a 95 % bootstrap interval over documents for the mean."""
    per_run = counted(docs, runs, labels)
    rows = [headline(counts.sum(axis=0)) for counts in per_run]
    samples = resampled(per_run, resamples, seed)
    return {
        name: {'mean': float(np.mean([row[name] for row in rows])),
               'sd': float(np.std([row[name] for row in rows], ddof=1)) if len(rows) > 1 else 0.0,
               'min': min(row[name] for row in rows), 'max': max(row[name] for row in rows),
               'ci95': interval([s[name] for s in samples])}
        for name in rows[0]
    }


def difference(
    docs: list[Doc], a: Runs | dict, b: Runs | dict, resamples: int = 1000, seed: int = 0,
    labels: set[str] | None = None,
) -> dict:
    """System `a` minus system `b` on the headline numbers, each averaged over its runs, with 95 % bootstrap
    intervals.

    Both systems are scored on the same resampled documents, so the interval is for the difference itself. A
    difference whose interval excludes zero is unlikely to come from the choice of test documents.
    """
    first, second = (counted(docs, runs if isinstance(runs, list) else [runs], labels) for runs in (a, b))
    whole = [np.mean([list(headline(c.sum(axis=0)).values()) for c in per_run], axis=0) for per_run in (first, second)]
    pairs = zip(resampled(first, resamples, seed), resampled(second, resamples, seed), strict=True)
    samples = [{name: x[name] - y[name] for name in x} for x, y in pairs]
    names = list(headline([0] * len(TOTALS)))
    return {name: {'difference': float(whole[0][i] - whole[1][i]), 'ci95': interval([s[name] for s in samples])}
            for i, name in enumerate(names)}
