import json
import sys
from collections.abc import Iterator

from .data import Doc, Span, read, read_predictions
from .labels import LABELS

# one tag per token: B- opens an entity, I- continues it, O is everything else
TAGS = ['O'] + [f'{prefix}-{label}' for label in LABELS for prefix in 'BI']
EDGE = '.,;:!?"„“”\''


def windows(doc: Doc, tokenizer, max_length: int = 512) -> list[dict]:
    """The document as overlapping windows of tokens with their gold tags; a long document needs several."""
    encoded = tokenizer(doc.text, truncation=True, max_length=max_length, stride=max_length // 4,
                        return_overflowing_tokens=True, return_offsets_mapping=True)
    result = []
    for ids, offsets in zip(encoded['input_ids'], encoded['offset_mapping'], strict=True):
        tags, previous = [], None
        for start, end in offsets:
            span = next((s for s in doc.spans if s.start < end and start < s.end), None) if end > start else None
            if end == start:
                tags.append(-100)  # special tokens take no part in the loss
            elif span is None:
                tags.append(0)
            else:
                tags.append(TAGS.index(('I-' if span == previous else 'B-') + span.label))
            previous = span if end > start else previous
        result.append({'input_ids': ids, 'attention_mask': [1] * len(ids), 'labels': tags, 'offsets': offsets})
    return result


def spans(tags: list[int], offsets: list[tuple[int, int]]) -> set[Span]:
    """Entities from the predicted tags of one window: a B- tag opens one, following I- tags of its label extend it."""
    found, current = set(), None
    for tag, (start, end) in zip(tags, offsets, strict=False):
        prefix, _, label = TAGS[tag].partition('-')
        if end == start:
            continue
        if current and prefix == 'I' and label == current.label:
            current = Span(current.start, end, label)
            continue
        if current:
            found.add(current)
        current = Span(start, end, label) if label else None
    return found | ({current} if current else set())


def dev_f1(evaluation) -> dict[str, float]:
    """F1 of whole entities on the development windows, the number a training run is selected by."""
    tp = fp = fn = 0
    for predicted, gold in zip(evaluation.predictions.argmax(-1), evaluation.label_ids, strict=True):
        positions = [(i, i + (tag != -100)) for i, tag in enumerate(gold)]  # padding and special tokens are empty
        found, wanted = spans(predicted.tolist(), positions), spans([max(tag, 0) for tag in gold.tolist()], positions)
        tp, fp, fn = tp + len(found & wanted), fp + len(found - wanted), fn + len(wanted - found)
    return {'f1': 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else 0.0}


def clipped(text: str, span: Span) -> Span:
    """The span without punctuation that a subword token can glue to a value ("909." or "(752" are single tokens of
    some tokenizers): sentence punctuation and quotes at either end, and brackets that do not close inside the value.
    """
    start, end, cut = span.start, span.end, True
    while cut and start < end:
        value = text[start:end]
        wrapped = value[0] == '(' and value[-1] == ')'
        left = value[0] in EDGE or (value[0] == '(' and (wrapped or ')' not in value))
        right = value[-1] in EDGE or (value[-1] == ')' and (wrapped or '(' not in value))
        start, end, cut = start + left, end - right, left or right
    return Span(start, end, span.label)


def whole(found: set[Span], text: str) -> list[Span]:
    """The entities of a document from all its windows: one cut by the edge of a window is whole in the next."""
    kept = {s for s in found if not any(o != s and o.label == s.label and o.start <= s.start and s.end <= o.end
                                        for o in found)}
    return sorted(c for c in {clipped(text, s) for s in kept} if c.start < c.end)



def tag(model, tokenizer, docs: list[Doc]) -> Iterator[dict]:
    """Entities per document from a token classifier: the most likely tag of every token, window by window."""
    import torch

    model.eval()
    for doc in docs:
        found = set()
        for window in windows(doc, tokenizer):
            with torch.inference_mode():
                logits = model(input_ids=torch.tensor([window['input_ids']], device=model.device)).logits
            found |= spans(logits[0].argmax(-1).tolist(), window['offsets'])
        yield {'id': doc.id, 'spans': whole(found, doc.text)}


if __name__ == '__main__':  # python -m piicz.tagging data/test.jsonl predictions.jsonl > clipped.jsonl
    texts = {doc.id: doc.text for doc in read(sys.argv[1])}
    for doc_id, spans in read_predictions(sys.argv[2]).items():
        print(json.dumps({'id': doc_id, 'spans': whole(set(spans), texts[doc_id])}))
