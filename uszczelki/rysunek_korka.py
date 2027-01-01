"""Rysunek korka z gwintem: wkręcony w ściankę, z przewodem, i łeb widziany z zewnątrz.

Rysujemy z wymiarów, a nie z bryły, bo nacięcie zwojów trwa ponad sekundę,
a podgląd ma nadążać za wpisywaniem. Zgodność z bryłą sprawdza test.

Na przekroju oś korka leży poziomo: po lewej jest strona zewnętrzna, po prawej wnętrze obudowy,
a rowek na przewód patrzy w dół, tak jak powinien po wkręceniu.
"""

import math

from . import korek_gwintowany as kg
from .jezyk import T
from .kontur import Wymiar
from .rysunek import JASNY, Plotno
from .uwagi import liczba

KROK = 0.05     # mm; co tyle liczymy promień zwojów
ODCINKI = 24    # na ćwierć okręgu
# Części połowy łba, żeby mały i duży korek wyglądały tak samo.
ZAPAS, BRZEG_SCIANKI = 0.6, 1.18


def rysunek(w, kolory=JASNY):
    m = kg.wymiary(w)
    # Na wprost dochodzi u góry drugi wymiar: miejsce na łuk przewodu.
    r = Plotno(460, 300, kolory, (34, 60 if _na_wprost(m) else 42, 46, 44))
    _scianka(r, w, m)
    if m.kanal:
        r.ksztalt([_przewod(w, m)], kolory["czesc"], kolory["linia_czesci"], 1.2)
    r.ksztalt(przekroj(w, m), kolory["material"], kolory["linia"], 1.6)
    for od, do, brzeg in _naciecia(m):
        r.ksztalt([[(od, m.zawias_od), (od, brzeg), (do, brzeg), (do, m.zawias_od)]], linia=kolory["linia_czesci"], grubosc=0.9, przerywana=True)
    _wymiary(r, w, m)
    _z_zewnatrz(r, w, m)
    r.podpis(T("Szare: ścianka i przewód. Po lewej łeb widziany z zewnątrz.") if m.kanal else T("Szara jest ścianka. Po lewej łeb widziany z zewnątrz."))
    return r.svg()


def _naciecia(m):
    """Nacięcia naprzeciw rozcięcia: (od, do, promień zewnętrzny), licząc od czoła łba."""
    lba, gwintu = (0, m.naciecie_lba, m.polowa_lba), (m.od_zwojow, m.koniec, m.grzbiet)
    return ([lba] if m.naciecie_lba else []) + ([gwintu] if m.naciety_gwint else [])


def _na_wprost(m):
    return m.kanal and not m.luk


# --- Przekrój ------------------------------------------------------------------------

def przekroj(w, m):
    """Korek przecięty w płaszczyźnie rowka: kontury z punktów (odległość od czoła łba, wysokość nad osią)."""
    gora, dol = _zewnatrz(w, m, 180), _zewnatrz(w, m, 0)
    if not m.kanal:
        return [[*_strona(gora, 1), *reversed(_strona(dol, -1))]]
    if m.luk:
        dach = m.kanal + m.dach
        # Po stronie rowka z łba zostaje tylko dno przy ściance.
        dol = [(m.polowa_lba, dach), *((p, z) for p, z in dol if z > dach), *_wnetrze_z_zagieciem(m)]
    else:
        dol += kg.wnetrze(m)
    return [_strona([*gora, *kg.wnetrze(m)], 1), _strona(dol, -1)]


def _wnetrze_z_zagieciem(m):
    os = m.luk + m.dach
    prosty = [(p, z) for p, z in kg.wnetrze(m) if z > m.od_uszczelnienia]
    return [*prosty, (m.kanal, m.od_uszczelnienia), *((os - x, m.od_uszczelnienia - y) for x, y in _cwiartka(m.luk))]


def _cwiartka(promien):
    katy = (math.pi / 2 * i / ODCINKI for i in range(ODCINKI + 1))
    return [(promien * math.cos(k), promien * math.sin(k)) for k in katy]


def _strona(punkty, znak):
    return [(z, znak * promien) for promien, z in punkty]


def _zewnatrz(w, m, kat):
    """(promień, odległość od czoła) od łba do końca gwintu; `kat` mówi, po której stronie osi."""
    leb = [(min(p, m.polowa_lba), z) for p, z in kg.zewnatrz(m) if z <= m.leb]
    return [*leb, *_gwint(w, m, kat, m.koniec)]


def _gwint(w, m, kat, do):
    """Stożek pod łbem i zwoje. Rowek śrubowy na każdym stopniu obrotu leży trochę dalej."""
    skok, srodek = m.gwint.skok, m.leb + (kat + w.obrot_rowka) / 360 * m.gwint.skok
    punkty = [(m.stozek, m.leb), (m.grzbiet, m.od_zwojow)]
    ile = math.ceil((do - m.od_zwojow) / KROK)
    for i in range(ile + 1):
        z = m.od_zwojow + (do - m.od_zwojow) * i / ile
        od_srodka = abs((z - srodek + skok / 2) % skok - skok / 2)
        punkty.append((min(m.gwint.promien(od_srodka, w.luz_gwintu), m.grzbiet - max(0.0, z - m.koniec + m.scieta)), z))
    return punkty


