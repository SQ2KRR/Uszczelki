"""Ścieżki i obrysy: owal, prostokąt, wielokąt, kontur z modelu.

Wszystkie funkcje oddają Part.Wire w płaszczyźnie XY: zamknięty, a dla
odcinka prostego otwarty.
"""

import math

import FreeCAD as App
import Part

from .jezyk import T
from .kontur import BladGeometrii, zaokraglona_lamana
from .uklad import ELIPSA, ODCINEK, OKRAG, OWAL, PROSTOKAT, WIELOKAT, Z_MODELU

V = App.Vector


def kontur(ksztalt, dlugosc, szerokosc=0.0, promien=0.0, boki=6):
    """Kontur o zadanym gabarycie, ze środkiem w początku układu."""
    if min(dlugosc, szerokosc or dlugosc) <= 0:
        raise BladGeometrii(T("Wymiary konturu muszą być dodatnie."))
    if ksztalt == OKRAG:
        return Part.Wire(Part.makeCircle(dlugosc / 2))
    if ksztalt == ODCINEK:
        return Part.Wire(Part.makeLine(V(-dlugosc / 2, 0, 0), V(dlugosc / 2, 0, 0)))
    if ksztalt == ELIPSA:
        return _elipsa(dlugosc / 2, szerokosc / 2)
    if ksztalt == OWAL:
        return prostokat(dlugosc, szerokosc, min(dlugosc, szerokosc) / 2)
    if ksztalt == PROSTOKAT:
        return prostokat(dlugosc, szerokosc, promien)
    if ksztalt == WIELOKAT:
        return wielokat(dlugosc, int(boki), promien)
    raise BladGeometrii(T("Kształt „{0}” wymaga wskazania konturu w modelu.").format(T(ksztalt)))


def _elipsa(a, b):
    if abs(a - b) < 1e-7:
        return Part.Wire(Part.makeCircle(a))
    if a > b:
        return Part.Wire(Part.Ellipse(V(), a, b).toShape())
    return Part.Wire(Part.Ellipse(V(0, b, 0), V(a, 0, 0), V()).toShape())


def prostokat(dlugosc, szerokosc, promien):
    a, b = dlugosc / 2, szerokosc / 2
    r = min(promien, a, b)
    if r >= min(a, b) - 1e-6 and abs(a - b) < 1e-6:
        return Part.Wire(Part.makeCircle(a))
    if r <= 1e-6:
        return Part.makePolygon([V(-a, -b), V(a, -b), V(a, b), V(-a, b), V(-a, -b)])
    return _z_punktow([(-a, -b, r), (a, -b, r), (a, b, r), (-a, b, r)])


def wielokat(srednica_opisana, boki, promien):
    if boki < 3:
        raise BladGeometrii(T("Wielokąt musi mieć co najmniej 3 boki."))
    r = srednica_opisana / 2
    katy = [2 * math.pi * i / boki + math.pi / 2 for i in range(boki)]
    return _z_punktow([(r * math.cos(k), r * math.sin(k), promien) for k in katy])


def _z_punktow(punkty):
    from .bryly import drut
    return drut(zaokraglona_lamana(punkty)[0], lambda x, y: V(x, y, 0))


def odsun(drut, odleglosc):
    """Kontur równoległy: dodatnia odległość na zewnątrz, ujemna do środka."""
    if abs(odleglosc) < 1e-9:
        return drut
    if not drut.isClosed():
        return _odsuniety_odcinek(drut, odleglosc)
    okrag = drut.Edges[0].Curve if len(drut.Edges) == 1 else None
    if isinstance(okrag, Part.Circle):
        return _odsuniety_okrag(okrag, odleglosc)
    try:
        wynik = drut.makeOffset2D(odleglosc, 0, False, False, True)
    except (Part.OCCError, App.Base.FreeCADError, ValueError, RuntimeError) as blad:
        # Wersje FreeCAD zgłaszają pusty wynik odsunięcia różnymi wyjątkami.
        raise BladGeometrii(T("Nie da się odsunąć konturu o tyle. Zmniejsz szerokość albo odsunięcie.")) from blad
    druty = wynik.Wires
    if len(druty) != 1 or not druty[0].isClosed():
        raise BladGeometrii(T("Po odsunięciu kontur rozpada się na części. Zmniejsz odsunięcie albo szerokość."))
    return uporzadkuj(druty[0])


