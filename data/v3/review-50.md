# Ruční kontrola anotací: 50 testovacích dokumentů

Každý označený údaj je v textu zapsaný jako ⟦hodnota|TYP⟧. U každého dokumentu doplň řádek `Verdikt:`.
Napiš `ok`, nebo chybu: `chybí` (údaj není označený), `typ` (špatný typ), `hranice` (označeno víc nebo míň),
`navíc` (označené něco, co údaj není). K chybě připiš hodnotu, které se týká.

Typy: PERSON, ADDRESS, PHONE, EMAIL, BIRTH_NUMBER, DATE_OF_BIRTH, PERSONAL_TAX_ID, BANK_ACCOUNT, ID_DOCUMENT, CARD, VOUCHER, LICENCE_PLATE, COMPANY_ID, COMPANY_TAX_ID, VAR_SYMBOL, INVOICE.

Verdikty navrhl jazykový model 9. 12. 2026; sporný typ případu (dokumenty 6, 13, 15 a 18) rozhodl autor.

## 1. openpii-20634243 (openpii)

```text
Formulář pro registraci rozhodčího:
Jméno: ⟦Alard Matli|PERSON⟧
Datum narození: ⟦April 8, 1945|DATE_OF_BIRTH⟧
Věk: 65
Pohlaví: M
Identifikační číslo: ⟦111895232|ID_DOCUMENT⟧
Telefon: ⟦01462 488037|PHONE⟧
Adresa: ⟦6;222 č. 2039/7c, 613 00 Most Souš|ADDRESS⟧
Daňové číslo: ⟦CZ8001254844|PERSONAL_TAX_ID⟧
```

Verdikt: ok

## 2. openpii-20631235 (openpii)

```text
Naše společnost sídlí v 301 00 nečleněný Liberec Ruprechtice; kontakt: telefon ⟦+59 55058-0031|PHONE⟧, e‑mail ⟦AHD@protonmail.com|EMAIL⟧.
```

Verdikt: ok

## 3. openpii-20610629 (openpii)

```text
Pokud máte zájem o okamžité pronájem, prosím vyplňte formulář s vašimi údaji, jako je jméno ⟦Izabella Sothinathan Bosich|PERSON⟧, datum narození ⟦2020-05-01T00:00:00|DATE_OF_BIRTH⟧ a věk 40.
K dokončení smlouvy budeme potřebovat také váš daňový identifikátor ⟦CZ8857118677|PERSONAL_TAX_ID⟧ a číslo občanského průkazu ⟦924168894|ID_DOCUMENT⟧.
```

Verdikt: ok

## 4. openpii-20630584 (openpii)

```text
The final recommendation email, sent on 24/09/1941 by the procurement team, summarized that the selected cartography platform meets all functional requirements, cites the positive feedback from the pilot users (5 years old), and includes the attached contract draft referencing the vendor's tax ID (⟦CZ8707087950|PERSONAL_TAX_ID⟧) and billing address at ⟦Tusarova 4a, 619 00 Liberec|ADDRESS⟧.
```

Verdikt: ok

## 5. openpii-20630919 (openpii)

```text
Formulář: 
1. Jméno: ⟦Nydia|PERSON⟧
2. Příjmení: ⟦Decelle|PERSON⟧
3. Titul: Pan
4. Datum narození: ⟦July 22, 1960|DATE_OF_BIRTH⟧
5. Věk: 76
6. Pohlaví: O
7. Gender: Muž
8. E‑mail: ⟦T@aol.com|EMAIL⟧
9. Telefon: ⟦+42034984-2935|PHONE⟧
10. Adresa: ⟦Křelovská č. 223, Most Starý Most|ADDRESS⟧ – 638 00
11. Číslo občanského průkazu: ⟦097342588|ID_DOCUMENT⟧
12. Řidičský průkaz: ⟦L7NSUOD4OF|ID_DOCUMENT⟧
13. Sociální číslo: ⟦666113/8638|BIRTH_NUMBER⟧
14. Daňové identifikační číslo: ⟦CZ6661138638|PERSONAL_TAX_ID⟧
15. Číslo pasu: ⟦26401519|ID_DOCUMENT⟧
16. Číslo kreditní karty: ⟦371107381334899|CARD⟧
17. Současné datum: July/40
(Podpis: ___________________)
```

Verdikt: ok

## 6. openpii-20595250 (openpii)

```text
Formulář pro vrácení zboží – rozkládací tašky

Jméno: ⟦Harnet Landrieux|PERSON⟧
Datum narození: ⟦13/12/1973|DATE_OF_BIRTH⟧
Věk: 6 let
Pohlaví: M
Pohlaví (identita): Transgender
Adresa: ⟦Rochlická 431, 140 00 Liberec Ruprechtice|ADDRESS⟧
E‑mail: ⟦I@yahoo.com|EMAIL⟧
Telefon: ⟦028-6367-6405|PHONE⟧

Důvod vrácení (zvolte a upřesněte):
- poškozený výrobek (uveďte číslo šarže: ⟦EDZELLD08E|ID_DOCUMENT⟧)
- nesprávná velikost
- nesplňuje očekávanou funkčnost

Podpis: _______________________   Datum: 10/07/1936

Po obdržení vyplněného formuláře a originálního balení bude částka vrácena na účet spojený s číslem sociálního pojištění ⟦376203/0646|BIRTH_NUMBER⟧ nebo bankovním spojením dle Vašeho výběru.
```

