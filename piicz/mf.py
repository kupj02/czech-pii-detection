import csv
import re
from collections import Counter

from .checksums import is_ico

# A supplier with a legal form in its name is a company. Others may be sole traders, i.e. real people, and are left out.
LEGAL_FORM = re.compile(
    r'(?i)(?<!\w)(s\.\s?r\.\s?o\.|a\.\s?s\.|v\.\s?o\.\s?s\.|k\.\s?s\.|z\.\s?s\.|z\.\s?ú\.|o\.\s?p\.\s?s\.|s\.\s?p\.|družstvo)(?!\w)'
)


def suppliers(path: str) -> tuple[dict[str, str], Counter]:
    """Companies in the Ministry of Finance's open invoice records as {IČO: name}, and what the mod 11 check found.

    Source: https://data.mf.gov.cz/exports/faktury/faktury.csv
    """
    companies: dict[str, str] = {}
    audit: Counter = Counter()
    invalid = set()
    with open(path, encoding='utf-8', newline='') as f:
        for row in csv.DictReader(f):
            ico, name = (row.get('dodavatel_ičo') or '').strip(), (row.get('dodavatel_název') or '').strip()
            if not (re.fullmatch(r'\d{8}', ico) and name):
                continue
            if is_ico(ico):
                audit['rows with a valid IČO'] += 1
                if LEGAL_FORM.search(name):
                    companies.setdefault(ico, name)
            else:
                audit['rows with an invalid IČO'] += 1
                invalid.add(ico)
    audit['distinct invalid IČO'] = len(invalid)
    audit['companies with a legal form'] = len(companies)
    return companies, audit
