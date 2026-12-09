import random
import unicodedata
from dataclasses import dataclass
from datetime import date, timedelta

from faker import Faker
from faker.providers.person.cs_CZ import Provider as Czech

from . import checksums
from .names import CASES, FEMALE_FIRST, MALE_FIRST, SURNAMES, female_surname, held_out

MONTHS = ('ledna', 'února', 'března', 'dubna', 'května', 'června', 'července', 'srpna', 'září', 'října',
          'listopadu', 'prosince')
MAIL_DOMAINS = ('seznam.cz', 'email.cz', 'gmail.com', 'centrum.cz', 'post.cz', 'icloud.com', 'outlook.com')
MOBILE_PREFIXES = ('601', '602', '603', '604', '605', '606', '607', '608', '702', '703', '704', '720', '721', '723',
                   '724', '725', '728', '730', '731', '732', '734', '736', '737', '739', '773', '775', '777', '792')


@dataclass
class Person:
    name: dict[str, str]  # full name by case: nom, gen, dat, acc
    first: dict[str, str]
    female: bool
    born: date
    rodne_cislo: str
    address: str
    email: str
    phone: str
    account: str
    id_card: str


@dataclass
class Company:
    name: str
    ico: str
    dic: str | None  # None when the company is not a VAT payer
    address: str
    account: str
    web: str


@dataclass
class SoleTrader:
    """OSVČ: a natural person in business. The IČO is public, the name, seat and DIČ are personal data."""

    person: Person
    ico: str
    dic: str | None
    trade: str


class World:
    """Random, internally consistent people, companies and documents for one seed."""

    def __init__(self, seed: int | str, companies: list[tuple[str, str]] | None = None, test_names: bool = False):
        self.rng = random.Random(seed)
        self.companies = companies  # real (IČO, name) pairs; without them companies are invented
        self.test_names = test_names  # people get the names kept for test documents
        self.fake = Faker('cs_CZ')
        self.fake.seed_instance(self.rng.randrange(2**32))

    def choice(self, options):
        return self.rng.choice(options)

    def chance(self, p: float) -> bool:
        return self.rng.random() < p

    def name(self, names):
        """One of `names` (strings, or rows whose first item is the nominative) that belongs to this split."""
        return self.choice([n for n in names if held_out(n if isinstance(n, str) else n[0]) == self.test_names])

    def date(self, d: date) -> str:
        return self.choice([
            f'{d.day}. {d.month}. {d.year}', f'{d.day}.{d.month}.{d.year}', f'{d:%d.%m.%Y}',
            f'{d.day}. {MONTHS[d.month - 1]} {d.year}', d.isoformat(),
        ])

    def address(self) -> str:
        street = f'{self.fake.street_name()} {self.fake.building_number()}'
        if self.chance(0.3):
            street += f'/{self.rng.randrange(1, 60)}'
        city = self.fake.city()
        if city == 'Praha' or self.chance(0.1):
            city = f'Praha {self.rng.randrange(1, 11)}'
        separator = self.choice([', ', ', ', '\n'])
        return f'{street}{separator}{self.fake.postcode()} {city}'

    def phone(self) -> str:
        d = self.choice(MOBILE_PREFIXES) + f'{self.rng.randrange(10**6):06d}'
        return self.choice([
            f'+420 {d[:3]} {d[3:6]} {d[6:]}', f'{d[:3]} {d[3:6]} {d[6:]}', d, f'+420{d}', f'00420 {d[:3]} {d[3:6]} {d[6:]}',
        ])

    def person(self, female: bool | None = None, adult: bool = True, inflected: bool = False) -> Person:
        female = self.chance(0.5) if female is None else female
        if inflected:  # hand-written case forms
            first = dict(zip(CASES, self.name(FEMALE_FIRST if female else MALE_FIRST), strict=True))
            row = self.name(SURNAMES)
            last = dict(zip(CASES, female_surname(row[4]) if female else row[:4], strict=True))
        else:
            first = {'nom': self.name(Czech.first_names_female if female else Czech.first_names_male)}
            last = {'nom': self.name(Czech.last_names_female if female else Czech.last_names_male)}
        name = {c: f'{first[c]} {last[c]}' for c in first}
        today = date(2026, 12, 1)
        age = self.rng.randrange(19, 70) if adult else self.rng.randrange(8, 17)
        born = today - timedelta(days=age * 365 + self.rng.randrange(365))
        ascii_name = unicodedata.normalize('NFKD', f'{first["nom"]} {last["nom"]}').encode('ascii', 'ignore').decode()
        given, surname = ascii_name.lower().split(' ', 1)
        local = self.choice([f'{given}.{surname}', f'{given[0]}{surname}', f'{surname}.{given}',
                             f'{given}.{surname}{born:%y}', f'{surname}{self.rng.randrange(10, 99)}'])
        return Person(
            name=name, first=first, female=female, born=born,
            rodne_cislo=checksums.rodne_cislo(born, female, self.rng, slash=self.chance(0.7)),
            address=self.address(), email=f'{local.replace(" ", "")}@{self.choice(MAIL_DOMAINS)}',
            phone=self.phone(), account=checksums.bank_account(self.rng),
            id_card=f'{self.rng.randrange(10**8, 10**9)}',
        )

    def company(self) -> Company:
        ico, name = self.choice(self.companies) if self.companies else (checksums.random_ico(self.rng), self.fake.company())
        slug = unicodedata.normalize('NFKD', name.split()[0]).encode('ascii', 'ignore').decode().lower()
        return Company(
            name=name, ico=ico, dic=f'CZ{ico}' if self.chance(0.8) else None, address=self.address(),
            account=checksums.bank_account(self.rng), web=f'www.{slug.strip(",.")}.cz',
        )

    def sole_trader(self) -> SoleTrader:
        person = self.person()
        return SoleTrader(
            person=person, ico=checksums.random_ico(self.rng),
            dic=f'CZ{person.rodne_cislo.replace("/", "")}' if self.chance(0.6) else None,
            trade=self.choice(['Překladatelské služby', 'Účetní služby', 'Grafický design', 'IT konzultace',
                               'Lektorská činnost', 'Fotografické služby', 'Truhlářství']),
        )

    def plate(self) -> str:
        region = self.choice('ABCEHJKLMPSTUZ')
        serial = f'{self.rng.randrange(1, 10)}{region}{self.choice("ABCDEFHJKLMNPRSTUVXYZ0123456789")}'
        return self.choice([f'{serial} {self.rng.randrange(10**4):04d}', f'{serial}{self.rng.randrange(10**4):04d}'])

    def voucher(self) -> str:
        letters = ''.join(self.rng.choices('ABCDEFGHJKLMNPQRSTUVWXYZ', k=self.rng.randrange(2, 5)))
        alnum = ''.join(self.rng.choices('ABCDEFGHJKLMNPQRSTUVWXYZ23456789', k=8))
        return self.choice([f'SIM-{self.rng.randrange(10**5, 10**7)}', f'{letters}{self.rng.randrange(10**5, 10**8)}',
                            alnum if any(ch.isdigit() for ch in alnum) else alnum[:-1] + '7'])

    def invoice_number(self, year: int = 2026) -> str:
        n = self.rng.randrange(1, 10000)
        return self.choice([f'{year}{n:04d}', f'{year}{n:06d}', f'FV{year}{n:04d}', f'FV-{year}-{n:04d}',
                            f'{year % 100}{self.rng.randrange(10**6, 10**7)}', f'INV-{year}-{n:03d}'])