Verdikt: ok (hodnota je označená podle toho, čím je, i když ji věta používá jinak)

## 7. openpii-20620292 (openpii)

```text
Vážený Paní ⟦De Giovanetti|PERSON⟧, v příloze naleznete návrh strategie pro proaktivní řešení týmových konfliktů, kde je klíčové sledovat July/24 a pravidelně kontrolovat spokojenost týmu pomocí e‑mailu na adresu ⟦Z@yahoo.com|EMAIL⟧; pokud se objeví nesrovnalosti, doporučuji okamžitě kontaktovat ⟦Muzafera Hertl|PERSON⟧ na telefonním čísle ⟦+420964.382 5821|PHONE⟧.
```

Verdikt: ok

## 8. openpii-20638439 (openpii)

```text
Vážený Pan ⟦Eniada Kemik|PERSON⟧, vaše žádost o specializovanou péči byla přijata dne April/68. Pro zpracování pojistného nároku potřebujeme kopii vašeho průkazu ⟦043928671|ID_DOCUMENT⟧ a číslo pojištění ⟦995920/2858|BIRTH_NUMBER⟧. Prosím, zašlete požadované dokumenty na e‑mail ⟦namgyaköll@tutanota.com|EMAIL⟧ do January/42.
```

Verdikt: ok

## 9. openpii-20624124 (openpii)

```text
Prosím, pošlete své kontaktní údaje – ⟦S@hotmail.com|EMAIL⟧ a ⟦045-947-2644|PHONE⟧ – spolu s informacemi o 83 a Nebinární pro registraci na retreat.
```

Verdikt: ok

## 10. openpii-20634507 (openpii)

```text
Choose your gender‑neutral identifier by selecting Žena or specify F if required by regulations.
```

Verdikt: ok

## 11. openpii-20630752 (openpii)

```text
Vážení zákazníci, dle nových regulací banky bude od 2010-07-18T00:00:00 povinné zadat číslo občanského průkazu ⟦619854325|ID_DOCUMENT⟧ při aktivaci upozornění na úspory. Pro podporu rovnosti nabízíme také genderově neutrální oslovení, jako například Nebinární.
```

Verdikt: ok

## 12. openpii-20602081 (openpii)

```text
Vážení Pan ⟦Djaber Behadin Ndengue|PERSON⟧, na základě analýzy počasí z 24 May 2002 jsme identifikovali vysoké riziko bouřkových větrů na frontě v oblasti Plzeň-město Plzeň 3. Prosíme o aktualizaci evakuačních plánů a o zaslání potvrzení na e‑mail ⟦K@hotmail.com|EMAIL⟧.
```

Verdikt: ok

## 13. openpii-20624685 (openpii)

```text
Při přípravě čaje se používá speciální voda, jejíž čistotu garantuje ⟦035202/4079|BIRTH_NUMBER⟧; proto je nutné předem otestovat kvalitu vody pomocí místní laboratoře v 305 40. Všechny detaily o dodavateli najdete v dokumentaci zaslané na telefon ⟦+68.69039 0071|PHONE⟧.
```

Verdikt: ok (hodnota je označená podle toho, čím je, i když ji věta používá jinak)

## 14. openpii-20635257 (openpii)

```text
Dnes jsem přistál v Plzeň Vinice Vinice a hned po příletu jsem se vydal na procházku po ⟦Na Žižkově č. 400|ADDRESS⟧, kde jsem potkal místního průvodce, Pan ⟦Harmanjot Nell Slüter|PERSON⟧. Ukázal mi svůj doklad ⟦763401740|ID_DOCUMENT⟧ a sdílel, že mu je 71 let, což mě přimělo přemýšlet o svých vlastních dobrodružstvích.
```

Verdikt: ok

## 15. openpii-20591555 (openpii)

```text
Zpráva na interním fóru: 
Uživatel ⟦Anna-Mia Real|PERSON⟧ (ID: ⟦705917/4342|BIRTH_NUMBER⟧) sdílel zajímavý úryvek ze své studie o konstrukčních prvcích jachet z období baroka. V textu uvádí, že tradiční šířka trupu byla často uvedena jako 2 metrů, což umožňovalo lepší stabilitu při silných větrech. 
Kromě toho popisuje, jak se v té době používaly speciální typy plachet, jejichž barvy a vzory lze dnes najít pod kódem ⟦3571629994700515|CARD⟧ v archivu Národního muzea. 
Autor žádá čtenáře o zpětnou vazbu a nabízí, že pošle detailní kopii originálního dokumentu (číslo pasu ⟦68878076|ID_DOCUMENT⟧) na vyžádání. 
Prosím, pokud máte další informace o historických lodních registrech, pošlete je na adresu ⟦saraherrdu@protonmail.com|EMAIL⟧ nebo telefonicky na ⟦06835-48721|PHONE⟧ .
```

