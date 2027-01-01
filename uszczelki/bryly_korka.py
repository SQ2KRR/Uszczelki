"""Bryła korka gwintowanego: łeb, rowek na przewód, rozcięcie i zwoje."""

import math

import FreeCAD as App
import Part

from . import korek_gwintowany as kg
from .jezyk import T
from .kontur import BladGeometrii

V = App.Vector
OS_Z = V(0, 0, 1)
ZAPAS = 1.0             # mm; o tyle narzędzia wychodzą poza korek
NAD_STOZKIEM = 0.2      # mm; stożek uszczelnia, więc nacięcie zwojów zaczyna się dopiero nad nim
# Część skoku, o którą narzędzie gwintu wystaje poza grzbiet zwojów: krawędź leżąca dokładnie na walcu gubiła całe cięcie.
# Kolejne wartości są na wypadek, gdyby pierwsza trafiła w podobny przypadek.
ZAKLADY = (0.03, 0.05, 0.08)


def dodatki(bryla, w):
    """Z obrotowego korka robi gotowy. Zwoje na końcu: rozcięcie gotowego gwintu bywało po cichu niepełne."""
    m = kg.wymiary(w)
    bryla = bryla.common(_graniastoslup(w, m))
    narzedzia = (_rowek_na_przewod(w, m) if m.luk else []) + (_rozciecie(w, m) if w.wersja_korka == kg.ROZCIETY else [])
    return _nagwintuj(bryla.cut(narzedzia) if narzedzia else bryla, w, m)


def _wielokat(punkty):
    return Part.Face(Part.makePolygon([*punkty, punkty[0]]))


# --- Łeb ---------------------------------------------------------------------------

def _graniastoslup(w, m):
    """Obejmuje cały korek. Gwint i stożek są węższe od łba, więc zmienia tylko łeb."""
    return _wielokat([V(x, y, -ZAPAS) for x, y in kg.zarys_lba(w, m)]).extrude(V(0, 0, m.koniec + 2 * ZAPAS))


# --- Rowek i rozcięcie -----------------------------------------------------------------

def _rowek_na_przewod(w, m):
    """Rowek od otworu do brzegu łba i łagodne przejście, w którym przewód skręca.

    Dach rowka zaczyna się dopiero za zagięciem. Gdy biegł też pod nim, oba dachy stykały się wzdłuż jednej linii
    i Open CASCADE gubił czasem całe cięcie.
    """
    wlot, os = kg.wlot_rowka(m, w.srednica_przewodu), m.luk + m.dach
    pod_zagieciem, z_dachem = [*wlot, (m.rowek, m.kanal)], [*wlot, *((y, m.kanal + h) for y, h in kg.dach_rowka(m))]
    return [_odcinek_rowka(pod_zagieciem, 0, os), _odcinek_rowka(z_dachem, os, m.naroze + ZAPAS), _zagiecie(m)]


def _odcinek_rowka(prawa, od, do):
    """Prosty rowek wzdłuż osi X; `prawa` to połowa jego zarysu."""
    prawa = [(prawa[0][0], -ZAPAS), *prawa]
    return _wielokat([V(od, y, z) for y, z in [*prawa, *((-y, z) for y, z in reversed(prawa))]]).extrude(V(do - od, 0, 0))


def _zagiecie(m):
    """Dach rowka obrócony o 90° dookoła osi zagięcia aż do prostego otworu."""
    r, z, os = m.rowek, m.od_uszczelnienia, m.luk + m.dach
    dach = kg.dach_rowka(m)
    # Zewnętrzną połowę przewodu mieszczą już otwór i rowek, więc po tamtej stronie jest prostokąt z zapasem, przycięty do nich.
    przekroj = _wielokat([V(x, y, z) for x, y in [(-os, r), *((h, y) for y, h in dach), *((h, -y) for y, h in reversed(dach)), (-os, -r)]])
    kolanko = przekroj.revolve(V(os, 0, z), V(0, -1, 0), 90)
    return kolanko.common(Part.makeBox(os, 2 * (r + ZAPAS), z - m.kanal, V(0, -r - ZAPAS, m.kanal)))


