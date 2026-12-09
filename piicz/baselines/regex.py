import re

from pydantic_ai_harness.guardrails.detectors import DEFAULT_PII_PATTERNS

from ..checksums import is_iban, is_luhn
from ..data import Span

# The detector the e-mail assistant runs today: the harness patterns, then the CATC tenant patterns
# (mailassist tenants/catc/config.yaml at commit 0692f5c), applied in this order.
PATTERNS = {
    'iban': ('BANK_ACCOUNT', DEFAULT_PII_PATTERNS['iban']),
    'credit_card': ('CARD', DEFAULT_PII_PATTERNS['credit_card']),
    'us_ssn': ('ID_DOCUMENT', DEFAULT_PII_PATTERNS['us_ssn']),
    'email': ('EMAIL', DEFAULT_PII_PATTERNS['email']),
    'phone': ('PHONE', '(?<![\\w-])(?<!IČO )(?<!IČO: )(?<!symbol )(?<!symbol: )(?:(?:\\+|00)\\d{3}[ -]?)?\\d{3}[ /-]?\\d{2,3}[ -]?\\d{2,3}(?:[ -]?\\d{2})?(?!\\w)'),
    'voucher_code': ('VOUCHER', '(?<![A-Za-z0-9])(?<!IČO )(?<!IČO: )(?<!symbol )(?<!symbol: )(?:[A-Z]{2,5}-?\\d{4,10}|\\d{6,10})(?![A-Za-z0-9])'),
    'voucher_code_alnum': ('VOUCHER', '(?i)(?:(?<=č\\. )|(?<=č\\.)|(?<=voucher )|(?<=voucheru )|(?<=poukaz )|(?<=poukazu )|(?<=kód )|(?<=code )|(?<=voucher: )|(?<=voucheru: )|(?<=poukaz: )|(?<=poukazu: )|(?<=kód: )|(?<=code: ))(?=[a-z0-9]*\\d)[a-z0-9]{6,12}(?![a-z0-9])'),
}  # fmt: skip


VALID = {'iban': is_iban, 'credit_card': is_luhn}


def detect(text: str) -> list[Span]:
    spans = []
    for name, (label, pattern) in PATTERNS.items():
        for m in re.finditer(pattern, text):
            if VALID.get(name, bool)(m.group()):
                spans.append(Span(m.start(), m.end(), label))
                # a later pattern must not match inside what an earlier one took, as in the production detector
                text = text[: m.start()] + '\0' * len(m.group()) + text[m.end() :]
    return spans


if __name__ == '__main__':  # python -m piicz.baselines.regex data/test.jsonl > runs/regex.jsonl
    import json
    import sys

    from ..data import read

    for doc in read(sys.argv[1]):
        print(json.dumps({'id': doc.id, 'spans': detect(doc.text)}))
