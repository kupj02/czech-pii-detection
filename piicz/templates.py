from datetime import date, timedelta

from .checksums import iban
from .render import Rendered, render
from .world import Company, Person, SoleTrader, World

SIMULATORS = ('Boeing 737 NG', 'Boeing 737 Classic', 'Airbus A320', 'ATR 72', 'L-410 Turbolet')
COURSES = ('Multi Crew Cooperation (MCC)', 'Jet Orientation Course (JOC)', 'typová kvalifikace B737',
           'kurz CRM pro piloty', 'osvěžovací výcvik A320')
ITEMS = (('Let na simulátoru {sim} (60 min)', 4990), ('Let na simulátoru {sim} (90 min)', 6990),
         ('Pronájem učebny (4 h)', 3200), ('Konzultace', 1500), ('Lektorské služby', 2400),
         ('Překlad technické dokumentace', 8700), ('Grafické práce', 5600), ('Instruktor – briefing', 1200))


def money(amount: int) -> str:
    return f'{amount:,}'.replace(',', ' ') + ',00 Kč'


def ico_line(w: World, ico: str) -> Rendered:
    return render(w.choice(['IČO: {COMPANY_ID:v}', 'IČ: {COMPANY_ID:v}', 'IČO {COMPANY_ID:v}', 'IČ {COMPANY_ID:v}']), v=ico)


def dic_line(w: World, dic: str | None, label: str) -> Rendered:
    if dic is None:
        return render(w.choice(['Neplátce DPH', 'Není plátce DPH.', 'DIČ: –']))
    return render(w.choice([f'DIČ: {{{label}:v}}', f'DIČ {{{label}:v}}', f'VAT: {{{label}:v}}']), v=dic)


def company_block(w: World, c: Company, inline: bool = False) -> Rendered:
    sep = ', ' if inline else '\n'
    template = sep.join(['{name}', '{address}', '{ico}', '{dic}'])
    return render(template, name=c.name, address=c.address.replace('\n', ', ') if inline else c.address,
                  ico=ico_line(w, c.ico), dic=dic_line(w, c.dic, 'COMPANY_TAX_ID'))


def trader_block(w: World, t: SoleTrader, inline: bool = False) -> Rendered:
    sep = ', ' if inline else '\n'
    parts = ['{PERSON:name}', '{ADDRESS:address}', '{ico}', '{dic}']
    if not inline and w.chance(0.5):
        parts.append('Fyzická osoba zapsaná v živnostenském rejstříku.')
    p = t.person
    return render(sep.join(parts), name=p.name['nom'], address=p.address.replace('\n', ', ') if inline else p.address,
                  ico=ico_line(w, t.ico), dic=dic_line(w, t.dic, 'PERSONAL_TAX_ID'))


def person_block(w: World, p: Person, inline: bool = False) -> Rendered:
    return render(('{PERSON:name}, {ADDRESS:address}' if inline else '{PERSON:name}\n{ADDRESS:address}'),
                  name=p.name['nom'], address=p.address.replace('\n', ', ') if inline else p.address)


def parties(w: World, inline: bool = False) -> tuple[Rendered, Rendered, str]:
    """Supplier and customer blocks and the supplier's account. Either side may be a company, a sole trader or,
    for the customer, a private person."""
    if w.chance(0.35):
        trader = w.sole_trader()
        supplier, account = trader_block(w, trader, inline), trader.person.account
    else:
        company = w.company()
        supplier, account = company_block(w, company, inline), company.account
    customer = person_block(w, w.person(), inline) if w.chance(0.5) else company_block(w, w.company(), inline)
    return supplier, customer, account


def invoice_items(w: World) -> tuple[str, int]:
    lines, total = [], 0
    for _ in range(w.rng.randrange(1, 4)):
        text, price = w.choice(ITEMS)
        qty = w.rng.randrange(1, 4)
        total += qty * price
        lines.append(f'{qty}× {text.format(sim=w.choice(SIMULATORS))}  {money(qty * price)}')
    return '\n'.join(lines), total


