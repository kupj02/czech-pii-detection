import json
import re

from .data import Doc, Span
from .labels import LABELS

OBJECT = re.compile(r'\{[^{}]*\}')  # one item of an answer
EMPTY = re.compile(r'\[\s*\]')
SYSTEM = (
    'You extract identifiers from Czech and English business text such as e-mails, invoices and contracts.\n'
    'Return a JSON array of {"label": ..., "text": ...} objects, one per distinct value, in the order the values '
    'first appear. Copy each value exactly as it is written in the text. Return [] if there is nothing to extract.\n'
    'Labels:\n' + '\n'.join(f'- {name}: {description}' for name, description in LABELS.items())
)


def messages(text: str, shots: list[Doc] | None = None) -> list[dict]:
    """The instruction, optionally worked examples as earlier turns of the chat, then the document."""
    chat = [{'role': 'system', 'content': SYSTEM}]
    for doc in shots or []:
        chat += [{'role': 'user', 'content': doc.text}, {'role': 'assistant', 'content': target(doc)}]
    return [*chat, {'role': 'user', 'content': text}]


def worked_examples(docs: list[Doc], n: int) -> list[Doc]:
    """`n` short documents, one of each kind (OpenPII first, then the generated layouts), each with three or more
    values to extract."""
    by_kind: dict[str, Doc] = {}
    for doc in sorted(docs, key=lambda d: len(d.text)):
        if len(doc.entities()) >= 3:
            by_kind.setdefault(doc.source, doc)
    kinds = sorted(by_kind, key=lambda kind: (kind != 'openpii', kind))
    return [by_kind[kind] for kind in kinds[:n]]


def target(doc: Doc) -> str:
    """The answer a model is trained to give for `doc`."""
    return json.dumps([{'label': label, 'text': value} for label, value in doc.entities()], ensure_ascii=False)


def parse(output: str, text: str) -> tuple[list[Span], int]:
    """Spans for a model's answer, and how many of its items were unusable.

    Every complete {"label", "text"} object in the answer is read, whether the answer is clean JSON, has a code
    fence around it or was cut off at the length limit. Every occurrence of an extracted value is a span, since
    masking a value means masking it everywhere. An item is unusable when it is malformed, has an unknown label, or
    its value does not occur in `text`. An answer without any object counts as one unusable item, unless it is the
    empty list.
    """
    spans, unusable, seen = [], 0, set()
    objects = OBJECT.findall(output)
    for raw in objects:
        try:
            item = json.loads(raw)
        except ValueError:
            unusable += 1
            continue
        label, value = item.get('label'), item.get('text')
        if not isinstance(label, str) or not isinstance(value, str) or (label, value) in seen:
            unusable += not isinstance(label, str) or not isinstance(value, str)
            continue
        seen.add((label, value))
        found = (
            [m.span() for m in re.finditer(rf'(?<!\w){re.escape(value)}(?!\w)', text)]
            if label in LABELS and value.strip()
            else []
        )
        spans += [Span(start, end, label) for start, end in found]
        unusable += not found
    return spans, unusable + (not objects and not EMPTY.search(output))