Verdikt: ok (hodnota je označená podle toho, čím je, i když ji věta používá jinak)

## 16. openpii-20615951 (openpii)

```text
Vážená paní Slečna ⟦Wyss-Probst|PERSON⟧,

při poslední kontrolě Vašich osobních údajů jsme zaznamenali, že datum narození ⟦29/12/2016|DATE_OF_BIRTH⟧ neodpovídá informacím v registrovaném řidičském průkazu (⟦3PYGN5O9OE|ID_DOCUMENT⟧). Navíc chybí údaje o pohlaví (M), což je nezbytné pro dokončení aktualizace. Prosím, pošlete nám kopii svého pasu (⟦22054938|ID_DOCUMENT⟧) a potvrzení adresy na ⟦Janovského č. 732|ADDRESS⟧ v Hlavní město Praha Praha 7 Praha 7 spolu s poštovním směrovacím číslem 434 01. Jakmile budeme mít všechny požadované dokumenty, obdržíte novou verzi řidičského průkazu během pěti pracovních dnů.
```

Verdikt: ok

## 17. openpii-20597826 (openpii)

```text
Náš tým vedený Magistr ⟦Rano Belime|PERSON⟧, který má 14 let a pracuje v oddělení infekčních chorob, připravil informační leták o rizicích antimikrobiální rezistence, který bude distribuován v Olomouc Řepčín Řepčín během konference konající se 1939-12-20T00:00:00; v letáku je také odkaz na online konzultaci na e‑mail ⟦shaigiac@gmail.com|EMAIL⟧ a možnost zapsání se na workshopy pomocí telefonního čísla ⟦+42003-670 2397|PHONE⟧.
```

Verdikt: ok

## 18. openpii-20590871 (openpii)

```text
Zpráva: Na základě aktuálního pohybu centrální banky, kde se úroková sazba změnila na ⟦3195321939301089179|CARD⟧ %, naše oddělení rizik doporučuje revizi úvěrových podmínek pro klienty s ⟦575427/1776|BIRTH_NUMBER⟧ a pro nové žádosti o úvěr je nutné upřesnit ⟦Z01Z0KT905|ID_DOCUMENT⟧ jako součást identity checku. Důrazně doporučujeme aktualizovat šablony v systému, včetně polí 27, 1 a 601 51 pro správnou geografickou segmentaci.
```

Verdikt: ok (hodnota je označená podle toho, čím je, i když ji věta používá jinak)

## 19. openpii-20607409 (openpii)

```text
Vážený/á Pan ⟦Alshebli Laverrière|PERSON⟧, prosím, pošlete mi fotografii místa, kde pozorujete městské ptactvo, společně s informacemi o 461 17 a Hlavní město Praha – potřebujeme data pro náš projekt „Urban Wildlife Habitats“.
```

Verdikt: ok

## 20. openpii-20638366 (openpii)

```text
Pacienti, kteří podstupují dlouhodobou terapii, by měli mít aktualizované údaje: datum narození ⟦1998-02-05T00:00:00|DATE_OF_BIRTH⟧, číslo sociálního zabezpečení ⟦065112/0536|BIRTH_NUMBER⟧, daňové ID ⟦CZ0651120536|PERSONAL_TAX_ID⟧ a číslo pasu ⟦31226799|ID_DOCUMENT⟧; platbu lze provést kartou ⟦2204756494294090|CARD⟧.
```

Verdikt: ok

## 21. openpii-20640378 (openpii)

```text
Drahý/á ⟦Cate|PERSON⟧, v našem itineráři po Krkonoších máme naplánovaný výlet na horu Sněžku, kde budeme sdílet stan na adrese ⟦Sadová č. 112, 360 04 nečleněný Liberec|ADDRESS⟧; v nouzovém případě nás můžete kontaktovat na čísle ⟦(760).1117803|PHONE⟧ a nepodceněte význam našeho pojištění (⟦955706/6178|BIRTH_NUMBER⟧) a kreditní karty (⟦346164688385712|CARD⟧) pro případ nečekaných výdajů.
```

Verdikt: ok

## 22. openpii-20637505 (openpii)

```text
Nezapomeňte při servisu ověřit platnost vaší ⟦WJAMWW8X42|ID_DOCUMENT⟧ a aktualizovat kontaktní údaje, jako jsou ⟦+420.384-742 9455|PHONE⟧ a ⟦S@tutanota.com|EMAIL⟧, aby byl zajištěn rychlý kontakt v případě nutnosti.
```

Verdikt: ok

## 23. openpii-20601969 (openpii)

