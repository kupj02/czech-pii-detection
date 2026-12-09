from piicz.data import Span
from piicz.tagging import clipped, whole

TEXT = 'pojištění (75239828) nebo 847221041) na čísle (603) 123 456. Bytem Jesenice (okres Rakovník), +420 777 111 222.'


def value(start: str, end: str) -> Span:
    return Span(TEXT.index(start), TEXT.index(end) + len(end), 'X')


def test_punctuation_glued_by_a_token_is_cut_off():
    spans = [
        value('(75239828', '8)'), value('847221041', '041)'), value('(603)', '456.'), value('Jesenice', 'Rakovník),'),
        value('+420', '222.'),
    ]  # fmt: skip
    cut = {TEXT[c.start : c.end] for c in (clipped(TEXT, s) for s in spans)}
    assert cut == {'75239828', '847221041', '(603) 123 456', 'Jesenice (okres Rakovník)', '+420 777 111 222'}


def test_whole_keeps_the_longer_of_two_windows_and_drops_bare_punctuation():
    part, full, dot = value('Jesenice', 'okres'), value('Jesenice', 'Rakovník)'), value('456.', '456.')
    bare = Span(dot.end - 1, dot.end, 'X')
    assert whole({part, full, bare}, TEXT) == [full]