def _rozciecie(w, m):
    """Szczelina od przewodu na zewnątrz i nacięcia po drugiej stronie, bez których gruby korek nie dałby się rozchylić."""
    wynik = [Part.makeBox(m.naroze + ZAPAS, w.szerokosc_rozciecia, m.koniec + 2 * ZAPAS, V(0, -w.szerokosc_rozciecia / 2, -ZAPAS))]
    if m.naciecie_lba:
        wynik.append(_naciecie(m, -ZAPAS, m.naciecie_lba))
    if m.naciety_gwint:
        wynik.append(_naciecie(m, m.od_zwojow + NAD_STOZKIEM, m.koniec + ZAPAS))
    return wynik


def _naciecie(m, od, do):
    """Rowek z zaokrąglonym dnem, od zewnątrz do zawiasu."""
    r, dno, brzeg = kg.SZEROKOSC_NACIECIA / 2, -m.zawias_od, -m.naroze - ZAPAS
    luk = Part.Arc(V(dno - r, r, od), V(dno, 0, od), V(dno - r, -r, od)).toShape()
    boki = Part.makePolygon([V(dno - r, -r, od), V(brzeg, -r, od), V(brzeg, r, od), V(dno - r, r, od)])
    return Part.Face(Part.Wire([luk, *boki.Edges])).extrude(V(0, 0, do - od))


# --- Zwoje ----------------------------------------------------------------------------

def _nagwintuj(bryla, w, m):
    """Open CASCADE potrafi bez błędu oddać bryłę, z której nic nie wyciął, więc ubytek porównujemy z obliczonym."""
    oczekiwany = ubytek(w, m)
    for zaklad in ZAKLADY:
        wynik = bryla.cut(_rowek_gwintu(w, m, zaklad))
        if wynik.isValid() and abs(bryla.Volume - wynik.Volume - oczekiwany) < 0.01 * oczekiwany:
            return wynik
    raise BladGeometrii(T("Nie udało się naciąć gwintu. Zmień lekko jego długość albo luz."))


def _rowek_gwintu(w, m, zaklad):
    """Jeden rowek śrubowy na całej długości zwojów."""
    skok, promien = m.gwint.skok, m.grzbiet + zaklad * m.gwint.skok
    dno, gora = m.gwint.polowa_rowka(m.rdzen, w.luz_gwintu), m.gwint.polowa_rowka(promien, w.luz_gwintu)
    # Zwoje liczymy od ścianki, żeby zmiana luzu albo stożka nie przestawiała rowka na przewód.
    poczatek = m.leb - skok
    helisa = Part.makeLongHelix(skok, m.koniec - m.leb + 2 * skok, (m.rdzen + m.grzbiet) / 2, 0, False)
    helisa.translate(V(0, 0, poczatek))
    zarys = Part.makePolygon([V(r, 0, poczatek + z) for r, z in ((m.rdzen, -dno), (promien, -gora), (promien, gora), (m.rdzen, dno), (m.rdzen, -dno))])
    rowek = Part.Wire(helisa.Edges).makePipeShell([zarys], True, True)
    # Obrót gwintu w jedną stronę przestawia wkręcony korek w drugą, a rowek na przewód zostaje na osi X.
    rowek.rotate(V(), OS_Z, -w.obrot_rowka)
    # Stożek pod łbem musi zostać cały, bo to on uszczelnia.
    return rowek.common(Part.makeCylinder(promien + ZAPAS, m.koniec - m.od_zwojow + ZAPAS, V(0, 0, m.od_zwojow)))


def ubytek(w, m, kroki=200):
    """Objętość rowka między zwojami, ze ściętym końcem gwintu i bez miejsca, które zabrały już rozcięcie i nacięcie."""
    dr, suma = (m.grzbiet - m.rdzen) / kroki, 0.0
    zabrane = (w.szerokosc_rozciecia if w.wersja_korka == kg.ROZCIETY else 0.0) + (kg.SZEROKOSC_NACIECIA if m.naciety_gwint else 0.0)
    for r in (m.rdzen + (i + 0.5) * dr for i in range(kroki)):
        # Na każdej wysokości rowek zajmuje tę samą część obwodu.
        udzial, wysokosc = 2 * m.gwint.polowa_rowka(r, w.luz_gwintu) / m.gwint.skok, m.koniec - m.od_zwojow - (r - m.grzbiet + m.scieta)
        suma += (2 * math.pi * r - zabrane) * udzial * wysokosc * dr
    return suma