```text
Často kladené otázky (FAQ) k systému zpětné vazby:
1. **Jak mohu podávat anonymní připomínky?** – Stačí vybrat možnost „Anonymní“ při odesílání formuláře; vaše identita bude nahrazena Pan a nebude spojena s vaším jménem.
2. **Kde najdu historii svých podaných zpráv?** – Historii můžete zobrazit v sekci „Moje podněty“ po přihlášení pomocí vašeho firemního e‑mailu (⟦P@tutanota.com|EMAIL⟧) a hesla.
3. **Mohu připojit soubory k mé zpětné vazbě?** – Ano, přílohy (max. 5 MB) můžete nahrát přímo ve formuláři; podporované formáty jsou PDF, DOCX a JPG.
4. **Jak dlouho jsou mé data uchovávána?** – Všechna data jsou archivována po dobu pěti let a poté jsou bezpečně smazána v souladu s naším interním GDPR protokolem.
Doufáme, že tyto informace vám usnadní využívání našeho nového kanálu zpětné vazby.
```

Verdikt: ok

## 24. openpii-20621728 (openpii)

```text
Milí ⟦Mikayil|PERSON⟧ a ⟦Alexandra-Elena|PERSON⟧, v rámci našeho projektu podporujeme místní podniky a doporučujeme nákup potravin z farmářských trhů; pokud máte otázky, kontaktujte nás na telefon ⟦+420923.747.5718|PHONE⟧ nebo nám napište na ⟦EA@hotmail.com|EMAIL⟧ a my vám zašleme detailní přehled do 17/04/1990.
```

Verdikt: ok

## 25. openpii-20613442 (openpii)

```text
Mentorship Accountability Form (short):
1. Mentee Name: ⟦Fereweyni Stallard|PERSON⟧
2. Mentor Name: ⟦Saibo Sorin-Alexandru Kittner|PERSON⟧
3. Date of Birth: ⟦January 14, 2001|DATE_OF_BIRTH⟧
4. Age: 12
5. Gender: Žena
6. Weekly Goal: ______________________
7. Achieved? (Yes/No): ______
8. Next Week Target: ______________________
Signature (Mentee): ______________________
```

Verdikt: ok

## 26. openpii-20626416 (openpii)

```text
Vážený Slečna ⟦Koray Pogrebniak|PERSON⟧, v souvislosti s nedávnou geospatialní analýzou dat o počasí jsme identifikovali anomálie v oblasti Praha Holešovice (PSČ 460 01), kde průměrná teplota v období od 2004-02-13T00:00:00 do 16/04/2024 překročila očekávanou hodnotu o 78 °C; prosíme o zaslání vašich měření na e‑mail ⟦93GJ@outlook.com|EMAIL⟧ a telefonní číslo ⟦(33)-3993.6611|PHONE⟧ nejpozději do 27 March 1959. V případě dotazů kontaktujte našeho specialistu ⟦Menar|PERSON⟧ na čísle ⟦+47.83 026.4862|PHONE⟧ nebo e‑mailu ⟦21LSTF@outlook.com|EMAIL⟧.
```

Verdikt: ok

## 27. openpii-20594077 (openpii)

```text
Na druhém setkání pozveme Pan ⟦Ayushi Cliff Solazzo Jasdanwala|PERSON⟧ k diskusi o budoucích projektech, která se odehraje na adrese ⟦Koterovská č. 20, 612 00|ADDRESS⟧ v Plzeň-město Plzeň 2-Slovany. Účastníci by měli mít připravený doklad o narození (⟦14/01/2000|DATE_OF_BIRTH⟧) a uvést svůj věk (38 let) pro registraci.
```

Verdikt: ok

## 28. openpii-20614176 (openpii)

```text
Dle posledního výzkumu, ⟦Besma Merkez|PERSON⟧ uvedl číslo občanského prkénka ⟦962361464|ID_DOCUMENT⟧ a související město Olomouc Olomouc-město pro ověření souladu s regulacemi při obchodování s futures.
```

Verdikt: ok

## 29. openpii-20619564 (openpii)

```text
Vážený Paní ⟦Micicelovic Elkatan|PERSON⟧, potvrzujeme Vaši registraci na retreat "Harmonie těla a ducha" konané od 18/07/1995 v Brno-město Brno-sever; prosím pošlete svůj ⟦29091958|ID_DOCUMENT⟧ a ⟦S@outlook.com|EMAIL⟧ pro dokladování.
```

Verdikt: ok

## 30. openpii-20642817 (openpii)

```text
Na závěr připomínáme, že všechny dokumenty musí být předloženy nejpozději do 17 December 1965 a jakékoli nesrovnalosti v číslech řidičského průkazu (⟦X3LLR00PEW|ID_DOCUMENT⟧) nebo čísle sociálního zabezpečení (⟦750923/1466|BIRTH_NUMBER⟧) mohou vést k odložení jednání. Pro bezpečné zpracování plateb použijte registrovanou kreditní kartu (⟦50200446824861759|CARD⟧) nebo alternativní platební metodu.
```

Verdikt: ok

## 31. gen-final-36 (generated:contract)

