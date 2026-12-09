import random
from datetime import date

ICO_WEIGHTS = (8, 7, 6, 5, 4, 3, 2)
# Czech National Bank decree 169/2011: the prefix and the account number each sum to a multiple of 11
PREFIX_WEIGHTS = (10, 5, 8, 4, 2, 1)
NUMBER_WEIGHTS = (6, 3, 7, 9, 10, 5, 8, 4, 2, 1)
BANK_CODES = ('0100', '0300', '0600', '0800', '2010', '2700', '3030', '5500', '6210')


def ico_check_digit(first7: str) -> int:
    s = sum(w * int(d) for w, d in zip(ICO_WEIGHTS, first7, strict=True))
    return (11 - s % 11) % 10


def is_ico(value: str) -> bool:
    return len(value) == 8 and value.isdigit() and int(value[7]) == ico_check_digit(value[:7])


def random_ico(rng: random.Random) -> str:
    first7 = f'{rng.randrange(10**7):07d}'
    return first7 + str(ico_check_digit(first7))


def parse_rodne_cislo(value: str) -> tuple[date, bool] | None:
    """Birth date and whether the person is female, or None when `value` is not a valid rodné číslo.

    Ten digits from 1954 on, the whole number divisible by 11 (or the first nine digits giving remainder 10 and a
    final 0, issued until 1985). Nine digits, without a check digit, before 1954. Women have 50 added to the month,
    and since 2004 a further 20 may be added when a day's serial numbers run out.
    """
    digits = value.replace('/', '')
    if not digits.isdigit() or len(digits) not in (9, 10) or value.count('/') > 1:
        return None
    if '/' in value and value.index('/') != 6:
        return None
    yy, mm, dd = int(digits[:2]), int(digits[2:4]), int(digits[4:6])
    if len(digits) == 9:
        if yy >= 54:
            return None
        year = 1900 + yy
    else:
        head, last = int(digits[:9]), int(digits[9])
        if not (int(digits) % 11 == 0 or (head % 11 == 10 and last == 0)):
            return None
        year = 1900 + yy if yy >= 54 else 2000 + yy
    female = mm > 50
    month = mm - 50 if female else mm
    if month > 20 and year >= 2004:
        month -= 20
    try:
        return date(year, month, dd), female
    except ValueError:
        return None


def rodne_cislo(born: date, female: bool, rng: random.Random, slash: bool = True) -> str:
    """A valid rodné číslo for someone born on `born` (1954 or later)."""
    if born.year < 1954:
        raise ValueError('rodné číslo before 1954 has no check digit; generate only 1954 and later')
    month = born.month + (50 if female else 0)
    if born.year >= 2004 and rng.random() < 0.05:
        month += 20
    while True:
        head = f'{born:%y}{month:02d}{born:%d}{rng.randrange(1000):03d}'
        if int(head) % 11 != 10:  # serials that would need the pre-1985 exception are not issued any more
            break
    value = head + str(int(head) % 11)
    return f'{value[:6]}/{value[6:]}' if slash else value


def dic_kind(value: str) -> str | None:
    """'company' for CZ + IČO, 'person' for CZ + rodné číslo, None otherwise."""
    if not value.startswith('CZ'):
        return None
    rest = value[2:]
    if len(rest) == 8 and is_ico(rest):
        return 'company'
    if len(rest) in (9, 10) and parse_rodne_cislo(rest):
        return 'person'
    return None


def _weighted_ok(digits: str, weights: tuple[int, ...]) -> bool:
    return sum(w * int(d) for w, d in zip(weights, digits.zfill(len(weights)), strict=True)) % 11 == 0


def is_bank_account(value: str) -> bool:
    """Domestic format `[prefix-]number/bank`, both parts passing their mod-11 check."""
    account, _, bank = value.partition('/')
    prefix, _, number = account.rpartition('-')
    return (
        len(bank) == 4 and bank.isdigit() and number.isdigit() and 2 <= len(number) <= 10
        and (not prefix or (prefix.isdigit() and len(prefix) <= 6 and _weighted_ok(prefix, PREFIX_WEIGHTS)))
        and _weighted_ok(number, NUMBER_WEIGHTS) and int(number) > 0
    )


def _random_weighted(rng: random.Random, weights: tuple[int, ...], min_digits: int) -> str:
    while True:
        value = str(rng.randrange(10 ** (min_digits - 1), 10 ** len(weights)))
        if _weighted_ok(value, weights):
            return value


def bank_account(rng: random.Random) -> str:
    prefix = _random_weighted(rng, PREFIX_WEIGHTS, 2) if rng.random() < 0.3 else ''
    number = _random_weighted(rng, NUMBER_WEIGHTS, 6)
    return f'{prefix + "-" if prefix else ""}{number}/{rng.choice(BANK_CODES)}'


def iban(account: str, spaced: bool = True) -> str:
    """ISO 13616 IBAN for a domestic account number."""
    rest, _, bank = account.partition('/')
    prefix, _, number = rest.rpartition('-')
    bban = bank + prefix.zfill(6) + number.zfill(10)
    check = 98 - int(bban + '123500') % 97  # C = 12, Z = 35, then '00'
    value = f'CZ{check:02d}{bban}'
    return ' '.join(value[i : i + 4] for i in range(0, len(value), 4)) if spaced else value


def is_iban(value: str) -> bool:
    compact = value.replace(' ', '')
    if not (compact[:2].isalpha() and compact[2:].isalnum()):
        return False
    rearranged = compact[4:] + compact[:4]
    return int(''.join(str(int(c, 36)) for c in rearranged)) % 97 == 1


def is_luhn(value: str) -> bool:
    """The check every payment card number satisfies."""
    digits = [int(ch) for ch in value if ch.isdigit()][::-1]
    return bool(digits) and sum(d if i % 2 == 0 else sum(divmod(d * 2, 10)) for i, d in enumerate(digits)) % 10 == 0


def with_luhn(value: str) -> str:
    """`value` with its last digit changed so that it passes the Luhn check; separators stay as they are."""
    last = max(i for i, ch in enumerate(value) if ch.isdigit())
    return next(v for d in '0123456789' if is_luhn(v := value[:last] + d + value[last + 1 :]))
