import random
from datetime import date

import pytest

from piicz import checksums as c


@pytest.mark.parametrize('ico', ['68407700', '00216208', '25596641', '47114304'])
def test_real_ico_pass(ico):
    assert c.is_ico(ico)


@pytest.mark.parametrize('ico', ['12345678', '68407701', '6840770', '6840770a'])
def test_wrong_ico_fail(ico):
    assert not c.is_ico(ico)


@pytest.mark.parametrize(('rc', 'born', 'female'), [
    ('900101/1239', date(1990, 1, 1), False),
    ('9051011233', date(1990, 1, 1), True),
    ('451231/123', date(1945, 12, 31), False),
])
def test_rodne_cislo_parses(rc, born, female):
    assert c.parse_rodne_cislo(rc) == (born, female)


@pytest.mark.parametrize('rc', ['900101/1234', '901301/1236', '900132/1238', '9001011', '90-0101/1239'])
def test_wrong_rodne_cislo_fails(rc):
    assert c.parse_rodne_cislo(rc) is None


def test_generated_values_pass_their_validators():
    rng = random.Random(0)
    for _ in range(2000):
        born = date(rng.randrange(1954, 2015), rng.randrange(1, 13), rng.randrange(1, 29))
        female = rng.random() < 0.5
        rc = c.rodne_cislo(born, female, rng, slash=rng.random() < 0.5)
        assert c.parse_rodne_cislo(rc) == (born, female)
        ico = c.random_ico(rng)
        assert c.is_ico(ico) and c.dic_kind('CZ' + ico) == 'company'
        assert c.dic_kind('CZ' + rc.replace('/', '')) == 'person'
        account = c.bank_account(rng)
        assert c.is_bank_account(account) and c.is_iban(c.iban(account))


def test_known_account_and_its_iban():
    # the IBAN Czech banks print as an example
    assert c.is_bank_account('19-2000145399/0800')
    assert c.iban('19-2000145399/0800') == 'CZ65 0800 0000 1920 0014 5399'
    assert not c.is_bank_account('19-123456789/0100')


def test_luhn():
    assert c.is_luhn('4111 1111 1111 1111') and not c.is_luhn('4111 1111 1111 1112')
    assert c.with_luhn('4111-1111-1111-1112') == '4111-1111-1111-1111'