def invoice_dates(w: World) -> tuple[date, date]:
    issued = date(2026, 1, 1) + timedelta(days=w.rng.randrange(330))
    return issued, issued + timedelta(days=w.choice([7, 14, 14, 30]))


def payment_ids(w: World) -> tuple[str, str]:
    number = w.invoice_number()
    digits = ''.join(ch for ch in number if ch.isdigit())[-10:]
    return number, digits if w.chance(0.7) else f'{w.rng.randrange(10**7, 10**10)}'


def invoice_classic(w: World) -> Rendered:
    supplier, customer, account = parties(w)
    number, vs = payment_ids(w)
    issued, due = invoice_dates(w)
    items, total = invoice_items(w)
    issuer = w.person()
    footer = w.choice([
        render('Vystavil: {PERSON:n}, tel. {PHONE:t}', n=issuer.name['nom'], t=issuer.phone),
        render('Vystavila: {PERSON:n} ({EMAIL:e})', n=issuer.name['nom'], e=issuer.email),
        render('Děkujeme za Vaši platbu.'),
    ])
    return render(
        w.choice(['FAKTURA – DAŇOVÝ DOKLAD č. {INVOICE:number}', 'Faktura č. {INVOICE:number}',
                  'FAKTURA {INVOICE:number}'])
        + '\n\nDodavatel:\n{supplier}\n\nOdběratel:\n{customer}\n\n'
        + 'Datum vystavení: {issued}\nDatum splatnosti: {due}\nForma úhrady: převodem\n'
        + 'Číslo účtu: {BANK_ACCOUNT:account}\n'
        + w.choice(['IBAN: {BANK_ACCOUNT:iban}\n', ''])
        + 'Variabilní symbol: {VAR_SYMBOL:vs}\n\n{items}\n\nCelkem k úhradě: {total}\n\n{footer}',
        number=number, supplier=supplier, customer=customer, issued=w.date(issued), due=w.date(due),
        account=account, iban=iban(account), vs=vs, items=items, total=money(total), footer=footer,
    )


def invoice_compact(w: World) -> Rendered:
    supplier, customer, account = parties(w, inline=True)
    number, vs = payment_ids(w)
    issued, due = invoice_dates(w)
    _, total = invoice_items(w)
    return render(
        'Faktura {INVOICE:number} | vystaveno {issued} | splatnost {due}\n'
        'Dodavatel: {supplier}\nOdběratel: {customer}\n'
        + w.choice(['Úhradu {total} prosíme na účet {BANK_ACCOUNT:account}, VS {VAR_SYMBOL:vs}.',
                    'K úhradě {total}, účet {BANK_ACCOUNT:account}, var. symbol {VAR_SYMBOL:vs}.']),
        number=number, issued=w.date(issued), due=w.date(due), supplier=supplier, customer=customer,
        total=money(total), account=account, vs=vs,
    )


def invoice_bilingual(w: World) -> Rendered:
    supplier, customer, account = parties(w)
    number, vs = payment_ids(w)
    issued, due = invoice_dates(w)
    items, total = invoice_items(w)
    return render(
        'INVOICE / FAKTURA No. {INVOICE:number}\n\nSupplier / Dodavatel:\n{supplier}\n\n'
        'Customer / Odběratel:\n{customer}\n\nIssue date / Datum vystavení: {issued}\n'
        'Due date / Splatnost: {due}\nBank account / Číslo účtu: {BANK_ACCOUNT:account}\n'
        'IBAN: {BANK_ACCOUNT:iban}\nVariable symbol / Variabilní symbol: {VAR_SYMBOL:vs}\n\n{items}\n\n'
        'Total / Celkem: {total}',
        number=number, supplier=supplier, customer=customer, issued=w.date(issued), due=w.date(due),
        account=account, iban=iban(account), vs=vs, items=items, total=money(total),
    )


