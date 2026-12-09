import pytest

from piicz.data import Doc, Span
from piicz.score import difference, evaluate, evaluate_runs

TEXT = 'Jan Novák, IČO 12345678, tel. 777 123 456'
PERSON, COMPANY_ID, PHONE = Span(0, 9, 'PERSON'), Span(15, 23, 'COMPANY_ID'), Span(30, 41, 'PHONE')
DOC = Doc('d', TEXT, [PERSON, COMPANY_ID, PHONE])


def score(predicted):
    return evaluate([DOC], {'d': predicted}, resamples=10)


def test_perfect_prediction():
    r = score([PERSON, COMPANY_ID, PHONE])
    assert (r['micro']['f1'], r['leak_rate'], r['over_mask_rate']) == (1.0, 0.0, 0.0)


def test_nothing_predicted_leaks_everything():
    r = score([])
    assert (r['micro']['recall'], r['leak_rate'], r['over_mask_rate']) == (0.0, 1.0, 0.0)


def test_partly_masked_name_is_leaked_and_wrong():
    r = score([Span(0, 3, 'PERSON'), PHONE])
    assert r['leak_rate'] == 0.5  # the name leaks, the phone does not
    assert r['labels']['PERSON'] == {'precision': 0.0, 'recall': 0.0, 'f1': 0.0, 'support': 1}


def test_wrong_label_still_hides_the_value():
    r = score([Span(0, 9, 'ADDRESS'), PHONE])
    assert r['leak_rate'] == 0.0
    assert r['labels']['PERSON']['recall'] == 0.0 and r['labels']['ADDRESS']['precision'] == 0.0


def test_masking_a_company_id_is_over_masking():
    assert score([Span(15, 23, 'PHONE')])['over_mask_rate'] == 1.0
    assert score([COMPANY_ID])['over_mask_rate'] == 0.0  # recognised as a company ID, so it stays visible


def test_micro_average_counts_pairs():
    r = score([PERSON, Span(15, 23, 'PHONE')])
    assert r['micro'] == pytest.approx({'precision': 0.5, 'recall': 1 / 3, 'f1': 0.4, 'support': 3})


def test_span_score_needs_the_position_too():
    r = score([Span(0, 3, 'PERSON'), COMPANY_ID, PHONE])
    assert r['span'] == {'precision': 2 / 3, 'recall': 2 / 3, 'f1': 2 / 3, 'support': 3}


def test_difference_between_systems():
    docs = [Doc(str(i), TEXT, [PERSON, COMPANY_ID, PHONE]) for i in range(20)]
    good = {d.id: [PERSON, COMPANY_ID, PHONE] for d in docs}
    worse = {d.id: [COMPANY_ID, PHONE] if int(d.id) % 2 else [PERSON, COMPANY_ID, PHONE] for d in docs}
    same = difference(docs, good, good, resamples=50)
    assert same['micro_f1'] == {'difference': 0.0, 'ci95': [0.0, 0.0]}
    gap = difference(docs, good, worse, resamples=200)
    assert gap['micro_f1']['difference'] > 0 and gap['micro_f1']['ci95'][0] > 0
    assert gap['leak_rate']['difference'] == -0.25 and gap['leak_rate']['ci95'][1] < 0


def test_entity_leak_and_text_hidden_without_reason():
    text = 'Jan Novák volal, Jan Novák psal. Cena 500 Kč.'
    doc = Doc('d', text, [Span(0, 9, 'PERSON'), Span(17, 26, 'PERSON')])
    half = evaluate([doc], {'d': [Span(0, 9, 'PERSON')]}, resamples=5)
    assert (half['leak_rate'], half['entity_leak_rate'], half['collateral_rate']) == (0.5, 1.0, 0.0)
    greedy = evaluate([doc], {'d': [Span(0, 9, 'PERSON'), Span(17, 26, 'PERSON'), Span(38, 41, 'PHONE')]}, resamples=5)
    assert (greedy['leak_rate'], greedy['entity_leak_rate']) == (0.0, 0.0)
    assert greedy['collateral_rate'] == 3 / len(text.replace(' ', '').replace('JanNovák', ''))


def test_runs_are_averaged():
    docs = [Doc(str(i), TEXT, [PERSON, COMPANY_ID, PHONE]) for i in range(10)]
    perfect = {d.id: [PERSON, COMPANY_ID, PHONE] for d in docs}
    nothing = {d.id: [] for d in docs}
    r = evaluate_runs(docs, [perfect, nothing], resamples=20)
    assert r['leak_rate'] == {'mean': 0.5, 'sd': 0.5 ** 0.5, 'min': 0.0, 'max': 1.0, 'ci95': [0.5, 0.5]}
    assert difference(docs, [perfect, nothing], [perfect], resamples=20)['micro_f1']['difference'] == -0.5
