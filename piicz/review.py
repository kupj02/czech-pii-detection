import argparse
import hashlib

from .data import Doc, read
from .labels import LABELS

INTRO = """# Ruční kontrola anotací: {n} testovacích dokumentů

Každý označený údaj je v textu zapsaný jako ⟦hodnota|TYP⟧. U každého dokumentu doplň řádek `Verdikt:`.
Napiš `ok`, nebo chybu: `chybí` (údaj není označený), `typ` (špatný typ), `hranice` (označeno víc nebo míň),
`navíc` (označené něco, co údaj není). K chybě připiš hodnotu, které se týká.

Typy: {labels}.
"""


def marked(doc: Doc) -> str:
    """The text with every gold span written as ⟦value|LABEL⟧."""
    parts, last = [], 0
    for span in sorted(doc.spans):
        parts += [doc.text[last : span.start], f'⟦{doc.text[span.start : span.end]}|{span.label}⟧']
        last = span.end
    return ''.join(parts) + doc.text[last:]


def sample(docs: list[Doc], n: int) -> list[Doc]:
    """`n` documents, three fifths from OpenPII and the rest generated; the choice depends only on document ids."""
    ordered = sorted(docs, key=lambda d: hashlib.sha1(d.id.encode()).hexdigest())
    openpii = [d for d in ordered if d.source == 'openpii'][: n * 3 // 5]
    return openpii + [d for d in ordered if d.source != 'openpii'][: n - len(openpii)]


def main() -> None:
    parser = argparse.ArgumentParser(description='A Markdown sheet for checking gold annotations by hand.')
    parser.add_argument('gold')
    parser.add_argument('--n', type=int, default=50)
    args = parser.parse_args()

    print(INTRO.format(n=args.n, labels=', '.join(LABELS)))
    for i, doc in enumerate(sample(read(args.gold), args.n), 1):
        print(f'## {i}. {doc.id} ({doc.source})\n\n```text\n{marked(doc)}\n```\n\nVerdikt:\n')


if __name__ == '__main__':
    main()
