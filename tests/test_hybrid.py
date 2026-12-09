from piicz.data import Span
from piicz.hybrid import combine, rules

TEXT = 'RČ 900101/1239, DIČ CZ9001011239, IČO 68407700, DIČ CZ68407700, účet 19-2000145399/0800, tel. 900101/1234'


def test_rules_find_only_what_the_check_digit_confirms():
    found = {(TEXT[s.start : s.end], s.label) for s in rules(TEXT)}
    assert found == {
        ('900101/1239', 'BIRTH_NUMBER'), ('CZ9001011239', 'PERSONAL_TAX_ID'), ('CZ68407700', 'COMPANY_TAX_ID'),
        ('19-2000145399/0800', 'BANK_ACCOUNT'),
    }  # fmt: skip


def test_check_digit_overrides_the_model_and_keeps_the_rest():
    model = [Span(3, 14, 'ID_DOCUMENT'), Span(38, 46, 'COMPANY_ID')]  # the birth number mislabelled, the IČO right
    combined = {(TEXT[s.start : s.end], s.label) for s in combine(model, TEXT)}
    assert ('900101/1239', 'BIRTH_NUMBER') in combined and ('68407700', 'COMPANY_ID') in combined
    assert ('900101/1239', 'ID_DOCUMENT') not in combined


def test_patterns_add_what_the_model_missed_and_the_model_decides_the_type():
    text = 'Pište na jan.novak@seznam.cz nebo volejte 777 123 456.'
    mail = Span(text.index('jan'), text.index('.cz') + 3, 'EMAIL')
    assert combine([], text) == [mail, Span(text.index('777'), len(text) - 1, 'PHONE')]
    model = [Span(text.index('777'), text.index('777') + 7, 'ID_DOCUMENT')]  # a shorter span with another type
    assert Span(text.index('777'), len(text) - 1, 'ID_DOCUMENT') in combine(model, text)
    assert combine(model, text, patterns=False) == model


def test_keep_list_drops_a_pattern_inside_a_kept_value():
    text = 'Faktura 2026001234, IČ 68407700'
    model = [Span(8, 18, 'INVOICE'), Span(23, 31, 'COMPANY_ID')]
    assert combine(model, text) == model  # the voucher and telephone patterns match both numbers
    assert {s.label for s in combine([], text)} <= {'VOUCHER', 'PHONE'}
