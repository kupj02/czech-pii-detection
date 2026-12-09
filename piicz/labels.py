# Personal data is masked before text reaches a hosted model; business identifiers are kept, because a reply needs
# them and they are public. A DIČ is one or the other: CZ + rodné číslo belongs to a person, CZ + IČO to a company.
MASK = {
    'PERSON': 'name of a natural person without titles (pan, paní, Ing.), in any grammatical case, including a given '
              'name alone',
    'ADDRESS': 'postal address of a natural person, from the street to the town; a town alone is not an address',
    'PHONE': 'telephone number',
    'EMAIL': 'e-mail address',
    'BIRTH_NUMBER': 'Czech birth number (rodné číslo), with or without the slash',
    'DATE_OF_BIRTH': 'date of birth of a natural person; any other date is not extracted',
    'PERSONAL_TAX_ID': 'tax ID (DIČ) of a natural person: CZ followed by their 9 or 10 digit birth number',
    'BANK_ACCOUNT': 'bank account number or IBAN',
    'ID_DOCUMENT': 'identity card, passport or driving licence number',
    'CARD': 'payment card number',
    'VOUCHER': 'gift voucher code',
    'LICENCE_PLATE': 'vehicle registration plate (SPZ)',
}
KEEP = {
    'COMPANY_ID': 'company identification number (IČO), 8 digits',
    'COMPANY_TAX_ID': 'tax ID (DIČ) of a company: CZ followed by its 8 digit IČO',
    'VAR_SYMBOL': 'variable symbol of a payment (variabilní symbol, VS)',
    'INVOICE': 'invoice, order or contract number',
}
LABELS = MASK | KEEP
