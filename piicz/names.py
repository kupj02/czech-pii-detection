import hashlib
import unicodedata

# Names whose case forms are written out by hand, so inflected mentions are always correct Czech.
# Columns: nominative, genitive, dative, accusative.
MALE_FIRST = [
    ('Jan', 'Jana', 'Janovi', 'Jana'), ('Petr', 'Petra', 'Petrovi', 'Petra'), ('Pavel', 'Pavla', 'Pavlovi', 'Pavla'),
    ('Martin', 'Martina', 'Martinovi', 'Martina'), ('Tomáš', 'Tomáše', 'Tomášovi', 'Tomáše'),
    ('Jakub', 'Jakuba', 'Jakubovi', 'Jakuba'), ('Lukáš', 'Lukáše', 'Lukášovi', 'Lukáše'),
    ('Josef', 'Josefa', 'Josefovi', 'Josefa'), ('Jiří', 'Jiřího', 'Jiřímu', 'Jiřího'),
    ('Michal', 'Michala', 'Michalovi', 'Michala'), ('David', 'Davida', 'Davidovi', 'Davida'),
    ('Ondřej', 'Ondřeje', 'Ondřejovi', 'Ondřeje'), ('Marek', 'Marka', 'Markovi', 'Marka'),
    ('Karel', 'Karla', 'Karlovi', 'Karla'), ('Vojtěch', 'Vojtěcha', 'Vojtěchovi', 'Vojtěcha'),
    ('Filip', 'Filipa', 'Filipovi', 'Filipa'), ('Adam', 'Adama', 'Adamovi', 'Adama'),
    ('Matěj', 'Matěje', 'Matějovi', 'Matěje'), ('Daniel', 'Daniela', 'Danielovi', 'Daniela'),
    ('Zdeněk', 'Zdeňka', 'Zdeňkovi', 'Zdeňka'),
]
FEMALE_FIRST = [
    ('Jana', 'Jany', 'Janě', 'Janu'), ('Petra', 'Petry', 'Petře', 'Petru'), ('Lucie', 'Lucie', 'Lucii', 'Lucii'),
    ('Tereza', 'Terezy', 'Tereze', 'Terezu'), ('Eva', 'Evy', 'Evě', 'Evu'), ('Hana', 'Hany', 'Haně', 'Hanu'),
    ('Kateřina', 'Kateřiny', 'Kateřině', 'Kateřinu'), ('Lenka', 'Lenky', 'Lence', 'Lenku'),
    ('Martina', 'Martiny', 'Martině', 'Martinu'), ('Veronika', 'Veroniky', 'Veronice', 'Veroniku'),
    ('Marie', 'Marie', 'Marii', 'Marii'), ('Anna', 'Anny', 'Anně', 'Annu'),
    ('Barbora', 'Barbory', 'Barboře', 'Barboru'), ('Klára', 'Kláry', 'Kláře', 'Kláru'),
    ('Michaela', 'Michaely', 'Michaele', 'Michaelu'), ('Zuzana', 'Zuzany', 'Zuzaně', 'Zuzanu'),
    ('Markéta', 'Markéty', 'Markétě', 'Markétu'), ('Eliška', 'Elišky', 'Elišce', 'Elišku'),
]
# Male forms, then the female nominative; the female cases follow from it (-ová/-á are adjectives)
SURNAMES = [
    ('Novák', 'Nováka', 'Novákovi', 'Nováka', 'Nováková'),
    ('Svoboda', 'Svobody', 'Svobodovi', 'Svobodu', 'Svobodová'),
    ('Novotný', 'Novotného', 'Novotnému', 'Novotného', 'Novotná'),
    ('Dvořák', 'Dvořáka', 'Dvořákovi', 'Dvořáka', 'Dvořáková'),
    ('Černý', 'Černého', 'Černému', 'Černého', 'Černá'),
    ('Procházka', 'Procházky', 'Procházkovi', 'Procházku', 'Procházková'),
    ('Kučera', 'Kučery', 'Kučerovi', 'Kučeru', 'Kučerová'),
    ('Veselý', 'Veselého', 'Veselému', 'Veselého', 'Veselá'),
    ('Horák', 'Horáka', 'Horákovi', 'Horáka', 'Horáková'),
    ('Němec', 'Němce', 'Němcovi', 'Němce', 'Němcová'),
    ('Pokorný', 'Pokorného', 'Pokornému', 'Pokorného', 'Pokorná'),
    ('Pospíšil', 'Pospíšila', 'Pospíšilovi', 'Pospíšila', 'Pospíšilová'),
    ('Hájek', 'Hájka', 'Hájkovi', 'Hájka', 'Hájková'),
    ('Král', 'Krále', 'Královi', 'Krále', 'Králová'),
    ('Jelínek', 'Jelínka', 'Jelínkovi', 'Jelínka', 'Jelínková'),
    ('Růžička', 'Růžičky', 'Růžičkovi', 'Růžičku', 'Růžičková'),
    ('Beneš', 'Beneše', 'Benešovi', 'Beneše', 'Benešová'),
    ('Fiala', 'Fialy', 'Fialovi', 'Fialu', 'Fialová'),
    ('Sedláček', 'Sedláčka', 'Sedláčkovi', 'Sedláčka', 'Sedláčková'),
    ('Doležal', 'Doležala', 'Doležalovi', 'Doležala', 'Doležalová'),
    ('Zeman', 'Zemana', 'Zemanovi', 'Zemana', 'Zemanová'),
    ('Kolář', 'Koláře', 'Kolářovi', 'Koláře', 'Kolářová'),
    ('Navrátil', 'Navrátila', 'Navrátilovi', 'Navrátila', 'Navrátilová'),
    ('Čermák', 'Čermáka', 'Čermákovi', 'Čermáka', 'Čermáková'),
    ('Urban', 'Urbana', 'Urbanovi', 'Urbana', 'Urbanová'),
    ('Vaněk', 'Vaňka', 'Vaňkovi', 'Vaňka', 'Vaňková'),
    ('Blažek', 'Blažka', 'Blažkovi', 'Blažka', 'Blažková'),
    ('Kovář', 'Kováře', 'Kovářovi', 'Kováře', 'Kovářová'),
    ('Bartoš', 'Bartoše', 'Bartošovi', 'Bartoše', 'Bartošová'),
    ('Vlček', 'Vlčka', 'Vlčkovi', 'Vlčka', 'Vlčková'),
    ('Polák', 'Poláka', 'Polákovi', 'Poláka', 'Poláková'),
    ('Musil', 'Musila', 'Musilovi', 'Musila', 'Musilová'),
    ('Šimek', 'Šimka', 'Šimkovi', 'Šimka', 'Šimková'),
    ('Konečný', 'Konečného', 'Konečnému', 'Konečného', 'Konečná'),
    ('Malý', 'Malého', 'Malému', 'Malého', 'Malá'),
    ('Holub', 'Holuba', 'Holubovi', 'Holuba', 'Holubová'),
    ('Kratochvíl', 'Kratochvíla', 'Kratochvílovi', 'Kratochvíla', 'Kratochvílová'),
    ('Štěpánek', 'Štěpánka', 'Štěpánkovi', 'Štěpánka', 'Štěpánková'),
    ('Kopecký', 'Kopeckého', 'Kopeckému', 'Kopeckého', 'Kopecká'),
    ('Bláha', 'Bláhy', 'Bláhovi', 'Bláhu', 'Bláhová'),
    ('Fišer', 'Fišera', 'Fišerovi', 'Fišera', 'Fišerová'),
    ('Hrubý', 'Hrubého', 'Hrubému', 'Hrubého', 'Hrubá'),
    ('Ježek', 'Ježka', 'Ježkovi', 'Ježka', 'Ježková'),
    ('Jaroš', 'Jaroše', 'Jarošovi', 'Jaroše', 'Jarošová'),
]
CASES = ('nom', 'gen', 'dat', 'acc')


def female_surname(nominative: str) -> tuple[str, str, str, str]:
    stem = nominative[:-1]  # Nováková -> Novákov, Černá -> Čern
    return nominative, stem + 'é', stem + 'é', stem + 'ou'


def held_out(name: str) -> bool:
    """A quarter of all names occur only in test documents. The first three letters without diacritics decide, so
    every form of a name falls on the same side: Němec, Němce and Němcová, or Vaněk and Vaňková."""
    stem = unicodedata.normalize('NFKD', name).encode('ascii', 'ignore').decode().lower()[:3]
    return int(hashlib.sha1(stem.encode()).hexdigest(), 16) % 4 == 0