```text
SMLOUVA O POSKYTNUTÍ VÝCVIKU č. ⟦INV-2026-6992|INVOICE⟧

Smluvní strany:

MA servis s.r.o., se sídlem Všejanská 2, 106 00 Lanžhot, IČO: ⟦29272122|COMPANY_ID⟧, DIČ: ⟦CZ29272122|COMPANY_TAX_ID⟧
jednající: ⟦Jolana Šťastná|PERSON⟧, jednatel
(dále jen „poskytovatel“)

a

⟦Lenka Tůmová|PERSON⟧, nar. ⟦1969-09-19|DATE_OF_BIRTH⟧, r. č. ⟦695919/1008|BIRTH_NUMBER⟧, bytem ⟦V Kotcích 636, 713 85 Praha 1|ADDRESS⟧
číslo účtu: ⟦6988434534/5500|BANK_ACCOUNT⟧
(dále jen „objednatel“)

Výcvik proběhne na simulátoru ATR 72 dne 18. 2. 2027.

V Praze dne 01.12.2026
```

Verdikt: ok

## 32. gen-final-214 (generated:participants)

```text
Dobrý den,

posíláme seznam účastníků kurzu Jet Orientation Course (JOC) v termínu od 23.01.2027:

1. ⟦Stanislava Vacková|PERSON⟧, narozen(a) ⟦1966-10-31|DATE_OF_BIRTH⟧, ⟦vackova.stanislava@outlook.com|EMAIL⟧, ⟦+420 605 629 440|PHONE⟧
2. ⟦Arnošt Holub|PERSON⟧, nar. ⟦1.7.1965|DATE_OF_BIRTH⟧, tel. ⟦+420 736 375 848|PHONE⟧, přijede vozem ⟦3PT 9881|LICENCE_PLATE⟧
3. ⟦Lenka Žáková|PERSON⟧, nar. ⟦15.07.1989|DATE_OF_BIRTH⟧, e-mail ⟦zakova58@gmail.com|EMAIL⟧, přijede vozem ⟦3B9 5157|LICENCE_PLATE⟧
4. ⟦Alexandr Vacek|PERSON⟧, narozen(a) ⟦2. února 1968|DATE_OF_BIRTH⟧, e-mail ⟦vacek60@centrum.cz|EMAIL⟧

Fakturu prosím vystavte na: PRESCO GROUP, a.s., U Společenské Zahrady 63, 417 77 Ralsko, IČO ⟦63985161|COMPANY_ID⟧, DIČ: ⟦CZ63985161|COMPANY_TAX_ID⟧
Naše objednávka má číslo ⟦INV-2026-5345|INVOICE⟧.

S pozdravem
⟦Natálie Vítková|PERSON⟧
PRESCO GROUP, a.s.
```

Verdikt: ok

## 33. gen-final-57 (generated:email_booking)

```text
Dobrý den,

chtěl bych objednat let na simulátoru Boeing 737 Classic, ideálně 2027-02-04 odpoledne.
Poletí můj syn ⟦Zdeněk|PERSON⟧ (nar. ⟦22.07.2018|DATE_OF_BIRTH⟧).
Poukaz prosím pošlete na adresu ⟦Nad Olšinami 739, 269 01 Buštěhrad|ADDRESS⟧.
Kontaktovat mě můžete na čísle ⟦725 321 685|PHONE⟧.

S pozdravem
⟦Kryštof Valenta|PERSON⟧
```

Verdikt: ok

## 34. gen-final-89 (generated:participants)

```text
Dobrý den,

posíláme seznam účastníků kurzu typová kvalifikace B737 v termínu od 27. 1. 2027:

1. ⟦Alexandra Černá|PERSON⟧, nar. ⟦23.11.1989|DATE_OF_BIRTH⟧, ⟦alexandra.cerna@outlook.com|EMAIL⟧, ⟦602 039 876|PHONE⟧, přijede vozem ⟦2C66629|LICENCE_PLATE⟧
2. ⟦Vojtěch Polák|PERSON⟧, nar. ⟦26.4.1974|DATE_OF_BIRTH⟧, ⟦vpolak@post.cz|EMAIL⟧, ⟦+420 723 011 465|PHONE⟧, přijede vozem ⟦5Z88413|LICENCE_PLATE⟧
3. ⟦Lenka Poláková|PERSON⟧, nar. ⟦1. února 1998|DATE_OF_BIRTH⟧, ⟦lenka.polakova98@centrum.cz|EMAIL⟧, ⟦775 385 202|PHONE⟧
4. ⟦Jiřina Holubová|PERSON⟧, nar. ⟦26.12.2000|DATE_OF_BIRTH⟧, e-mail ⟦jirina.holubova00@centrum.cz|EMAIL⟧, přijede vozem ⟦7BC7901|LICENCE_PLATE⟧

Fakturu prosím vystavte na: EMTANDEM  s.r.o., K Nádrži 197, 313 26 Dobříš, IČ: ⟦63986949|COMPANY_ID⟧, DIČ: –
Naše objednávka má číslo ⟦20269590|INVOICE⟧.

S pozdravem
⟦Patrik Štěpánek|PERSON⟧
EMTANDEM  s.r.o.
```

