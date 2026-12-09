import argparse
import json
import re
from pathlib import Path

from . import checksums
from .baselines import regex
from .data import Span, read, read_predictions
from .labels import KEEP

# Shapes whose check digit makes a match strong evidence: a random number passes the birth-number test (valid date
# and mod 11) or the IBAN test (mod 97) far less than once in a hundred times. IČO alone (one in eleven) is not here.
BIRTH_NUMBER = re.compile(r'(?<![\w/])\d{6}/?\d{3,4}(?![\w/])')
TAX_ID = re.compile(r'(?<!\w)CZ\d{8,10}(?!\w)')
IBAN = re.compile(r'(?<!\w)CZ\d{2}(?: ?\d{4}){5}(?!\w)')
ACCOUNT = re.compile(r'(?<![\w/-])(?:\d{2,6}-)?\d{2,10}/\d{4}(?![\w/])')
# the systems of the main comparison that get hybrids; fixed before the results of the final run existed
MAIN = ('qwen3.5-0.8b-lora', 'qwen3.5-2b-lora', 'qwen3.5-4b-lora', 'gemma-4-e4b-it-lora', 'robeczech', 'xlm-r-base',
        'xlm-r-large')
FILES = ('v3-test.jsonl', 'external-all.jsonl', 'external-wikiann.jsonl')


def rules(text: str) -> list[Span]:
    """Identifiers the check digits confirm, wherever they stand in the text."""
    found = []
    for m in IBAN.finditer(text):
        if checksums.is_iban(m.group()):
            found.append(Span(*m.span(), 'BANK_ACCOUNT'))
    for m in TAX_ID.finditer(text):
        kind = checksums.dic_kind(m.group())
        if kind and not any(s.start <= m.start() < s.end for s in found):
            found.append(Span(*m.span(), 'PERSONAL_TAX_ID' if kind == 'person' else 'COMPANY_TAX_ID'))
    for m in ACCOUNT.finditer(text):
        if checksums.is_bank_account(m.group()):
            found.append(Span(*m.span(), 'BANK_ACCOUNT'))
    for m in BIRTH_NUMBER.finditer(text):
        if len(m.group().replace('/', '')) == 10 and checksums.parse_rodne_cislo(m.group()):
            found.append(Span(*m.span(), 'BIRTH_NUMBER'))
    return found


def touching(span: Span, others: list[Span]) -> list[Span]:
    return [o for o in others if o.start < span.end and span.start < o.end]


def combine(model: list[Span], text: str, patterns: bool = True) -> list[Span]:
    """The hybrid of the thesis design (Chapter 4): rules and model on the same text, spans merged.

    1. A check-digit rule is authoritative: a value that passes is a span of the rule's type, replacing whatever
       the model said there.
    2. With `patterns`, the assistant's other patterns (e-mail, telephone, voucher, card with Luhn) are added. Where
       a pattern and a model span overlap, the longer extent wins and the model's type is used, since the model is
       authoritative for every type without a check digit.
    3. The keep-list comes last: a pattern match inside a value the model marked as a kept type (IČO, company DIČ,
       variable symbol, invoice number) is dropped. The model's reading of the context is the keep-list.

    Without `patterns` the result is the model plus the check-digit rules.
    """
    authoritative = rules(text)
    merged = [s for s in model if not touching(s, authoritative)]
    if patterns:
        for match in regex.detect(text):
            if touching(match, authoritative) or any(s.label in KEEP for s in touching(match, merged)):
                continue
            near = touching(match, merged)
            if not near:
                merged.append(match)
            elif match.end - match.start > max(s.end - s.start for s in near):
                merged = [s for s in merged if s not in near] + [Span(match.start, match.end, near[0].label)]
    return sorted(merged + authoritative)


def main() -> None:
    parser = argparse.ArgumentParser(description='Hybrids of the main systems, written next to them as systems of '
                                                 'their own: <name>+patterns (design of Chapter 4), <name>+checks '
                                                 '(check digits only), and rules (patterns and check digits, no model).')
    parser.add_argument('--runs', default='runs/final')
    parser.add_argument('--gold', nargs=3, default=['data/v3/test.jsonl', 'data/external/all.jsonl',
                                                    'data/external/wikiann.jsonl'])
    args = parser.parse_args()
    texts = {file: {d.id: d.text for d in read(gold)} for file, gold in zip(FILES, args.gold, strict=True)}

    def write(directory: Path, file: str, rows: dict[str, list[Span]]) -> None:
        directory.mkdir(parents=True, exist_ok=True)
        with open(directory / file, 'w', encoding='utf-8') as f:
            f.writelines(json.dumps({'id': doc_id, 'spans': spans}) + '\n' for doc_id, spans in rows.items())

    runs = Path(args.runs)
    for file, docs in texts.items():
        write(runs / 'rules', file, {doc_id: combine([], text) for doc_id, text in docs.items()})
    for directory in sorted(runs.iterdir()):
        name, _, seed = directory.name.rpartition('-seed')
        if name not in MAIN:
            continue
        for file, docs in texts.items():
            path = directory / file
            if not path.exists() or len(path.read_text(encoding='utf-8').splitlines()) != len(docs):
                continue  # not finished yet
            predicted = read_predictions(path)
            for suffix, patterns in (('patterns', True), ('checks', False)):
                rows = {doc_id: combine(predicted.get(doc_id, []), text, patterns) for doc_id, text in docs.items()}
                write(runs / f'{name}+{suffix}-seed{seed}', file, rows)


if __name__ == '__main__':
    main()
