"""Rączki dźwigni przyssawki: kształt widziany z góry, nosek i moletowanie.

Rączka powstaje w położeniu zamkniętym: leży w płaszczyźnie XY, oś dźwigni
jest w początku układu, a uchwyt biegnie w stronę +X. Do druku trafia
odwrócona wierzchem na stół, więc wszystkie boki są pionowe.
"""

import math
from dataclasses import dataclass

import FreeCAD as App
import Part

from . import przyssawki as ps

V = App.Vector
NOSEK_WYSOKOSC, NOSEK_SCIANKA = 6.0, 3.0
PALEC, OPRAWA_PALCA = (20.0, 26.0), 4.5     # mm; kółko rośnie z przyssawką, ale zawsze mieści palec
POLE_MOLETU = 2.0      # mm płaskiego między rowkami; drobniejsze kratki odkleją się od stołu


@dataclass(frozen=True)
class _Miejsce:
    """Prostokąt, który dostaje rączka: od tyłu policzków do końca chwytu."""
    tyl: float
    poczatek: float     # za policzkami; tu może się zmieniać szerokość
    polowa: float
    dol: float
    grubosc: float
    dlugosc: float

    def plyta(self, x0, x1, polowa):
        return Part.makeBox(x1 - x0, 2 * polowa, self.grubosc, V(x0, -polowa, self.dol))

    def krazek(self, x, promien, y=0.0):
        return Part.makeCylinder(promien, self.grubosc, V(x, y, self.dol))

    def wielokat(self, prawa):
        """Obrys podany po stronie +Y, odbity na drugą."""
        punkty = [V(x, y, self.dol) for x, y in prawa] + [V(x, -y, self.dol) for x, y in reversed(prawa)]
        return Part.Face(Part.makePolygon([*punkty, punkty[0]])).extrude(V(0, 0, self.grubosc))


def _palec(w):
    """Średnica kółka na palec."""
    return min(max(PALEC[0], 0.4 * w.srednica_przyssawki), PALEC[1])


def _najkrotsza(w, polowa):
    """Ile uchwytu wystaje za policzki, żeby zmieścił się wybrany kształt."""
    return {ps.LOPATKA: 3.4 * polowa, ps.NA_PALEC: _palec(w) + 2 * OPRAWA_PALCA + 1.0, ps.POPRZECZKA: 2.0 * polowa}.get(w.ksztalt_raczki, polowa)


def _miejsce(w):
    m, polowa = ps.mechanizm(w), ps.mechanizm(w).szerokosc / 2
    poczatek = max(m.zamknieta, 8.0)
    return _Miejsce(-m.otwarta, poczatek, polowa, m.pod_raczka, w.srednica_sworznia + 1.0, max(w.dlugosc_dzwigni, poczatek + _najkrotsza(w, polowa)))


# --- Kształty: (bryła, początek chwytu, koniec chwytu od spodu) ------------------------

def _prosta(a, _w):
    srodek = a.dlugosc - a.polowa
    return a.plyta(a.tyl, srodek, a.polowa).fuse(a.krazek(srodek, a.polowa)), 0.45 * a.dlugosc, a.dlugosc


def _lopatka(a, _w):
    """Przewężenie za policzkami i koło na końcu szersze od obudowy trzpienia."""
    promien, szyjka = 1.25 * a.polowa, 0.65 * a.polowa
    srodek = a.dlugosc - promien
    x = 0.5 * (a.poczatek + srodek)
    obrys = a.wielokat([(a.tyl, a.polowa), (a.poczatek, a.polowa), (x, szyjka), (srodek, promien)])
    return obrys.fuse(a.krazek(srodek, promien)), srodek - 0.55 * promien, a.dlugosc


def _z_noskiem(a, _w):
    """Nosek pod końcem zatrzymuje palec, który podnosi rączkę. W druku rośnie w górę."""
    bryla, od, do = _prosta(a, _w)
    srodek, wewnatrz = a.dlugosc - a.polowa, a.polowa - NOSEK_SCIANKA
    spod = V(srodek, 0, a.dol - NOSEK_WYSOKOSC)
    luk = Part.makeCylinder(a.polowa, NOSEK_WYSOKOSC + 1, spod).cut(Part.makeCylinder(wewnatrz, NOSEK_WYSOKOSC + 1, spod))
    luk = luk.common(Part.makeBox(a.polowa, 2 * a.polowa, NOSEK_WYSOKOSC + 1, V(srodek + 0.35 * a.polowa, -a.polowa, spod.z)))
    return bryla.fuse(luk), od, srodek + 0.35 * a.polowa