def email_booking(w: World) -> Rendered:
    sender = w.person()
    relative = w.person(inflected=True, adult=False)
    booking = date(2026, 12, 1) + timedelta(days=w.rng.randrange(90))
    a = 'a' if sender.female else ''  # the sender's verbs agree with their gender
    child, my, my_acc, child_acc, born = (
        ('dcera', 'moje', 'moji', 'dceru', 'narozenou') if relative.female else ('syn', 'můj', 'mého', 'syna', 'narozeného')
    )
    sentences = [
        render(w.choice([
            f'mám dárkový poukaz na let v simulátoru {{sim}} a rád{a} bych ho uplatnil{a} v termínu kolem {{d}}.',
            f'chtěl{a} bych objednat let na simulátoru {{sim}}, ideálně {{d}} odpoledne.',
            'k Vánocům jsme koupili poukaz na {sim} a chtěli bychom si domluvit termín, nejlépe {d}.',
        ]), sim=w.choice(SIMULATORS), d=w.date(booking)),
        render(w.choice([
            f'Poletí {my} {child} {{PERSON:nom}} (nar. {{DATE_OF_BIRTH:born}}).',
            f'Poukaz je pro {my_acc} {child_acc} {{PERSON:acc}}, {born} {{DATE_OF_BIRTH:born}}.',
        ]), nom=relative.first['nom'], acc=relative.name['acc'], born=w.date(relative.born)),
    ]
    if w.chance(0.6):
        sentences.append(render(w.choice(['Kód poukazu: {VOUCHER:code}', 'Číslo poukazu je {VOUCHER:code}.',
                                          'Posílám kód voucheru {VOUCHER:code} k ověření.']), code=w.voucher()))
    if w.chance(0.5):
        sentences.append(render('Poukaz prosím pošlete na adresu {ADDRESS:a}.', a=sender.address.replace('\n', ', ')))
    if w.chance(0.3):
        sentences.append(render(w.choice(['Přijedeme autem ({LICENCE_PLATE:plate}), prosím o parkovací místo.',
                                          'Parkovat budeme vozem s registrační značkou {LICENCE_PLATE:plate}.']),
                                plate=w.plate()))
    sentences.append(render(w.choice([
        'Kontaktovat mě můžete na čísle {PHONE:p}.', 'Jsem k zastižení na {PHONE:p} nebo na {EMAIL:e}.',
        'Telefon: {PHONE:p}',
    ]), p=sender.phone, e=sender.email))
    body = render('\n'.join(f'{{s{i}}}' for i in range(len(sentences))), **{f's{i}': s for i, s in enumerate(sentences)})
    return render('Dobrý den,\n\n{body}\n\nS pozdravem\n{PERSON:name}', body=body, name=sender.name['nom'])


def email_billing(w: World) -> Rendered:
    company = w.company()
    contact = w.person(inflected=True)
    order = w.invoice_number()
    title = 'paní' if contact.female else 'pana'
    return render(
        w.choice(['Dobrý den,\nprosím o vystavení faktury za objednávku č. {INVOICE:order} na naši firmu:',
                  'Dobrý den,\nfakturu za objednávku {INVOICE:order} prosím vystavte na tyto údaje:'])
        + '\n\n{block}\n\n'
        + w.choice([f'Fakturu prosím zašlete k rukám {title} {{PERSON:gen}} na {{EMAIL:e}}.',
                    'Kontaktní osoba: {PERSON:nom}, tel. {PHONE:p}, e-mail {EMAIL:e}.'])
        + '\n\nDěkuji\n{PERSON:first}',
        order=order, block=company_block(w, company, inline=w.chance(0.3)), gen=contact.name['gen'],
        nom=contact.name['nom'], e=contact.email, p=contact.phone, first=contact.first['nom'],
    )


def web_form(w: World) -> Rendered:
    p = w.person()
    term = render(w.choice(['{d}', 'dle dohody']), d=w.date(date(2027, 1, 1) + timedelta(days=w.rng.randrange(120))))
    return render(
        'Od: {PERSON:name} <{EMAIL:e}>\nKurz: {course}\nTermín: {term}\nTelefon: {PHONE:p}\n'
        + w.choice(['Datum narození: {DATE_OF_BIRTH:born}\n', ''])
        + w.choice(['SPZ vozidla pro vjezd do areálu: {LICENCE_PLATE:plate}\n', '', ''])
        + 'Zpráva: {message}\n--\nThis e-mail was sent from a contact form',
        name=p.name['nom'], e=p.email, course=w.choice(COURSES), term=term, p=p.phone, born=w.date(p.born),
        plate=w.plate(),
        message=w.choice(['Dobrý den, kdy bude další termín?', 'Prosím o zaslání ceny a podmínek přijetí.',
                          'Mám zájem o kurz, ozvěte se mi prosím.']),
    )


