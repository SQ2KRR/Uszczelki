"""Obudowa z regulacją skoku: pierścień ze schodkami i pokrętło.

Pokrętło stoi na trzech stopach. Po uniesieniu i obrocie o ząbek trafiają na
schodek wyżej albo niżej, więc krzywka dźwigni zaczyna z innej wysokości.
"""

import math

import FreeCAD as App
import Part

from . import przyssawki as ps
from .bryly import sprawdzona

V = App.Vector
SZEROKOSC_GRZBIETU, LUZ_STOPY, ZEBRO = 1.0, 0.4, 3.0    # mm
RYFLE, GLEBOKOSC_RYFLA = 36, 0.7


def bryla_obrotowa(punkty):
    bryla = Part.Face(Part.makePolygon([V(r, 0, z) for r, z in [*punkty, punkty[0]]])).revolve(V(), V(0, 0, 1), 360)
    return bryla if bryla.Volume > 0 else bryla.reversed()


def ucho_obudowy(w, m):
    """Ucho leży w płaszczyźnie stropu, więc drukuje się razem z nim na stole."""
    r = w.otwor_zaczepu / 2 + 4.0
    x, z = -(m.promien_obudowy + w.otwor_zaczepu / 2 + 1.0), m.spod_stropu
    h = w.srednica_sworznia
    plytka = Part.makeBox(-x - m.promien_obudowy + 2, 2 * r, h, V(x, -r, z)).fuse(Part.makeCylinder(r, h, V(x, 0, z)))
    return plytka.cut(Part.makeCylinder(w.otwor_zaczepu / 2, h + 2, V(x, 0, z - 1)))


def _wycinek(r0, r1, z0, z1, od, do):
    """Kawałek pierścienia między dwoma kątami w stopniach."""
    pelny = Part.makeCylinder(r1, z1 - z0, V(0, 0, z0), V(0, 0, 1), do - od).cut(Part.makeCylinder(r0, z1 - z0 + 2, V(0, 0, z0 - 1)))
    pelny.rotate(V(), V(0, 0, 1), od)
    return pelny


def _kat_schodka(s, grupa, stopien):
    """Początek schodka. Przy najwyższej nastawie stopa stoi po stronie +X, naprzeciw ucha."""
    return 360 / ps.GRUPY_SCHODKOW * grupa + s.kat * (stopien - s.ile + 0.5)


def pierscien(w):
    """Każdy schodek kończy grzbiet od strony niższego sąsiada, żeby pokrętło samo nie zjechało."""
    s = ps.schodki(w)
    r0, r1 = s.wewnetrzny, s.zewnetrzny
    grzbiet = math.degrees(SZEROKOSC_GRZBIETU / r0)
    czesci = []
    for grupa in range(ps.GRUPY_SCHODKOW):
        for stopien in range(s.ile):
            od, wierzch = _kat_schodka(s, grupa, stopien), s.najnizszy + stopien * s.zab
            czesci.append(_wycinek(r0, r1, s.dol, wierzch, od, od + s.kat))
            if stopien:
                czesci.append(_wycinek(r0, r1, s.dol, wierzch + ps.GRZBIET, od, od + grzbiet))
        koniec = _kat_schodka(s, grupa, s.ile)
        czesci.append(_wycinek(r0, r1, s.dol, s.najnizszy + s.zakres + ps.GRZBIET, koniec - grzbiet, koniec))
    return sprawdzona(czesci[0].fuse(czesci[1:]).removeSplitter())


def pokretlo(w):
    """Strop, na którym opiera się dźwignia, płaszcz do chwytania i tuleja prowadząca cięgno."""
    s, m = ps.schodki(w), ps.mechanizm(w)
    otwor, zew, plaszcz = ps.promien_trzpienia(w) + ps.LUZ_TRZPIENIA, m.promien_obudowy, s.zewnetrzny + ps.LUZ_PLASZCZA
    tuleja, strop, gora = otwor + ps.SCIANKA_TULEI, s.spod_stropu, m.szczyt_obudowy
    bryla = bryla_obrotowa([(otwor, s.spod_tulei), (tuleja, s.spod_tulei), (tuleja, strop), (plaszcz, strop), (plaszcz, s.spod_plaszcza),
                            (zew, s.spod_plaszcza), (zew, gora), (otwor, gora)])
    bryla = bryla.cut(_ryfle(zew, s.spod_plaszcza, gora)).fuse(_stopy(s, tuleja, plaszcz))
    return sprawdzona((bryla.fuse(ucho_obudowy(w, m)) if w.otwor_zaczepu > 0 else bryla).removeSplitter())


def _stopy(s, tuleja, plaszcz):
    """Stopa stoi na schodku, a żebro przenosi na nią nacisk dźwigni ze środka stropu."""
    polowa = s.kat / 2 - math.degrees((SZEROKOSC_GRZBIETU + LUZ_STOPY) / s.wewnetrzny)
    dol, strop = s.najnizszy + s.zakres, s.spod_stropu
    szerokosc = min(ZEBRO, 2 * s.wewnetrzny * math.sin(math.radians(polowa)) - 0.1)
    wynik = []
    for grupa in range(ps.GRUPY_SCHODKOW):
        kat = 360 / ps.GRUPY_SCHODKOW * grupa
        zebro = Part.makeBox(s.wewnetrzny + 1 - tuleja + 0.5, szerokosc, strop - dol + 0.5, V(tuleja - 0.5, -szerokosc / 2, dol))
        zebro.rotate(V(), V(0, 0, 1), kat)
        wynik += [zebro, _wycinek(s.wewnetrzny + 0.3, plaszcz + 0.5, dol, strop + 0.5, kat - polowa, kat + polowa)]
    return wynik


def _ryfle(promien, dol, gora):
    g = GLEBOKOSC_RYFLA
    rowek = Part.Face(Part.makePolygon([V(promien - g, 0, dol - 1), V(promien + 0.2, g + 0.2, dol - 1), V(promien + 0.2, -g - 0.2, dol - 1),
                                        V(promien - g, 0, dol - 1)])).extrude(V(0, 0, gora - dol + 2))
    wynik = []
    for i in range(RYFLE):
        kopia = rowek.copy()
        kopia.rotate(V(), V(0, 0, 1), 360 / RYFLE * i)
        wynik.append(kopia)
    return Part.makeCompound(wynik)


def w_nastawie(bryla, w, nastawa):
    """Pokrętło przestawione z najwyższej nastawy na inną, liczoną od zera."""
    s = ps.schodki(w)
    nizej = s.ile - 1 - nastawa
    kopia = bryla.copy()
    kopia.rotate(V(), V(0, 0, 1), -s.kat * nizej)
    kopia.translate(V(0, 0, -s.zab * nizej))
    return kopia
