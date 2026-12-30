"""Obliczenia konstrukcyjne: zgniot, rozciągnięcie, rowek, siła, masa.

Każda wielkość ma w `WZORY` wzór, jednostkę, źródło i zakres stosowalności.
Zalecenia producentów dotyczą prasowanych uszczelek gumowych. Dla wydruku
z TPU są punktem odniesienia, a nie gwarancją.
"""

import math
from dataclasses import dataclass, field

from .jezyk import T
from .kontur import BladGeometrii
from .uwagi import informacja, liczba, ostrzezenie

OSIOWA, W_WALKU, W_OTWORZE, SWOBODNA = "czołowa (w płaszczyźnie)", "na wałku", "w otworze", "bez zabudowy"
ZABUDOWY = (OSIOWA, W_WALKU, W_OTWORZE, SWOBODNA)
STATYCZNA, POSUWISTA, OBROTOWA = "spoczynkowa", "ruch posuwisty", "ruch obrotowy"
RODZAJE_PRACY = (STATYCZNA, POSUWISTA, OBROTOWA)

NORMA, PRODUCENT, OBLICZENIE, EKSPERYMENT = "norma", "zalecenie producenta", "obliczenie", "eksperyment FDM"


@dataclass(frozen=True)
class Wzor:
    nazwa: str
    wzor: str
    jednostka: str
    zrodlo: str
    zakres: str
    rodzaj: str = OBLICZENIE


WZORY = {
    "zgniot": Wzor("Stopień zgniotu", "s = (H′ − h) / H′ · 100", "%", "definicja; Parker, Trelleborg B.2.4",
                   "Każdy przekrój. H′ – wysokość po rozciągnięciu, h – wolna wysokość zabudowy."),
    "rozciagniecie": Wzor("Rozciągnięcie", "ε = (d_mont − d₁) / d₁ · 100", "%", "definicja; Trelleborg B.2.3",
                          "Pierścienie. d₁ – średnica wewnętrzna luzem, d_mont – po założeniu."),
    "zwezenie": Wzor("Zwężenie przekroju", "H′ = H / √(1 + ε)", "mm", "stałość objętości przy jednoosiowym rozciąganiu",
                     "Materiał lity, praktycznie nieściśliwy. Nie dotyczy przekroju z komorą lub rzadkim wypełnieniem."),
    "wypelnienie": Wzor("Wypełnienie rowka", "w = A_u / A_r · 100", "%", "definicja; Trelleborg B.2.5, Freudenberg",
                        "Pole uszczelki do wolnego pola zabudowy po złożeniu."),
    "pole": Wzor("Pole przekroju", "A = ∮ u dv", "mm²", "twierdzenie Greena", "Każdy przekrój, z odjęciem komór."),
    "objetosc": Wzor("Objętość", "V = 2π·R_c·A albo V = L·A", "mm³", "reguła Pappusa–Guldina",
                     "Pierścień obrotowy albo ścieżka gładka. W programie podajemy objętość bryły."),
    "masa": Wzor("Masa", "m = V·ρ/1000·k", "g", "definicja gęstości",
                 "k – udział materiału. Dla wypełnienia rzadkiego podajemy tylko masę bryły pełnej."),
    "obwod": Wzor("Obwód", "L = 2π·R_c", "mm", "geometria", "R_c – promień środka ciężkości przekroju."),
    "sila": Wzor("Siła docisku O-ringu", "F/L = E·d₂·(1,25·C^1,5 + 50·C⁶)", "N/mm",
                 "P. B. Lindley, J. IRI 1 (1967); przytaczane w A. N. Gent, Engineering with Rubber",
                 "Tylko pełny przekrój kołowy, C ≤ 0,4, ściskanie między płytami, znany moduł E. Dla wydruku rząd "
                 "wielkości: moduł z próby rozciągania TPU nie jest modułem przy małym ściskaniu."),
    "sila_wargi": Wzor("Docisk wargi", "F/L = E/(1 − ν²)·t³·y/(4·l³) + 0,24·E·t·l·y/R²", "N/mm", "wspornik o szerokości 1 mm, S. Timoshenko, "
                       "Strength of Materials; drugi człon: ściskanie wargi na obwodzie", "Warga pod czapkę. t – grubość, l – długość, "
                       "y – ugięcie, ν = 0,5. Rząd wielkości: małe ugięcia, materiał liniowy, bez pełzania."),
    "odksztalcenie_wargi": Wzor("Odkształcenie u nasady wargi", "ε = 1,5·t·y/l² · 100", "%", "wspornik obciążony na końcu",
                                "Warga pod czapkę, włókna skrajne. Nie obejmuje spiętrzenia w narożu szczeliny."),
    "docisk_obwodu": Wzor("Docisk na całym obwodzie", "F = (F/L)·π·D", "N", "suma po obwodzie", "Pierścień na wałku albo w otworze, D – średnica "
                          "styku. Siła nasuwania to ta wartość razy współczynnik tarcia, którego program nie zna."),
    "sila_przyssawki": Wzor("Siła teoretyczna przyssawki", "F = p·π·R²", "N", "definicja ciśnienia; Schmalz, dobór przyssawek", "R – promień wewnątrz "
                            "wargi, p – założone podciśnienie. Prawdziwego podciśnienia program nie zna: zależy od powierzchni i szczelności "
                            "wydruku."),
    "obciazenie_przyssawki": Wzor("Obciążenie do prób", "F / 2", "N", "Schmalz: współczynnik bezpieczeństwa co najmniej 2",
                                  "Siła prostopadła do powierzchni. Na pionowej szybie przyssawka się ześlizguje i trzyma dużo mniej."),
    "skurcz": Wzor("Kompensacja skurczu", "d_mod = d / (1 − S/100)", "mm", "definicja skurczu liniowego",
                   "S z własnego pomiaru próbki kalibracyjnej. Osobno dla płaszczyzny stołu i wysokości."),
    "predkosc": Wzor("Prędkość obwodowa", "v = π·d·n / 60000", "m/s", "kinematyka", "Wałek o średnicy d w mm, n w obr/min."),
}

