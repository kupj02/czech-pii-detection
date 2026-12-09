import json
import random
import re
from collections import Counter
from collections.abc import Iterator
from datetime import date

from . import checksums
from .data import Doc, Span, trimmed

# OpenPII labels that map one to one. AGE, SEX, GENDER and TITLE are not personal identifiers here.
DIRECT = {
    'TELEPHONENUM': 'PHONE', 'EMAIL': 'EMAIL', 'CREDITCARDNUMBER': 'CARD', 'SOCIALNUM': 'BIRTH_NUMBER',
    'TAXNUM': 'PERSONAL_TAX_ID', 'IDCARDNUM': 'ID_DOCUMENT', 'PASSPORTNUM': 'ID_DOCUMENT',
    'DRIVERLICENSENUM': 'ID_DOCUMENT',
}  # fmt: skip
NAME_PARTS = {'GIVENNAME', 'SURNAME'}
# OpenPII marks every date alike; a date is a date of birth when the words before it, or right after it, say so
BORN_BEFORE = re.compile(r'(narozen|naroz\.|\bnar\.|narodil|date of birth|birth ?date|birthday|\bborn\b|\bdob\b)[^.;\n]{0,30}$', re.IGNORECASE)
WORD = re.compile(r'[^\W\d_]{3}')  # OpenPII also marks bare numbers ("27, 1") as a street and a house number
BORN_AFTER = re.compile(r'\W{0,3}narozen', re.IGNORECASE)
ADDRESS_PARTS = {'STREET', 'BUILDINGNUM', 'ZIPCODE', 'CITY'}
# what may stand between two parts of one name or one address: "Jan Novák", "Lipová č. 12, 110 00 Praha"
GAP = re.compile(r'[\s,;]{0,3}(?:č\.\s?(?:p\.\s?)?)?[\s,]{0,2}')


def joined(text: str, parts: list[dict]) -> list[tuple[int, int, set[str]]]:
    """Neighbouring parts joined into (start, end, kinds of parts)."""
    groups: list[tuple[int, int, set[str]]] = []
    for part in parts:
        if groups and GAP.fullmatch(text[groups[-1][1] : part['start']]):
            start, _, kinds = groups.pop()
            groups.append((start, part['end'], kinds | {part['label']}))
        else:
            groups.append((part['start'], part['end'], {part['label']}))
    return groups


def convert(row: dict) -> Doc:
    """One OpenPII row in our labels. A given name and surname become one PERSON. A street with its number, postcode
    or town becomes one ADDRESS; a street name alone, a town with a postcode but no street, or numbers without any
    word do not."""
    text = row['source_text']
    masks = sorted(row['privacy_mask'], key=lambda m: m['start'])
    spans = [Span(m['start'], m['end'], DIRECT[m['label']]) for m in masks if m['label'] in DIRECT]
    spans += [Span(s, e, 'PERSON') for s, e, _ in joined(text, [m for m in masks if m['label'] in NAME_PARTS])]
    spans += [
        Span(s, e, 'ADDRESS')
        for s, e, kinds in joined(text, [m for m in masks if m['label'] in ADDRESS_PARTS])
        if 'STREET' in kinds and len(kinds) > 1 and WORD.search(text[s:e])
    ]
    spans += [
        Span(m['start'], m['end'], 'DATE_OF_BIRTH')
        for m in masks
        if m['label'] == 'DATE'
        and (BORN_BEFORE.search(text[max(0, m['start'] - 45) : m['start']]) or BORN_AFTER.match(text[m['end'] :]))
    ]
    spans = [trimmed(text, span) for span in spans]  # some OpenPII values include the space after them
    return Doc(id=f'openpii-{row["uid"]}', text=text, spans=sorted(spans), lang=row['language'], source='openpii')


def fresh_birth_number(rng: random.Random, slash: bool = True) -> str:
    born = date(rng.randrange(1954, 2009), rng.randrange(1, 13), rng.randrange(1, 29))
    return checksums.rodne_cislo(born, rng.random() < 0.5, rng, slash)


def with_valid_ids(doc: Doc, rng: random.Random, audit: Counter) -> Doc:
    """Replace birth numbers, tax IDs and card numbers that fail their check digit by valid ones, counting both
    kinds in `audit`.

    The tax ID of a person is CZ + their birth number, so it reuses the document's birth number when there is one.
    """
    text, spans, shift, birth_number = doc.text, [], 0, None
    for span in doc.spans:
        value = doc.text[span.start : span.end]
        if span.label == 'BIRTH_NUMBER':
            valid = checksums.parse_rodne_cislo(value) is not None
            audit[span.label, valid] += 1
            birth_number = value = value if valid else fresh_birth_number(rng, slash='/' in value)
        elif span.label == 'PERSONAL_TAX_ID':
            valid = checksums.dic_kind(value) == 'person'
            audit[span.label, valid] += 1
            if not valid:
                value = 'CZ' + (birth_number or fresh_birth_number(rng)).replace('/', '')
        elif span.label == 'CARD':
            valid = checksums.is_luhn(value)
            audit[span.label, valid] += 1
            value = value if valid else checksums.with_luhn(value)
        start = span.start + shift
        text = text[:start] + value + text[span.end + shift :]
        spans.append(Span(start, start + len(value), span.label))
        shift += len(value) - (span.end - span.start)
    return Doc(doc.id, text, spans, doc.lang, doc.source)


def rows(path: str, language: str = 'cs') -> Iterator[dict]:
    with open(path, encoding='utf-8') as f:
        for line in f:
            row = json.loads(line)
            if row['language'] == language:
                yield row
