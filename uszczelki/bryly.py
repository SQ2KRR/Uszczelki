"""Zamiana przekrojów na bryły Open CASCADE.

Pierścienie powstają przez obrót, uszczelki po konturze przez prowadzenie
przekroju wzdłuż ścieżki. Łuki pozostają łukami; nic nie jest siatką.
"""

import math

import FreeCAD as App
import Part

from .jezyk import T
from .kontur import BladGeometrii, Odcinek
from .uklad import W_GORE, ustaw_przekroj
from .uwagi import liczba

V = App.Vector
OS_Z = V(0, 0, 1)


# --- Krawędzie ---------------------------------------------------------------

def drut(kontur, na_punkt):
    """Kontur → Part.Wire. `na_punkt` zamienia (u, v) na punkt przestrzeni."""
    return Part.Wire([_krawedz(s, na_punkt) for s in kontur.segmenty])


def _krawedz(s, na_punkt):
    if isinstance(s, Odcinek):
        return Part.makeLine(na_punkt(*s.a), na_punkt(*s.b))
    if s.jest_okregiem():
        return Part.Arc(*(na_punkt(*s.punkt(t)) for t in (0, 0.5, 1))).toShape()
    return _luk_elipsy(s, na_punkt)


def _luk_elipsy(s, na_punkt):
    srodek = na_punkt(*s.srodek)
    konce = [na_punkt(s.srodek[0] + w[0], s.srodek[1] + w[1]) for w in (s.a, s.b)]
    a, b, k0, k1 = konce[0] - srodek, konce[1] - srodek, s.k0, s.k1
    if a.Length < b.Length:
        # Open CASCADE wymaga, by pierwsza półoś była dłuższa: P = b·cos(k−90°) − a·sin(k−90°).
        a, b, k0, k1 = b, a * -1, k0 - math.pi / 2, k1 - math.pi / 2
    if k1 < k0:
        b, k0, k1 = b * -1, -k0, -k1
    elipsa = Part.Ellipse(srodek + a, srodek + b, srodek)
    return elipsa.toShape(k0, k1)


def przesunieta(bryla, wektor):
    """Przesuwa samą geometrię. `translated` zmienia tylko położenie kształtu,
    a obiekt FreeCAD przy przypisaniu zastępuje je własnym Placement."""
    if wektor.Length < 1e-9:
        return bryla
    m = App.Matrix()
    m.move(wektor)
    kopia = bryla.copy()
    kopia.transformShape(m, True)
    return kopia


# --- Pierścienie -------------------------------------------------------------

def pierscien(przekroj_ustawiony):
    """Obrót przekroju (promień, wysokość) wokół osi Z."""
    if przekroj_ustawiony.zakres()[0] < -1e-7:
        raise BladGeometrii(T("Przekrój zachodzi za oś pierścienia. Zwiększ średnicę albo zmniejsz przekrój."))
    druty = [drut(k, lambda u, v: V(u, 0, v)) for k in przekroj_ustawiony.kontury()]
    bryla = _obrot(druty[0])
    for komora in druty[1:]:
        bryla = bryla.cut(_obrot(komora))
    return sprawdzona(bryla)


def _obrot(d):
    bryla = Part.Face(d).revolve(V(), OS_Z, 360)
    return bryla if bryla.Volume > 0 else bryla.reversed()


# --- Prowadzenie po ścieżce --------------------------------------------------

def wzdluz_sciezki(przekroj, sciezka, kierunek=W_GORE):
    """Prowadzi przekrój po ścieżce leżącej w płaszczyźnie XY.

    Stały wektor binormalny (oś Z) trzyma przekrój pionowo na łukach
    i narożach; zwykłe prowadzenie Freneta skręcałoby go na przegięciach.
    """
    if not sciezka.isClosed():
        return _wzdluz_odcinka(ustaw_przekroj(przekroj, kierunek), sciezka)
    okrag = _jeden_okrag(sciezka)
    if okrag:
        bryla = pierscien(ustaw_przekroj(przekroj, kierunek, okrag.Radius))
        return przesunieta(bryla, V(okrag.Center.x, okrag.Center.y, 0))
    ustawiony = ustaw_przekroj(przekroj, kierunek)
    _sprawdz_luki(sciezka, ustawiony)
    druty = [_drut_na_sciezce(k, sciezka) for k in ustawiony.kontury()]
    bryla = _prowadz(sciezka, druty[0])
    for komora in druty[1:]:
        bryla = bryla.cut(_prowadz(sciezka, komora))
    return sprawdzona(bryla)


def _wzdluz_odcinka(ustawiony, sciezka):
    """Prosty odcinek to wyciągnięta ściana; prowadzenie nie jest potrzebne."""
    if len(sciezka.Edges) != 1 or not isinstance(sciezka.Edges[0].Curve, (Part.Line, Part.LineSegment)):
        raise BladGeometrii(T("Otwarta ścieżka musi być jednym prostym odcinkiem."))
    druty = [_drut_na_sciezce(k, sciezka) for k in ustawiony.kontury()]
    p, q = (w.Point for w in sciezka.OrderedVertexes)
    return sprawdzona(Part.Face(druty, "Part::FaceMakerBullseye").extrude(q - p))


def _jeden_okrag(sciezka):
    krzywe = [k.Curve for k in sciezka.Edges]
    if not all(isinstance(k, Part.Circle) for k in krzywe):
        return None
    c = krzywe[0]
    wspolny = all(abs(k.Radius - c.Radius) < 1e-6 and k.Center.distanceToPoint(c.Center) < 1e-6 for k in krzywe)
    return c if wspolny and sciezka.isClosed() else None