Verdikt: ok

## 35. gen-final-130 (generated:invoice_bilingual)

```text
INVOICE / FAKTURA No. ⟦269120973|INVOICE⟧

Supplier / Dodavatel:
ČESKÁ LÉKÁRNA HOLDING, a.s.
Dělnická 3/53, 115 96 Velká Bystřice
IČ: ⟦28511298|COMPANY_ID⟧
DIČ ⟦CZ28511298|COMPANY_TAX_ID⟧

Customer / Odběratel:
ČESKÝ SERVIS OKEN A DVEŘÍ, s. r. o.
Jeruzalémská 18/24
174 73 Nová Včelnice
IČO: ⟦05293341|COMPANY_ID⟧
VAT: ⟦CZ05293341|COMPANY_TAX_ID⟧

Issue date / Datum vystavení: 2026-03-11
Due date / Splatnost: 18.3.2026
Bank account / Číslo účtu: ⟦3589329303/0100|BANK_ACCOUNT⟧
IBAN: ⟦CZ37 0100 0000 0035 8932 9303|BANK_ACCOUNT⟧
Variable symbol / Variabilní symbol: ⟦269120973|VAR_SYMBOL⟧

2× Konzultace  3 000,00 Kč

Total / Celkem: 3 000,00 Kč
```

Verdikt: ok

## 36. gen-final-66 (generated:contract)

```text
SMLOUVA O POSKYTNUTÍ VÝCVIKU č. ⟦FV20269858|INVOICE⟧

Smluvní strany:

Westbohemia Hotels s.r.o., se sídlem Náměstí Prezidenta Masaryka 368, 314 59 Stárkov, IČO: ⟦28041844|COMPANY_ID⟧, DIČ: ⟦CZ28041844|COMPANY_TAX_ID⟧
jednající: ⟦Kristýna Valentová|PERSON⟧, jednatel
(dále jen „poskytovatel“)

a

⟦Nela Krejčová|PERSON⟧, nar. ⟦21. 9. 1959|DATE_OF_BIRTH⟧, r. č. ⟦595921/6461|BIRTH_NUMBER⟧, bytem ⟦Úpská 1, 178 17 Ronov nad Doubravou|ADDRESS⟧
číslo účtu: ⟦229841-6707722960/2010|BANK_ACCOUNT⟧
(dále jen „objednatel“)

Výcvik proběhne na simulátoru L-410 Turbolet dne 2027-02-20.

V Praze dne 1. 12. 2026
```

Verdikt: ok

## 37. gen-final-499 (generated:participants)

```text
Dobrý den,

posíláme seznam účastníků kurzu osvěžovací výcvik A320 v termínu od 5. února 2027:

1. ⟦Alexander Čermák|PERSON⟧, nar. ⟦28.2.2000|DATE_OF_BIRTH⟧, ⟦alexander.cermak@centrum.cz|EMAIL⟧, ⟦731498816|PHONE⟧, přijede vozem ⟦1AZ 3805|LICENCE_PLATE⟧
2. ⟦Eliška Holubová|PERSON⟧, nar. ⟦1980-02-14|DATE_OF_BIRTH⟧, tel. ⟦773 810 517|PHONE⟧

Fakturu prosím vystavte na: IDC CEMA s.r.o., Třebihošťská 1, 669 55 Plasy, IČ ⟦26482347|COMPANY_ID⟧, Neplátce DPH
Naše objednávka má číslo ⟦FV-2026-8344|INVOICE⟧.

S pozdravem
⟦Vít Polák|PERSON⟧
IDC CEMA s.r.o.
```

Verdikt: ok

## 38. gen-final-48 (generated:email_refund)

```text
Dobrý den,

ze zdravotních důvodů musím zrušit rezervaci č. ⟦FV20269926|INVOICE⟧ na 26. 2. 2027.
Prosím o vrácení 6 990,00 Kč převodem na ⟦9019902320/0600|BANK_ACCOUNT⟧, platba šla pod variabilním symbolem ⟦20269926|VAR_SYMBOL⟧.
Údaje pro ověření: ⟦Stanislav Čermák|PERSON⟧, narozen ⟦14.1.1990|DATE_OF_BIRTH⟧, bytem ⟦Habartovská 6/27, 303 69 Klobouky u Brna|ADDRESS⟧.

Děkuji a s pozdravem
⟦Stanislav Čermák|PERSON⟧
```

Verdikt: ok

## 39. gen-final-583 (generated:email_refund)

```text
Dobrý den,

ze zdravotních důvodů musím zrušit rezervaci č. ⟦269696705|INVOICE⟧ na 15.1.2027.
Zaplacenou částku 9 980,00 Kč prosím vraťte na účet ⟦837142-4353554971/2700|BANK_ACCOUNT⟧.
Údaje pro ověření: ⟦Aleš Tůma|PERSON⟧, narozen ⟦11. května 2005|DATE_OF_BIRTH⟧, bytem ⟦Stroupežnického 590, 718 02 Andělská Hora|ADDRESS⟧.

Děkuji a s pozdravem
⟦Aleš Tůma|PERSON⟧
```

