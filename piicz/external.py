import argparse
import json
import random
import re
from collections import Counter

import pyarrow.parquet as pq

from . import checksums
from .data import Doc, Span, read, write

# Czech invoices by TomasFAV (Hugging Face, MIT): OCR words in reading order with B_/I_ tags per field.
# Dates, totals, payment type, BIC and the constant symbol have no counterpart in our labels.
INVOICE_FIELDS = {
    'INVOICE_NUMBER': 'INVOICE', 'VARIABLE_SYMBOL': 'VAR_SYMBOL', 'BANK_ACCOUNT_NUMBER': 'BANK_ACCOUNT',
    'IBAN': 'BANK_ACCOUNT', 'SUPP_REGISTER_ID': 'COMPANY_ID', 'CUST_REGISTER_ID': 'COMPANY_ID',
    'SUPP_TAX_ID': 'COMPANY_TAX_ID', 'CUST_TAX_ID': 'COMPANY_TAX_ID',
}  # fmt: skip
CORE = {'COMPANY_ID': re.compile(r'\d{8}'), 'COMPANY_TAX_ID': re.compile(r'CZ\d{8,10}')}
EDGES = re.compile(r'\w.*\w|\w', re.DOTALL)  # the value without punctuation around it
# Czech Named Entity Corpus 2.0: person names, phone numbers and e-mail addresses in real sentences
CNEC_TYPES = {'P': 'PERSON', 'pf': 'PERSON', 'ps': 'PERSON', 'pm': 'PERSON', 'p_': 'PERSON', 'at': 'PHONE', 'me': 'EMAIL'}


def invoices(path: str, source: str) -> tuple[list[Doc], Counter]:
    """Invoices as text (words joined by spaces) with our labels, and the mod 11 audit of their IČO."""
    table = pq.ParquetFile(path)
    names = json.loads(table.schema_arrow.metadata[b'huggingface'])['info']['features']['ner_tags']['feature']['names']
    docs, audit = [], Counter()
    for row in table.read(columns=['file_name', 'tokens', 'ner_tags']).to_pylist():
        text, spans, open_field = '', [], None
        for word, tag in zip(row['tokens'], row['ner_tags'], strict=True):
            start = len(text) + bool(text)
            text += (' ' if text else '') + word
            prefix, _, field = names[tag].partition('_')
            if prefix == 'I' and field == open_field and spans and field in INVOICE_FIELDS:
                spans[-1] = Span(spans[-1].start, len(text), spans[-1].label)
            elif field in INVOICE_FIELDS:
                spans.append(Span(start, len(text), INVOICE_FIELDS[field]))
            open_field = field
        for i, span in enumerate(spans):
            # an OCR word may carry more than the value, e.g. "(CZ26432668" or "IČO:26043319": keep the identifier
            core = CORE.get(span.label, EDGES).search(text[span.start : span.end])
            span = spans[i] = Span(span.start + core.start(), span.start + core.end(), span.label) if core else span
            value = text[span.start : span.end]
            if span.label == 'COMPANY_ID':
                audit['IČO valid' if checksums.is_ico(value) else 'IČO invalid'] += 1
            if span.label == 'COMPANY_TAX_ID' and checksums.dic_kind(value) == 'person':
                spans[i] = Span(span.start, span.end, 'PERSONAL_TAX_ID')
        docs.append(Doc(f'{source}-{row["file_name"]}', text, spans, 'cs', source))
    return docs, audit


def cnec(path: str, split: str = 'test') -> list[Doc]:
    """CNEC sentences with their outermost person names, phone numbers and e-mail addresses.

    For training, sentences with a postal address are left out: CNEC marks its parts as place names, which our
    labels would have to call ADDRESS, and a sentence that shows an address as plain text would teach the opposite.
    """
    with open(path, encoding='utf-8') as f:
        rows = json.load(f)
    docs = []
    for i, row in enumerate(rows):
        if split != 'test' and any(e['category_id'] in ('A', 'ah', 'az') for e in row['entities']):
            continue
        spans = sorted(Span(e['start'], e['end'], CNEC_TYPES[e['category_id']]) for e in row['entities']
                       if e['parent_id'] is None and e['category_id'] in CNEC_TYPES)
        docs.append(Doc(f'cnec-{i}' if split == 'test' else f'cnec-{split}-{i}', row['text'], spans, 'cs', 'cnec'))
    return docs


def wikiann(path: str, n: int = 2000) -> list[Doc]:
    """The first `n` Czech WikiANN fragments with their person names. The labels were made automatically from
    Wikipedia links and contain errors, so only differences between systems mean something on this set."""
    docs = []
    for i, row in enumerate(pq.ParquetFile(path).read(columns=['tokens', 'ner_tags']).slice(0, n).to_pylist()):
        text, spans = '', []
        for word, tag in zip(row['tokens'], row['ner_tags'], strict=True):
            start = len(text) + bool(text)
            text += (' ' if text else '') + word
            if tag == 2 and spans and spans[-1].end == start - 1:  # I-PER continues the name before it
                spans[-1] = Span(spans[-1].start, len(text), 'PERSON')
            elif tag in (1, 2):  # B-PER
                spans.append(Span(start, len(text), 'PERSON'))
        docs.append(Doc(f'wikiann-{i}', text, spans, 'cs', 'wikiann'))
    return docs


def main() -> None:
    parser = argparse.ArgumentParser(description='Convert the external test sets into data/external/*.jsonl.')
    parser.add_argument('--raw', default='data/raw')
    parser.add_argument('--out', default='data/external')
    parser.add_argument('--train', default='data/v3/train.jsonl', help='training file to extend with CNEC sentences')
    parser.add_argument('--mixed', default='data/v3-cnec/train.jsonl', help='where the extended training file goes')
    args = parser.parse_args()

    stats = {}
    real, stats['invoices-real IČO'] = invoices(f'{args.raw}/tomasfav/real-ner.parquet', 'invoices-real')
    rendered, stats['invoices-rendered IČO'] = invoices(f'{args.raw}/tomasfav/rendered-ner-val.parquet', 'invoices-rendered')
    sets = {
        'invoices-real': real, 'invoices-rendered': rendered, 'cnec': cnec(f'{args.raw}/cnec/test.jsonl'),
        'wikiann': wikiann(f'{args.raw}/wikiann/test.parquet'), 'cnec-train': cnec(f'{args.raw}/cnec/train.jsonl', 'train'),
    }  # fmt: skip
    for name, docs in sets.items():
        write(f'{args.out}/{name}.jsonl', docs)
        stats[name] = {'documents': len(docs), 'mentions': dict(Counter(s.label for d in docs for s in d.spans))}
    mixed = read(args.train) + sets['cnec-train']
    random.Random(0).shuffle(mixed)
    write(args.mixed, mixed)
    stats[args.mixed] = len(mixed)
    print(json.dumps(stats, ensure_ascii=False, indent=2, default=dict))


if __name__ == '__main__':
    main()