def normalna_zewnetrzna(sciezka, krawedz, t):
    """Kierunek „na zewnątrz” obszaru otoczonego ścieżką."""
    styczna = krawedz.tangentAt(t)
    n = V(styczna.y, -styczna.x, 0).normalize()
    if not sciezka.isClosed():
        return n
    p = krawedz.valueAt(t)
    return n * -1 if Part.Face(sciezka).isInside(p + n * 1e-3, 1e-6, True) else n


def _drut_na_sciezce(kontur, sciezka):
    krawedz = sciezka.OrderedEdges[0]
    # Start w środku krawędzi, nie w narożu: w narożu styczna jest niejednoznaczna.
    t = krawedz.FirstParameter
    p = sciezka.OrderedVertexes[0].Point
    t = min((krawedz.FirstParameter, krawedz.LastParameter), key=lambda x: krawedz.valueAt(x).distanceToPoint(p))
    n = normalna_zewnetrzna(sciezka, krawedz, t)
    return drut(kontur, lambda u, v: p + n * u + OS_Z * v)


def _prowadz(sciezka, d):
    budowa = Part.BRepOffsetAPI.MakePipeShell(sciezka)
    budowa.setBiNormalMode(OS_Z)
    budowa.add(d)
    if not budowa.isReady():
        raise BladGeometrii(T("Nie da się poprowadzić przekroju po tej ścieżce."))
    budowa.build()
    budowa.makeSolid()
    bryla = budowa.shape()
    return bryla if bryla.Volume > 0 else bryla.reversed()


def _sprawdz_luki(sciezka, ustawiony):
    """Zbyt ciasny łuk składa uszczelkę samą na siebie."""
    u0, u1, *_ = ustawiony.zakres()
    for k in sciezka.Edges:
        promien = _najmniejszy_promien(k)
        if promien is None:
            continue
        srodkowy = 0.5 * (k.FirstParameter + k.LastParameter)
        do_srodka = k.centerOfCurvatureAt(srodkowy) - k.valueAt(srodkowy)
        wewnatrz = do_srodka.dot(normalna_zewnetrzna(sciezka, k, srodkowy)) < 0
        potrzebny = -u0 if wewnatrz else u1
        if promien < potrzebny + 0.05:
            raise BladGeometrii(T("Naroże ma promień {0} mm, a ten przekrój potrzebuje więcej niż {1} mm. Zwiększ promień naroży albo zwęź przekrój.").format(
                liczba(promien, 1), liczba(potrzebny, 1)))


def _najmniejszy_promien(krawedz):
    if isinstance(krawedz.Curve, (Part.Line, Part.LineSegment)):
        return None
    n, a, b = 24, krawedz.FirstParameter, krawedz.LastParameter
    krzywizny = [abs(krawedz.curvatureAt(a + (b - a) * i / n)) for i in range(n + 1)]
    return 1 / max(krzywizny) if max(krzywizny) > 1e-9 else None


# --- Kontrola i operacje dodatkowe -------------------------------------------

def sprawdzona(bryla):
    """Oddaje tylko jedną, zamkniętą i poprawną bryłę."""
    if bryla.isNull():
        raise BladGeometrii(T("Open CASCADE nie zbudował bryły dla tych wymiarów."))
    if len(bryla.Solids) != 1:
        raise BladGeometrii(T("Z tych wymiarów powstaje więcej niż jedna bryła albo żadna. Zmień wymiary."))
    bryla = bryla.Solids[0]
    if not bryla.isValid() or not bryla.isClosed() or bryla.Volume <= 0:
        raise BladGeometrii(T("Powstała bryła jest niepoprawna. Zmień promienie, naroża albo grubości."))
    return bryla


def odpowietrzenia(bryla, przekroj, sciezka, liczba, srednica):
    """Pionowe otworki z komór do podstawy, równo rozłożone po obwodzie.

    Zamknięta komora działa jak poduszka powietrzna: po ściśnięciu
    twardnieje, a przy zmianie temperatury odpycha pokrywę.
    """
    if liczba < 1 or srednica <= 0 or not przekroj.komory:
        return bryla
    narzedzia = []
    for komora in przekroj.komory:
        u0, u1, v0, v1 = komora.zakres()
        for p, n in punkty_na_sciezce(sciezka, liczba):
            srodek = p + n * ((u0 + u1) / 2)
            narzedzia.append(Part.makeCylinder(srednica / 2, v0 + (v1 - v0) / 2 + 1, srodek - OS_Z, OS_Z))
    return sprawdzona(bryla.cut(narzedzia))


def punkty_na_sciezce(sciezka, liczba):
    """Punkty co równą długość wraz z normalną zewnętrzną."""
    wynik = []
    krok = sciezka.Length / liczba
    for i in range(liczba):
        krawedz, reszta = _krawedz_na_dlugosci(sciezka, (i + 0.5) * krok)
        t = krawedz.getParameterByLength(reszta)
        p = krawedz.valueAt(t)
        wynik.append((V(p.x, p.y, 0), normalna_zewnetrzna(sciezka, krawedz, t)))
    return wynik


def _krawedz_na_dlugosci(sciezka, odleglosc):
    for krawedz in sciezka.OrderedEdges:
        if odleglosc <= krawedz.Length:
            return krawedz, odleglosc
        odleglosc -= krawedz.Length
    return sciezka.OrderedEdges[-1], sciezka.OrderedEdges[-1].Length


def okrag(srednica):
    return Part.Wire(Part.makeCircle(srednica / 2))