Verdikt: ok

## 40. gen-final-386 (generated:contract)

```text
SMLOUVA O POSKYTNUTÍ VÝCVIKU č. ⟦20263358|INVOICE⟧

Smluvní strany:

JF-BAUINVEST s.r.o., se sídlem Pod Výšinkou 4, 599 43 Pečky, IČO: ⟦61678023|COMPANY_ID⟧, DIČ: ⟦CZ61678023|COMPANY_TAX_ID⟧
jednající: ⟦Václav Žák|PERSON⟧, jednatel
(dále jen „poskytovatel“)

a

⟦Zbyněk Stejskal|PERSON⟧, nar. ⟦1.4.1981|DATE_OF_BIRTH⟧, r. č. ⟦810401/6778|BIRTH_NUMBER⟧, bytem ⟦Trytova 934, 390 73 Praha 10|ADDRESS⟧
číslo účtu: ⟦438694-8068382259/6210|BANK_ACCOUNT⟧
(dále jen „objednatel“)

Výcvik proběhne na simulátoru ATR 72 dne 19.1.2027.

V Praze dne 1. 12. 2026
```

Verdikt: ok

## 41. gen-final-302 (generated:email_booking)

```text
Dobrý den,

k Vánocům jsme koupili poukaz na Boeing 737 NG a chtěli bychom si domluvit termín, nejlépe 20.12.2026.
Poukaz je pro moji dceru ⟦Elišku Dvořákovou|PERSON⟧, narozenou ⟦16.11.2017|DATE_OF_BIRTH⟧.
Číslo poukazu je ⟦SIM-8812426|VOUCHER⟧.
Poukaz prosím pošlete na adresu ⟦Vršovka 314, 339 05 Harrachov|ADDRESS⟧.
Kontaktovat mě můžete na čísle ⟦+420607617940|PHONE⟧.

S pozdravem
⟦Jitka Šmídová|PERSON⟧
```

Verdikt: ok

## 42. gen-final-118 (generated:email_refund)

```text
Dobrý den,

bohužel se nemohu zúčastnit kurzu typová kvalifikace B737 (10. ledna 2027), objednávka ⟦2026006455|INVOICE⟧, kterou jsem už zaplatila.
Zaplacenou částku 4 990,00 Kč prosím vraťte na účet ⟦126957-8130579694/2010|BANK_ACCOUNT⟧.
Údaje pro ověření: ⟦Alena Valentová|PERSON⟧, narozena ⟦17. 6. 1979|DATE_OF_BIRTH⟧, bytem ⟦Na Štamberku 606/2, 350 97 Bezdružice|ADDRESS⟧.

Děkuji a s pozdravem
⟦Alena Valentová|PERSON⟧
```

Verdikt: ok

## 43. gen-final-471 (generated:contract)

```text
SMLOUVA O POSKYTNUTÍ VÝCVIKU č. ⟦20265211|INVOICE⟧

Smluvní strany:

S a S security service, s.r.o., se sídlem Jiřinková 21/57, 739 26 Žebrák, IČO: ⟦64583511|COMPANY_ID⟧, DIČ: ⟦CZ64583511|COMPANY_TAX_ID⟧
jednající: ⟦Alena Poláková|PERSON⟧, jednatel
(dále jen „poskytovatel“)

a

⟦Zuzana Šmídová|PERSON⟧, nar. ⟦23. prosince 1994|DATE_OF_BIRTH⟧, r. č. ⟦946223/2538|BIRTH_NUMBER⟧, bytem ⟦Smolenská 74, 164 54 Úterý|ADDRESS⟧
číslo účtu: ⟦206020656/0100|BANK_ACCOUNT⟧
(dále jen „objednatel“)

Výcvik proběhne na simulátoru Boeing 737 Classic dne 4. dubna 2027.

V Praze dne 1. prosince 2026
```

Verdikt: ok

## 44. gen-final-197 (generated:email_booking)

```text
Dobrý den,

k Vánocům jsme koupili poukaz na Boeing 737 Classic a chtěli bychom si domluvit termín, nejlépe 19. 1. 2027.
Poukaz je pro mého syna ⟦Vojtěcha Poláka|PERSON⟧, narozeného ⟦28.08.2014|DATE_OF_BIRTH⟧.
Poukaz prosím pošlete na adresu ⟦Mistřínská 69/42, 274 57 Praha 3|ADDRESS⟧.
Telefon: ⟦00420 603 114 324|PHONE⟧

S pozdravem
⟦Stanislava Čermáková|PERSON⟧
```

Verdikt: ok

## 45. gen-final-521 (generated:contract)