# Zakresy zgniotu w % według rodzaju pracy: (od, do, źródło).
ZAKRESY_ZGNIOTU = {
    (STATYCZNA, OSIOWA): (13, 36, "Trelleborg B.2.4, uszczelnienie czołowe"),
    (STATYCZNA, "promieniowa"): (10, 35, "Trelleborg B.2.4, promieniowe spoczynkowe"),
    (POSUWISTA, "promieniowa"): (6, 27, "Trelleborg B.2.4, promieniowe ruchowe"),
}
WYPELNIENIE_MAKS = 85.0      # Trelleborg B.2.5
ROZCIAGNIECIE = {STATYCZNA: 8.0, POSUWISTA: 5.0, OBROTOWA: 0.0}  # Trelleborg B.2.3
PREDKOSC_MAKS = 0.5          # Trelleborg B.2.6, O-ringi, m/s
# Minimalna długość fazy wejściowej 15°/20° według średnicy przekroju (Trelleborg B.2.7).
FAZY_WEJSCIA = ((1.78, 2.5, 1.5), (2.62, 3.0, 2.0), (3.53, 3.5, 2.5), (5.33, 4.5, 3.5), (6.99, 5.0, 4.0),
                (math.inf, 6.0, 4.5))


def zwezona_wysokosc(wysokosc, rozciagniecie):
    return wysokosc / math.sqrt(1 + rozciagniecie / 100)


def dlugosc_fazy(przekroj, kat=15):
    """Najkrótsza faza wejściowa, która nie ścina uszczelki przy montażu."""
    wiersz = next(w for w in FAZY_WEJSCIA if przekroj <= w[0])
    return wiersz[1] if kat <= 17.5 else wiersz[2]


def sila_o_ringu(srednica_przekroju, zgniot, modul):
    """Siła na milimetr obwodu; None poza zakresem wzoru Lindleya."""
    c = zgniot / 100
    if not modul or not 0 < c <= 0.4:
        return None
    return modul * srednica_przekroju * (1.25 * c ** 1.5 + 50 * c ** 6)


def predkosc_obwodowa(srednica, obroty):
    return math.pi * srednica * obroty / 60000


def ze_skurczem(wymiar, skurcz):
    return wymiar / (1 - skurcz / 100)


