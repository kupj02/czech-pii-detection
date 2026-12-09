import random
from collections import Counter

from piicz import checksums
from piicz.openpii import convert, with_valid_ids


def row(text, *parts):
    masks, at = [], 0
    for label, value in parts:
        start = text.index(value, at)
        masks.append({'label': label, 'value': value, 'start': start, 'end': start + len(value)})
        at = start + len(value)
    return {'uid': 'u1', 'language': 'cs', 'source_text': text, 'privacy_mask': masks}


def test_name_and_address_parts_are_joined():
    text = 'Pan Jan Novák, Lipová č. 12, 110 00 Praha, přijede z Brna 1. 5. 2026.'
    doc = convert(row(text, ('GIVENNAME', 'Jan'), ('SURNAME', 'Novák'), ('STREET', 'Lipová'), ('BUILDINGNUM', '12'),
                      ('ZIPCODE', '110 00'), ('CITY', 'Praha'), ('CITY', 'Brna'), ('DATE', '1. 5. 2026')))
    assert doc.entities() == [('PERSON', 'Jan Novák'), ('ADDRESS', 'Lipová č. 12, 110 00 Praha')]


def test_invalid_ids_are_replaced_and_spans_follow():
    text = 'RČ 915810/7873, DIČ CZ69224197, e-mail jan@example.cz'
    doc = convert(row(text, ('SOCIALNUM', '915810/7873'), ('TAXNUM', 'CZ69224197'), ('EMAIL', 'jan@example.cz')))
    audit = Counter()
    fixed = dict(with_valid_ids(doc, random.Random(0), audit).entities())
    assert checksums.parse_rodne_cislo(fixed['BIRTH_NUMBER']) is not None
    assert fixed['PERSONAL_TAX_ID'] == 'CZ' + fixed['BIRTH_NUMBER'].replace('/', '')
    assert fixed['EMAIL'] == 'jan@example.cz'
    assert audit == {('BIRTH_NUMBER', False): 1, ('PERSONAL_TAX_ID', False): 1}


def test_valid_ids_are_kept():
    doc = convert(row('RČ 900101/1239', ('SOCIALNUM', '900101/1239')))
    audit = Counter()
    assert with_valid_ids(doc, random.Random(0), audit).text == doc.text and audit == {('BIRTH_NUMBER', True): 1}


def test_a_date_is_a_birth_date_only_when_the_text_says_so():
    text = 'Jan Novák, narozen 1. 5. 1990, přijede 2. 6. 2026. Date of birth: 3/4/1985. Dne 7. 8. 2001 narození syna.'
    doc = convert(row(text, ('GIVENNAME', 'Jan'), ('SURNAME', 'Novák'), ('DATE', '1. 5. 1990'), ('DATE', '2. 6. 2026'),
                      ('DATE', '3/4/1985'), ('DATE', '7. 8. 2001')))
    assert [v for label, v in doc.entities() if label == 'DATE_OF_BIRTH'] == ['1. 5. 1990', '3/4/1985', '7. 8. 2001']


def test_an_address_needs_a_street_and_something_more():
    text = 'Bydlí v ulici Americká. Sídlo: 110 00 Praha. Pole 27, 1 a adresa Lipová 12.'
    doc = convert(row(text, ('STREET', 'Americká'), ('ZIPCODE', '110 00'), ('CITY', 'Praha'), ('STREET', '27'),
                      ('BUILDINGNUM', '1'), ('STREET', 'Lipová'), ('BUILDINGNUM', '12')))
    assert doc.entities() == [('ADDRESS', 'Lipová 12')]