def _na_palec(a, w):
    otwor = _palec(w) / 2
    promien = otwor + OPRAWA_PALCA
    srodek = a.dlugosc - promien
    bryla = a.plyta(a.tyl, srodek, a.polowa).fuse(a.krazek(srodek, promien))
    return bryla.cut(Part.makeCylinder(otwor, a.grubosc + 2, V(srodek, 0, a.dol - 1))), srodek - otwor, a.dlugosc


def _z_poprzeczka(a, _w):
    """Belka w poprzek; trzon jest węższy, żeby palce weszły pod oba końce."""
    gruba, zasieg = max(5.0, 0.5 * a.polowa), 1.9 * a.polowa
    srodek = a.dlugosc - gruba
    trzon = a.wielokat([(a.tyl, a.polowa), (a.poczatek, a.polowa), (a.poczatek + 0.5 * a.polowa, 0.6 * a.polowa), (srodek, 0.6 * a.polowa)])
    belka = a.plyta(srodek - gruba, srodek + gruba, zasieg - gruba).fuse([a.krazek(srodek, gruba, y) for y in (gruba - zasieg, zasieg - gruba)])
    return trzon.fuse(belka), srodek - gruba, a.dlugosc


_KSZTALTY = {ps.PROSTA: _prosta, ps.LOPATKA: _lopatka, ps.NOSEK: _z_noskiem, ps.NA_PALEC: _na_palec, ps.POPRZECZKA: _z_poprzeczka}


# --- Moletowanie ------------------------------------------------------------------------

def _rowki(pole, kat, z, znak, glebokosc):
    """Rowki V przez całe pole; `znak` mówi, z której strony rączki leżą."""
    x0, x1, y = pole
    srodek, zasieg = (x0 + x1) / 2, math.hypot((x1 - x0) / 2, y) + 1
    podzialka, wynik = 2 * glebokosc + POLE_MOLETU, []
    zapas = 0.2         # rowek wychodzi poza powierzchnię, inaczej zostaje na niej cienka błona
    trojkat = Part.Face(Part.makePolygon([V(-glebokosc - zapas, -zasieg, znak * zapas), V(glebokosc + zapas, -zasieg, znak * zapas),
                                          V(0, -zasieg, -znak * glebokosc), V(-glebokosc - zapas, -zasieg, znak * zapas)]))
    ile = int(zasieg / podzialka)
    for i in range(-ile, ile + 1):
        rowek = trojkat.extrude(V(0, 2 * zasieg, 0))
        rowek.translate(V(i * podzialka, 0, 0))
        rowek.rotate(V(), V(0, 0, 1), kat)
        rowek.translate(V(srodek, 0, z))
        wynik.append(rowek)
    return wynik


def _moletuj(bryla, a, chwyt, od, do):
    glebokosc = 0.15 * a.grubosc
    y = bryla.BoundBox.YMax
    for z, znak, koniec in ((a.dol + a.grubosc, 1, a.dlugosc), (a.dol, -1, do)):
        pole = (od, koniec - 1.5, y)
        granica = Part.makeBox(pole[1] - od, 2 * y + 2, 4, V(od, -y - 1, z - 2))
        for kat in ((0,) if chwyt == ps.POPRZECZNE else (45, -45)):
            rowki = Part.makeCompound(_rowki(pole, kat, z, znak, glebokosc)).common(granica)
            bryla = bryla.cut(rowki)
    return bryla


def raczka(w, z_moletem=True):
    """Sam uchwyt, bez policzków i otworu na oś."""
    a = _miejsce(w)
    bryla, od, do = _KSZTALTY[w.ksztalt_raczki](a, w)
    bryla = bryla.removeSplitter()
    return _moletuj(bryla, a, w.chwyt_raczki, od, do) if z_moletem and w.chwyt_raczki != ps.GLADKI else bryla
