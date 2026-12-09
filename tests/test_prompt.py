import json

from piicz.data import Doc, Span
from piicz.prompt import parse, target

TEXT = 'Jan Novák volal. Pan Jan Novák bydlí v Janově, IČO 12345678.'
DOC = Doc('d', TEXT, [Span(0, 9, 'PERSON'), Span(21, 30, 'PERSON'), Span(51, 59, 'COMPANY_ID')])


def test_target_lists_each_value_once_in_order():
    assert json.loads(target(DOC)) == [{'label': 'PERSON', 'text': 'Jan Novák'}, {'label': 'COMPANY_ID', 'text': '12345678'}]


def test_parse_marks_every_occurrence():
    spans, unusable = parse(target(DOC), TEXT)
    assert (sorted(spans), unusable) == (DOC.spans, 0)


def test_parse_respects_word_boundaries():
    spans, _ = parse('[{"label": "PERSON", "text": "Jan"}]', TEXT)
    assert spans == [Span(0, 3, 'PERSON'), Span(21, 24, 'PERSON')]  # not the start of "Janově"


def test_parse_counts_unusable_items():
    output = 'Here you go: [{"label": "PERSON", "text": "Petr"}, {"label": "NAME", "text": "Jan Novák"}, {"label": 1}]'
    assert parse(output, TEXT) == ([], 3)
    assert parse('no JSON at all', TEXT) == ([], 1)
    assert parse('```json\n[]\n```', TEXT) == ([], 0)


def test_parse_reads_fenced_repeated_and_cut_off_answers():
    item = '{\n  "label": "PERSON",\n  "text": "Jan Novák"\n}'
    cut_off = f'```json\n[\n{item},\n{item},\n{{"label": "COMPANY_ID", "text": "12345678"}},\n{{"label": "PERS'
    spans, unusable = parse(cut_off, TEXT)
    assert (sorted(spans), unusable) == (DOC.spans, 0)


def test_parse_counts_an_item_with_a_list_as_unusable():
    output = '[{"label": ["PERSON"], "text": "Jan Novák"}, {"label": "PERSON", "text": ["Jan"]}, {"label": "COMPANY_ID", "text": "12345678"}]'
    assert parse(output, TEXT) == ([Span(51, 59, 'COMPANY_ID')], 2)