def course_registration(w: World) -> Rendered:
    p = w.person()
    employer = w.company()
    lines = ['Dobrý den, posílám údaje k přihlášce na kurz {course}:', '', 'Jméno a příjmení: {PERSON:name}',
             'Datum narození: {DATE_OF_BIRTH:born}', 'Rodné číslo: {BIRTH_NUMBER:rc}']
    if w.chance(0.6):
        lines.append(w.choice(['Číslo OP: {ID_DOCUMENT:op}', 'Číslo občanského průkazu: {ID_DOCUMENT:op}']))
    lines += ['Trvalé bydliště: {ADDRESS:address}', 'Telefon: {PHONE:p}']
    if w.chance(0.3):
        lines.append(w.choice(['Přijedu autem, SPZ {LICENCE_PLATE:plate}.', 'Parkování: vůz {LICENCE_PLATE:plate}']))
    lines += ['',
              'Kurz hradí zaměstnavatel {employer}, IČO {COMPANY_ID:ico}.']
    if w.chance(0.5):
        lines.append('Zálohu pošlu z účtu {BANK_ACCOUNT:account}.')
    lines += ['', 'Děkuji', '{PERSON:first}']
    return render('\n'.join(lines), course=w.choice(COURSES), name=p.name['nom'], born=w.date(p.born),
                  rc=p.rodne_cislo, op=p.id_card, address=p.address.replace('\n', ', '), p=p.phone,
                  employer=employer.name, ico=employer.ico, account=p.account, first=p.name['nom'].split()[0],
                  plate=w.plate())


def contract(w: World) -> Rendered:
    provider = w.company()
    client = w.person()
    agent = w.person()
    return render(
        'SMLOUVA O POSKYTNUTÍ VÝCVIKU č. {INVOICE:number}\n\nSmluvní strany:\n\n'
        '{org}, se sídlem {org_address}, IČO: {COMPANY_ID:ico}{dic}\n'
        'jednající: {PERSON:agent}, jednatel\n(dále jen „poskytovatel“)\n\na\n\n'
        '{PERSON:client}, nar. {DATE_OF_BIRTH:born}, r. č. {BIRTH_NUMBER:rc}, bytem {ADDRESS:address}\n'
        'číslo účtu: {BANK_ACCOUNT:account}\n(dále jen „objednatel“)\n\n'
        'Výcvik proběhne na simulátoru {sim} dne {day}.\n\nV Praze dne {signed}',
        number=w.invoice_number(), org=provider.name, org_address=provider.address.replace('\n', ', '),
        ico=provider.ico, dic=render(', DIČ: {COMPANY_TAX_ID:v}', v=provider.dic) if provider.dic else '',
        agent=agent.name['nom'], client=client.name['nom'], born=w.date(client.born), rc=client.rodne_cislo,
        address=client.address.replace('\n', ', '), account=client.account, sim=w.choice(SIMULATORS),
        day=w.date(date(2027, 1, 1) + timedelta(days=w.rng.randrange(120))), signed=w.date(date(2026, 12, 1)),
    )


def email_voucher(w: World) -> Rendered:
    sender = w.person()
    a = 'a' if sender.female else ''
    return render(
        'Dobrý den,\n\n'
        + w.choice([f'dostal{a} jsem od Vás poukaz {{VOUCHER:code}} a chtěl{a} bych ověřit, do kdy platí.',
                    'prosím o ověření platnosti poukazu č. {VOUCHER:code}.',
                    f'poukaz s kódem {{VOUCHER:code}} mi brzy propadne, rád{a} bych ho prodloužil{a}.'])
        + '\n' + w.choice(['Ozvěte se mi prosím na {PHONE:p}.', 'Odpověď prosím pošlete na {EMAIL:e}.'])
        + '\n\nDěkuji\n{PERSON:name}',
        code=w.voucher(), p=sender.phone, e=sender.email, name=sender.name['nom'],
    )