# --- Otoczenie --------------------------------------------------------------------------

def _scianka(r, w, m):
    """Grubości ścianki program nie zna, więc rysuje trochę krótszą od gwintu."""
    spod, brzeg = m.leb + 0.85 * w.dlugosc_gwintu, BRZEG_SCIANKI * m.polowa_lba
    for znak, kat in ((1, 180), (-1, 0)):
        r.ksztalt([_strona([(brzeg, m.leb), (brzeg, spod), *reversed(_gwint(w, m, kat, spod))], znak)], r.k["czesc"], r.k["linia_czesci"], 1.2)


def _przewod(w, m):
    """Obrys przewodu: z wnętrza obudowy prosto, potem łukiem w dół."""
    polowa, zapas = w.srednica_przewodu / 2, ZAPAS * m.polowa_lba
    os, poczatek = (m.luk + m.dach, m.od_uszczelnienia) if m.luk else ((kg.NORMA_GIECIA + 0.5) * w.srednica_przewodu, 0.0)
    dol = -max(m.polowa_lba, os) - zapas

    def bok(odsuniecie):
        luk = [(poczatek - y, x - os) for x, y in _cwiartka(os + odsuniecie)]
        return [(m.koniec + zapas, odsuniecie), *luk, (luk[-1][0], dol)]
    return [*bok(polowa), *reversed(bok(-polowa))]


def _wymiary(r, w, m):
    gora, dol = BRZEG_SCIANKI * m.polowa_lba, -BRZEG_SCIANKI * m.polowa_lba
    r.wymiar(Wymiar((0, m.polowa_lba), (m.leb, gora), "", "poziomy", 1), liczba(m.leb, 1))
    if _na_wprost(m):
        miejsce = kg.miejsce_na_przewod(w)
        r.wymiar(Wymiar((m.leb - miejsce, 0), (m.leb, gora), "", "poziomy", 2), liczba(miejsce, 1))
    r.wymiar(Wymiar((m.leb, dol), (m.koniec, dol), "", "poziomy", -1), f"L {liczba(w.dlugosc_gwintu, 1)}")
    if m.kanal:
        polowa, dalej = w.srednica_przewodu / 2, m.koniec + ZAPAS * m.polowa_lba
        r.wymiar(Wymiar((dalej, -polowa), (dalej, polowa), "", "pionowy", 0.6), f"d {liczba(w.srednica_przewodu, 1)}")


# --- Widok z zewnątrz --------------------------------------------------------------------

def _z_zewnatrz(r, w, m):
    """Łeb od strony, z której się go dokręca: rowkiem w dół."""
    brzeg = m.polowa_lba * 2 / math.sqrt(3) if w.ksztalt_lba == kg.SZESCIOKAT else m.polowa_lba
    srodek = m.leb - kg.miejsce_na_przewod(w) - ZAPAS * m.polowa_lba - brzeg

    def na_rysunku(punkty):
        return [(srodek + y, -x) for x, y in punkty]
    r.ksztalt([na_rysunku(kg.zarys_lba(w, m))], r.k["material"], r.k["linia"], 1.6)
    if m.naciecie_lba:
        r.ksztalt([na_rysunku(_szczelina(-m.zawias_od - kg.SZEROKOSC_NACIECIA / 2, -m.polowa_lba, kg.SZEROKOSC_NACIECIA / 2))], r.k["tlo"], r.k["linia"], 1.2)
    polowa = kg.wlot_rowka(m, w.srednica_przewodu)[0][0] if m.luk else w.srednica_przewodu / 2
    if m.kanal:
        koniec = (1 + ZAPAS) * m.polowa_lba if m.luk else 0.0
        r.ksztalt([na_rysunku(_szczelina(0.0, koniec, polowa))], r.k["czesc"], r.k["linia_czesci"], 1.2)
    if w.wersja_korka == kg.ROZCIETY:
        # Przy wyjściu w bok rozcięcie chowa się za przewodem, stąd linia przerywana.
        r.odcinek((srodek, 0 if m.luk else -w.srednica_przewodu / 2), (srodek, -m.polowa_lba), r.k["akcent"], 1.4, bool(m.luk))
        r.napis((srodek + (polowa if m.luk else 0.0), -(1 + 0.6 * ZAPAS) * m.polowa_lba), T("rozcięcie"), r.k["akcent"])
    r.wymiar(Wymiar((srodek - brzeg, -m.polowa_lba), (srodek - brzeg, m.polowa_lba), "", "pionowy", -0.6), liczba(2 * m.polowa_lba, 1))


def _szczelina(od, do, promien):
    """Podłużny otwór wzdłuż osi X, zaokrąglony na początku; równe końce dają okrąg."""
    strona = 1 if do >= od else -1
    zakres = 180 if do != od else 360
    luk = [(od + strona * promien * math.cos(math.radians(k)), promien * math.sin(math.radians(k))) for k in range(90, 91 + zakres, 10)]
    return luk if zakres == 360 else [(do, promien), *luk, (do, -promien)]
