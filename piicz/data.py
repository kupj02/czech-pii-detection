import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import NamedTuple


class Span(NamedTuple):
    start: int
    end: int
    label: str


def trimmed(text: str, span: Span) -> Span:
    """The span without whitespace at its ends."""
    value = text[span.start : span.end]
    return Span(span.end - len(value.lstrip()), span.start + len(value.rstrip()), span.label)


@dataclass
class Doc:
    id: str
    text: str
    spans: list[Span] = field(default_factory=list)
    lang: str = 'cs'
    source: str = ''

    def entities(self) -> list[tuple[str, str]]:
        """Distinct (label, value) pairs in order of first appearance: what a model is asked to extract."""
        return list(dict.fromkeys((s.label, self.text[s.start : s.end]) for s in sorted(self.spans)))


def read(path: str | Path) -> list[Doc]:
    docs = []
    for line in Path(path).read_text(encoding='utf-8').splitlines():
        row = json.loads(line)
        docs.append(Doc(**row | {'spans': [Span(*s) for s in row['spans']]}))
    return docs


def read_predictions(path: str | Path) -> dict[str, list[Span]]:
    """A detector's output file: the spans it found per document."""
    rows = map(json.loads, Path(path).read_text(encoding='utf-8').splitlines())
    return {row['id']: [Span(*s) for s in row['spans']] for row in rows}


def write(path: str | Path, docs: list[Doc]) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with Path(path).open('w', encoding='utf-8') as f:
        for d in docs:
            row = d.__dict__ | {'spans': [list(s) for s in d.spans]}
            f.write(json.dumps(row, ensure_ascii=False) + '\n')