def email_refund(w: World) -> Rendered:
    p = w.person()
    a = 'a' if p.female else ''
    order, vs = payment_ids(w)
    day = date(2027, 1, 1) + timedelta(days=w.rng.randrange(120))
    lines = [
        render(w.choice([
            'ze zdravotních důvodů musím zrušit rezervaci č. {INVOICE:order} na {day}.',
            f'bohužel se nemohu zúčastnit kurzu {{course}} ({{day}}), objednávka {{INVOICE:order}}, kterou jsem už zaplatil{a}.',
        ]), order=order, day=w.date(day), course=w.choice(COURSES)),
        render(w.choice([
            'Zaplacenou částku {amount} prosím vraťte na účet {BANK_ACCOUNT:account}.',
            'Prosím o vrácení {amount} převodem na {BANK_ACCOUNT:account}, platba šla pod variabilním symbolem {VAR_SYMBOL:vs}.',
        ]), amount=money(w.choice([4990, 6990, 9980, 13980])), account=p.account, vs=vs),
        render(w.choice([
            'Pro ověření totožnosti: {PERSON:name}, datum narození {DATE_OF_BIRTH:born}.',
            f'Údaje pro ověření: {{PERSON:name}}, narozen{a} {{DATE_OF_BIRTH:born}}, bytem {{ADDRESS:address}}.',
        ]), name=p.name['nom'], born=w.date(p.born), address=p.address.replace('\n', ', ')),
    ]
    if w.chance(0.6):
        lines.append(render(w.choice(['V případě dotazů volejte {PHONE:p}.', 'Potvrzení pošlete na {EMAIL:e}.']),
                            p=p.phone, e=p.email))
    body = render('\n'.join(f'{{s{i}}}' for i in range(len(lines))), **{f's{i}': line for i, line in enumerate(lines)})
    return render('Dobrý den,\n\n{body}\n\nDěkuji a s pozdravem\n{PERSON:name}', body=body, name=p.name['nom'])


def participants(w: World) -> Rendered:
    employer = w.company()
    sender = w.person()
    rows = []
    for i in range(w.rng.randrange(2, 5)):
        p = w.person()
        rows.append(render(
            f'{i + 1}. {{PERSON:name}}, ' + w.choice(['nar. {DATE_OF_BIRTH:born}', 'narozen(a) {DATE_OF_BIRTH:born}'])
            + w.choice([', tel. {PHONE:p}', ', e-mail {EMAIL:e}', ', {EMAIL:e}, {PHONE:p}'])
            + w.choice(['', '', ', přijede vozem {LICENCE_PLATE:plate}']),
            name=p.name['nom'], born=w.date(p.born), p=p.phone, e=p.email, plate=w.plate(),
        ))
    listing = render('\n'.join(f'{{r{i}}}' for i in range(len(rows))), **{f'r{i}': row for i, row in enumerate(rows)})
    return render(
        'Dobrý den,\n\nposíláme seznam účastníků kurzu {course} v termínu od {day}:\n\n{listing}\n\n'
        'Fakturu prosím vystavte na: {block}\nNaše objednávka má číslo {INVOICE:order}.\n\n'
        'S pozdravem\n{PERSON:sender}\n{employer}',
        course=w.choice(COURSES), day=w.date(date(2027, 1, 1) + timedelta(days=w.rng.randrange(120))),
        listing=listing, block=company_block(w, employer, inline=True), order=w.invoice_number(),
        sender=sender.name['nom'], employer=employer.name,
    )


# Layouts the models train on, and layouts kept for the test so that it measures more than memorised templates
TRAIN = {'invoice_classic': invoice_classic, 'invoice_compact': invoice_compact, 'email_billing': email_billing,
         'email_voucher': email_voucher, 'web_form': web_form, 'course_registration': course_registration}
TEST = {'invoice_bilingual': invoice_bilingual, 'contract': contract, 'email_booking': email_booking,
        'email_refund': email_refund, 'participants': participants}