@dataclass
class Zabudowa:
    """Wynik doboru: gdzie leży uszczelka i jaki rowek do niej pasuje.

    Promienie dotyczą pierścienia. Dla uszczelek po konturze używane są
    tylko głębokość, szerokość i zgniot.
    """
    rodzaj: str
    glebokosc: float = 0.0        # wycięcie w materiale
    szerokosc: float = 0.0
    wysokosc_wolna: float = 0.0   # od dna rowka do powierzchni przeciwnej
    szczelina: float = 0.0
    zgniot: float = 0.0
    rozciagniecie: float = 0.0
    wypelnienie: float = 0.0
    wysokosc_po_naciagnieciu: float = 0.0
    promien_dna: float = 0.0      # tylko zabudowa promieniowa
    promien_podstawy: float = 0.0  # podstawa uszczelki luzem
    uwagi: list = field(default_factory=list)


def dobierz_zabudowe(rodzaj, przekroj, zgniot, wypelnienie, rozciagniecie, szczelina, walek=0.0, otwor=0.0,
                     glebokosc=0.0, szerokosc=0.0, bez_rowka=False):
    """Oblicza rowek z zadanego zgniotu albo zgniot z zadanego rowka.

    Dodatnia `glebokosc` oznacza, że rowek już istnieje i to on jest nadrzędny.
    `bez_rowka`: podstawa leży wprost na wałku, w otworze albo na powierzchni,
    więc miejsce na uszczelkę wyznacza sama szczelina.
    """
    wys, szer, pole = przekroj.wysokosc(), przekroj.szerokosc(), przekroj.pole()
    if rodzaj == SWOBODNA:
        return Zabudowa(rodzaj, wysokosc_wolna=wys, wysokosc_po_naciagnieciu=wys)
    if rodzaj in (W_WALKU, W_OTWORZE):
        szczelina = _szczelina_promieniowa(walek, otwor)
    naciag = rozciagniecie if rodzaj == W_WALKU else 0.0
    wys_n = zwezona_wysokosc(wys, naciag)
    wolna = _wysokosc_wolna(wys_n, zgniot, szczelina, glebokosc, bez_rowka)
    szer_rowka = szerokosc or max(pole / (1 + naciag / 100) / (wolna * wypelnienie / 100), szer + 0.2)
    z = Zabudowa(rodzaj, wolna - szczelina, szer_rowka, wolna, szczelina, (wys_n - wolna) / wys_n * 100, naciag,
                 pole / (1 + naciag / 100) / (szer_rowka * wolna) * 100, wys_n)
    _ustaw_promienie(z, walek, otwor, rozciagniecie)
    return z


def _wysokosc_wolna(wysokosc, zgniot, szczelina, glebokosc, bez_rowka):
    if bez_rowka:
        if szczelina <= 0:
            raise BladGeometrii(T("Bez rowka musi zostać szczelina na uszczelkę. Podaj ją albo zmniejsz wałek."))
        return szczelina
    wolna = glebokosc + szczelina if glebokosc > 0 else wysokosc * (1 - zgniot / 100)
    if wolna <= szczelina:
        raise BladGeometrii(T("Szczelina między częściami jest większa niż wysokość ściśniętej uszczelki. Wybierz wyższy przekrój albo zaznacz "
                              "„Bez rowka”."))
    return wolna


def _szczelina_promieniowa(walek, otwor):
    if otwor <= walek:
        raise BladGeometrii(T("Otwór musi mieć większą średnicę niż wałek."))
    return (otwor - walek) / 2


def _ustaw_promienie(z, walek, otwor, rozciagniecie):
    if z.rodzaj == W_WALKU:
        z.promien_dna = otwor / 2 - z.wysokosc_wolna
        if z.promien_dna <= 0.5:
            raise BladGeometrii(T("Wałek jest za cienki na taki rowek."))
        z.promien_podstawy = z.promien_dna / (1 + rozciagniecie / 100)
    if z.rodzaj == W_OTWORZE:
        # W otworze pierścień jest ściskany na obwodzie, więc podana wartość
        # oznacza nadwyżkę średnicy zewnętrznej, a nie rozciągnięcie.
        z.promien_dna = walek / 2 + z.wysokosc_wolna
        z.promien_podstawy = z.promien_dna * (1 + rozciagniecie / 100)