```text
SMLOUVA O POSKYTNUTÍ VÝCVIKU č. ⟦FV-2026-2662|INVOICE⟧

Smluvní strany:

Liftago CZ, s.r.o., se sídlem Svornosti 4, 167 09 Pohořelice, IČO: ⟦29138787|COMPANY_ID⟧
jednající: ⟦Bořivoj Staněk|PERSON⟧, jednatel
(dále jen „poskytovatel“)

a

⟦Zuzana Valentová|PERSON⟧, nar. ⟦1987-11-07|DATE_OF_BIRTH⟧, r. č. ⟦876107/8051|BIRTH_NUMBER⟧, bytem ⟦Mistřínská 2, 643 49 Staré Město (okres Šumperk)|ADDRESS⟧
číslo účtu: ⟦1334803852/0800|BANK_ACCOUNT⟧
(dále jen „objednatel“)

Výcvik proběhne na simulátoru Boeing 737 Classic dne 2027-01-29.

V Praze dne 1. prosince 2026
```

Verdikt: ok

## 46. gen-final-157 (generated:email_booking)

```text
Dobrý den,

chtěla bych objednat let na simulátoru ATR 72, ideálně 20. prosince 2026 odpoledne.
Poletí moje dcera ⟦Eliška|PERSON⟧ (nar. ⟦11.8.2015|DATE_OF_BIRTH⟧).
Poukaz prosím pošlete na adresu ⟦Akátova 19, 252 37 Nové Hrady|ADDRESS⟧.
Kontaktovat mě můžete na čísle ⟦+420773339982|PHONE⟧.

S pozdravem
⟦Irena Holubová|PERSON⟧
```

Verdikt: ok

## 47. gen-final-488 (generated:email_refund)

```text
Dobrý den,

ze zdravotních důvodů musím zrušit rezervaci č. ⟦FV-2026-0134|INVOICE⟧ na 18. února 2027.
Zaplacenou částku 9 980,00 Kč prosím vraťte na účet ⟦1978412670/2700|BANK_ACCOUNT⟧.
Údaje pro ověření: ⟦Iveta Burešová|PERSON⟧, narozena ⟦1. 10. 2006|DATE_OF_BIRTH⟧, bytem ⟦Mlékárenská 26, 270 19 Žulová|ADDRESS⟧.
Potvrzení pošlete na ⟦iburesova@outlook.com|EMAIL⟧.

Děkuji a s pozdravem
⟦Iveta Burešová|PERSON⟧
```

Verdikt: ok

## 48. gen-final-563 (generated:email_refund)

```text
Dobrý den,

ze zdravotních důvodů musím zrušit rezervaci č. ⟦FV20268597|INVOICE⟧ na 12.2.2027.
Zaplacenou částku 4 990,00 Kč prosím vraťte na účet ⟦343759-8446028733/0100|BANK_ACCOUNT⟧.
Údaje pro ověření: ⟦Iveta Valentová|PERSON⟧, narozena ⟦14. dubna 1995|DATE_OF_BIRTH⟧, bytem ⟦K Hořavce 5, 724 70 Praha 5|ADDRESS⟧.
Potvrzení pošlete na ⟦ivalentova@outlook.com|EMAIL⟧.

Děkuji a s pozdravem
⟦Iveta Valentová|PERSON⟧
```

Verdikt: ok

## 49. gen-final-405 (generated:invoice_bilingual)

```text
INVOICE / FAKTURA No. ⟦FV-2026-8439|INVOICE⟧

Supplier / Dodavatel:
Psycho & Educo, s.r.o.
Branická 7, 748 45 Ždírec nad Doubravou
IČ ⟦26131889|COMPANY_ID⟧
DIČ: ⟦CZ26131889|COMPANY_TAX_ID⟧

Customer / Odběratel:
Daňová kancelář Jelínek s.r.o.
Jugoslávská 30, 228 14 Praha 6
IČ: ⟦25748904|COMPANY_ID⟧
VAT: ⟦CZ25748904|COMPANY_TAX_ID⟧

Issue date / Datum vystavení: 16. září 2026
Due date / Splatnost: 30. 9. 2026
Bank account / Číslo účtu: ⟦115801-8050212534/6210|BANK_ACCOUNT⟧
IBAN: ⟦CZ71 6210 1158 0180 5021 2534|BANK_ACCOUNT⟧
Variable symbol / Variabilní symbol: ⟦20268439|VAR_SYMBOL⟧

1× Grafické práce  5 600,00 Kč
1× Lektorské služby  2 400,00 Kč

Total / Celkem: 8 000,00 Kč
```

Verdikt: ok

## 50. gen-final-528 (generated:email_refund)

```text
Dobrý den,

bohužel se nemohu zúčastnit kurzu Jet Orientation Course (JOC) (1. března 2027), objednávka ⟦262382398|INVOICE⟧, kterou jsem už zaplatil.
Zaplacenou částku 6 990,00 Kč prosím vraťte na účet ⟦9586299927/0800|BANK_ACCOUNT⟧.
Údaje pro ověření: ⟦Igor Jelínek|PERSON⟧, narozen ⟦3. 10. 2000|DATE_OF_BIRTH⟧, bytem ⟦Budčická 230, 563 03 Bechyně|ADDRESS⟧.

Děkuji a s pozdravem
⟦Igor Jelínek|PERSON⟧
```

Verdikt: ok

