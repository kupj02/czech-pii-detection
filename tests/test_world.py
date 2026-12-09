import re

from piicz import checksums, templates
from piicz.names import SURNAMES, held_out
from piicz.world import World


def test_every_form_of_a_name_falls_on_the_same_side():
    assert all(len({held_out(form) for form in row}) == 1 for row in SURNAMES)
    assert held_out('Němec') == held_out('Němcová') == held_out('Němce')


def test_people_in_test_documents_have_names_that_training_documents_never_use():
    train = {part for i in range(200) for part in World(f'a{i}').person().name['nom'].split()}
    test = {part for i in range(200) for part in World(f'b{i}', test_names=True).person().name['nom'].split()}
    assert not train & test and not any(held_out(name) for name in train) and all(held_out(name) for name in test)


def test_layouts_label_birth_dates_and_plates_and_use_valid_identifiers():
    for name, layout in (templates.TRAIN | templates.TEST).items():
        for i in range(20):
            doc = layout(World(f'{name}-{i}', test_names=name in templates.TEST))
            values = {label: doc.text[start:end] for start, end, label in doc.spans}
            # a birth date printed after its usual words is always a labelled span
            starts = {start for start, _, label in doc.spans if label == 'DATE_OF_BIRTH'}
            assert all(m.end() in starts for m in re.finditer(r'(nar\. |narozen\w*(\(a\))? |narození:? )', doc.text))
            if 'LICENCE_PLATE' in values:
                assert re.fullmatch(r'\d[A-Z][A-Z0-9] ?\d{4}', values['LICENCE_PLATE'])
            if 'BIRTH_NUMBER' in values:
                assert checksums.parse_rodne_cislo(values['BIRTH_NUMBER'])
            if 'COMPANY_ID' in values:
                assert checksums.is_ico(values['COMPANY_ID'])