def ocen_zabudowe(z, praca, obroty_na_minute=0.0, walek=0.0, wargowa=False):
    """Porównuje dobór z zaleceniami producentów uszczelek gumowych.

    `wargowa`: warga się ugina, a nie zgniata, więc zakresy zgniotu
    i wypełnienia dla O-ringów jej nie dotyczą.
    """
    if z.rodzaj == SWOBODNA:
        return []
    zgniatanie = [] if wargowa else _ocen_zgniot(z, praca) + _ocen_wypelnienie(z)
    return zgniatanie + _ocen_rozciagniecie(z, praca) + _ocen_ruch(praca, obroty_na_minute, walek)


def _ocen_zgniot(z, praca):
    klucz = z.rodzaj if z.rodzaj == OSIOWA else "promieniowa"
    if z.zgniot <= 0:
        return [ostrzezenie(T("Brak zgniotu ({0}%). Uszczelka nie dotknie drugiej części.").format(liczba(z.zgniot, 1)))]
    if (praca, klucz) not in ZAKRESY_ZGNIOTU:
        return []
    od, do, zrodlo = ZAKRESY_ZGNIOTU[(praca, klucz)]
    if od <= z.zgniot <= do:
        return []
    kierunek = T("poniżej") if z.zgniot < od else T("powyżej")
    return [ostrzezenie(T("Zgniot {0}% jest {1} zakresu {2}–{3}% dla O-ringów gumowych ({4}).").format(liczba(z.zgniot, 1), kierunek, od, do, zrodlo))]


def _ocen_wypelnienie(z):
    if z.glebokosc <= 0:
        return []
    if z.wypelnienie > 100:
        return [ostrzezenie(T("Uszczelka nie mieści się w rowku: wypełnienie {0}%. TPU jest prawie nieściśliwe i rozepchnie części.").format(
            liczba(z.wypelnienie, 0)))]
    if z.wypelnienie > WYPELNIENIE_MAKS + 0.5:
        return [ostrzezenie(T("Wypełnienie rowka {0}% przekracza {1:.0f}% (Trelleborg B.2.5). Zostaw miejsce na rozszerzalność i tolerancje druku.").format(
            liczba(z.wypelnienie, 0), WYPELNIENIE_MAKS))]
    if z.wypelnienie < 60:
        return [informacja(T("Wypełnienie rowka {0}% – uszczelka ma dużo luzu na boki.").format(liczba(z.wypelnienie, 0)))]
    return []


def _ocen_rozciagniecie(z, praca):
    if z.rodzaj == W_OTWORZE:
        return []
    granica = ROZCIAGNIECIE[praca] or ROZCIAGNIECIE[STATYCZNA]
    if z.rozciagniecie > granica:
        return [ostrzezenie(T("Rozciągnięcie {0}% przekracza {1}% (Trelleborg B.2.3). Przekrój się zwęża, a materiał szybciej się starzeje.").format(
            liczba(z.rozciagniecie, 1), liczba(granica)))]
    return []


def _ocen_ruch(praca, obroty, walek):
    if praca == STATYCZNA:
        return []
    uwagi = [ostrzezenie(T("Uszczelnienie ruchowe z TPU jest eksperymentem: warstwy wydruku ścierają się, a tarcie grzeje materiał. Smaruj, "
                           "sprawdzaj zużycie i nie używaj tam, gdzie przeciek jest groźny."))]
    predkosc = predkosc_obwodowa(walek, obroty) if praca == OBROTOWA else 0.0
    if predkosc > PREDKOSC_MAKS:
        uwagi.append(ostrzezenie(T("Prędkość obwodowa {0} m/s przekracza {1} m/s podawane dla O-ringów (Trelleborg B.2.6).").format(
            liczba(predkosc), liczba(PREDKOSC_MAKS))))
    if praca == OBROTOWA:
        uwagi.append(informacja(T("Producent nie zaleca O-ringów na wałki obrotowe. Lepszy jest gotowy pierścień wargowy; wałek pod nim ma mieć Ra "
                                  "0,2–0,8 µm (Trelleborg, DIN 3760).")))
    return uwagi