def _odsuniety_odcinek(drut, odleglosc):
    p, q = (w.Point for w in drut.OrderedVertexes)
    n = V(q.y - p.y, p.x - q.x, 0).normalize() * odleglosc
    return Part.Wire(Part.makeLine(p + n, q + n))


def pas(drut, zapas):
    """Pole objęte ścieżką z zapasem; dla odcinka pas po obu stronach."""
    if drut.isClosed():
        return Part.Face(odsun(drut, zapas))
    prawa, lewa = (odsun(drut, x).OrderedVertexes for x in (zapas, -zapas))
    return Part.Face(Part.makePolygon([w.Point for w in (*prawa, *reversed(lewa), prawa[0])]))


def _odsuniety_okrag(okrag, odleglosc):
    r = okrag.Radius + odleglosc
    if r <= 1e-3:
        raise BladGeometrii(T("Okrąg jest za mały na takie odsunięcie."))
    return Part.Wire(Part.makeCircle(r, okrag.Center, V(0, 0, 1)))


def uporzadkuj(drut):
    """Usuwa krawędzie zerowej długości i ustala kolejność krawędzi."""
    krawedzie = [k for k in drut.Edges if k.Length > 1e-6]
    grupy = Part.sortEdges(krawedzie)
    if len(grupy) != 1:
        raise BladGeometrii(T("Kontur składa się z rozłącznych części."))
    wynik = Part.Wire(grupy[0])
    if not wynik.isClosed():
        raise BladGeometrii(T("Kontur nie jest zamknięty."))
    return wynik


def zaokraglij_naroza(drut, promien):
    """Zaokrągla naroża ostre i ciaśniejsze niż zadany promień.

    Odsunięcie do środka i z powrotem zaokrągla naroża wypukłe, a na
    zewnątrz i z powrotem – wklęsłe. Działa dla dowolnego konturu.
    """
    if promien <= 0 or not _za_ciasny(drut, promien):
        return drut
    drut = odsun(odsun(drut, -promien), promien)
    if _za_ciasny(drut, promien):
        drut = odsun(odsun(drut, promien), -promien)
    return drut


def _za_ciasny(drut, promien):
    luki = [k.Curve.Radius for k in drut.Edges if isinstance(k.Curve, Part.Circle)]
    return ma_ostre_naroza(drut) or any(r < promien - 1e-6 for r in luki)


def ma_ostre_naroza(drut):
    """Czy sąsiednie krawędzie tworzą załamanie większe niż 1°."""
    krawedzie = drut.OrderedEdges
    if len(krawedzie) < 2:
        return False
    pary = zip(krawedzie, krawedzie[1:] + krawedzie[:1], drut.OrderedVertexes[1:] + drut.OrderedVertexes[:1])
    return any(_zalamanie(a, b, w.Point) > math.radians(1) for a, b, w in pary)


def _zalamanie(a, b, p):
    t = [_styczna_w(k, p) for k in (a, b)]
    kat = t[0].getAngle(t[1])
    return min(kat, math.pi - kat) if a.isSame(b) else _bez_zwrotu(kat, a, b, p)


def _bez_zwrotu(kat, a, b, p):
    """Styczne mogą mieć dowolny zwrot; liczy się, czy krawędzie idą dalej prosto."""
    ka, kb = _w_glab(a, p), _w_glab(b, p)
    return math.pi - ka.getAngle(kb)


def _styczna_w(k, p):
    t = min((k.FirstParameter, k.LastParameter), key=lambda x: k.valueAt(x).distanceToPoint(p))
    return k.tangentAt(t)


def _w_glab(k, p):
    """Styczna w punkcie p skierowana do wnętrza krawędzi."""
    poczatek = k.valueAt(k.FirstParameter).distanceToPoint(p) <= k.valueAt(k.LastParameter).distanceToPoint(p)
    t = k.FirstParameter if poczatek else k.LastParameter
    s = k.tangentAt(t)
    return s if poczatek else s * -1


def gabaryt(drut):
    b = drut.BoundBox
    return b.XLength, b.YLength


__all__ = ["ELIPSA", "ODCINEK", "OKRAG", "OWAL", "PROSTOKAT", "WIELOKAT", "Z_MODELU", "gabaryt", "kontur", "ma_ostre_naroza", "odsun", "pas",
           "prostokat", "uporzadkuj", "wielokat", "zaokraglij_naroza"]
