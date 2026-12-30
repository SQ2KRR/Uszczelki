"""Odczyt konturów, otworów, wałków i rowków z istniejącego modelu.

Wynik jest w układzie lokalnym: XY to płaszczyzna styku, Z patrzy od
materiału na zewnątrz. Położenie w modelu niesie osobno `umiejscowienie`,
dzięki czemu uszczelka zawsze budowana jest tak samo.
"""

import math
from dataclasses import dataclass, field

import FreeCAD as App
import Part

from .jezyk import T
from .kontur import BladGeometrii
from .kontury import odsun, uporzadkuj

V = App.Vector
SRUBA_MAKS = 13.0  # mm; większy okrągły otwór traktujemy jako okno, nie otwór śruby


@dataclass
class ObrysZModelu:
    umiejscowienie: object
    zewnetrzny: object                              # Part.Wire w XY
    otwory: list = field(default_factory=list)      # [(x, y, średnica)]
    okna: list = field(default_factory=list)        # [Part.Wire]


@dataclass
class Walec:
    srednica: float
    otwor: bool
    dlugosc: float
    umiejscowienie: object   # środek długości, Z wzdłuż osi


@dataclass
class Rowek:
    glebokosc: float
    szerokosc: float
    obrys: object = None     # ObrysZModelu linii środkowej (rowek czołowy)
    walec: object = None     # Walec dna (rowek promieniowy)


def rozpoznaj(ksztalt, podelementy, odwroc=False):
    """Z zaznaczenia robi ObrysZModelu albo Walec."""
    elementy = [ksztalt.getElement(n) for n in podelementy if n]
    sciany = [e for e in elementy if isinstance(e, Part.Face)]
    if len(sciany) == 1:
        return _z_powierzchni(sciany[0], odwroc)
    krawedzie = [e for e in elementy if isinstance(e, Part.Edge)]
    if krawedzie:
        return _z_krawedzi(ksztalt, krawedzie, odwroc)
    if not elementy:
        return _z_calego_ksztaltu(ksztalt, odwroc)
    raise BladGeometrii(T("Zaznacz jedną ścianę, zamknięty ciąg krawędzi albo szkic."))


def _z_powierzchni(sciana, odwroc):
    if isinstance(sciana.Surface, Part.Cylinder):
        return _walec(sciana, odwroc)
    # Po skalowaniu i imporcie płaska ściana bywa zapisana jako powierzchnia
    # B-sklejana, więc pytamy o kształt, a nie o typ.
    if not isinstance(sciana.Surface, Part.Plane) and sciana.findPlane() is None:
        raise BladGeometrii(T("Ta ściana nie jest płaska ani walcowa. Uszczelkę można oprzeć tylko na takich."))
    uklad = _uklad(sciana.OuterWire, _normalna(sciana), odwroc)
    wewnetrzne = [w for w in sciana.Wires if not w.isSame(sciana.OuterWire)]
    return _obrys(uklad, sciana.OuterWire, wewnetrzne)


def _normalna(sciana):
    """Normalna wychodząca z materiału; uwzględnia odwróconą orientację ściany."""
    u0, u1, v0, v1 = sciana.ParameterRange
    return sciana.normalAt((u0 + u1) / 2, (v0 + v1) / 2)


def _z_krawedzi(ksztalt, krawedzie, odwroc):
    if len(krawedzie) == 1 and not krawedzie[0].isClosed():
        return _obrys_z_drutow([_drut_z_krawedzia(ksztalt, krawedzie[0])], odwroc)
    grupy = Part.sortEdges(krawedzie)
    if len(grupy) != 1:
        raise BladGeometrii(T("Zaznaczone krawędzie nie tworzą jednego konturu."))
    drut = Part.Wire(grupy[0])
    if not drut.isClosed():
        raise BladGeometrii(T("Zaznaczone krawędzie nie tworzą zamkniętego konturu."))
    return _obrys_z_drutow([drut], odwroc)


def _drut_z_krawedzia(ksztalt, krawedz):
    """Największy płaski kontur ze wskazaną krawędzią: krawędź pokrywy należy
    też do wąskiej ścianki bocznej, a nie o nią chodzi."""
    pasujace = [d for s in ksztalt.Faces if isinstance(s.Surface, Part.Plane) for d in s.Wires
                if any(k.isSame(krawedz) for k in d.Edges)]
    if not pasujace:
        raise BladGeometrii(T("Ta krawędź nie należy do płaskiego, zamkniętego konturu."))
    return max(pasujace, key=lambda d: d.BoundBox.DiagonalLength * d.Length)


def _z_calego_ksztaltu(ksztalt, odwroc):
    """Szkic albo obiekt złożony z samych krawędzi."""
    if ksztalt.Faces:
        raise BladGeometrii(T("Wskaż konkretną ścianę albo krawędź obiektu."))
    druty = [uporzadkuj(Part.Wire(g)) for g in Part.sortEdges(ksztalt.Edges)] if ksztalt.Edges else []
    if not druty:
        raise BladGeometrii(T("Szkic nie zawiera zamkniętego konturu."))
    return _obrys_z_drutow(druty, odwroc)


def _obrys_z_drutow(druty, odwroc):
    druty = sorted(druty, key=lambda d: d.BoundBox.DiagonalLength, reverse=True)
    plaszczyzna = druty[0].findPlane()
    if plaszczyzna is None:
        raise BladGeometrii(T("Kontur nie leży w jednej płaszczyźnie."))
    normalna = plaszczyzna.Axis
    # Dla szkiców i krawędzi nie ma „strony materiału”, więc umawiamy się:
    # normalna patrzy w stronę dodatnich osi.
    if normalna.dot(V(1, 1.1, 1.2)) < 0:
        normalna = normalna * -1
    return _obrys(_uklad(druty[0], normalna, odwroc), druty[0], druty[1:])


def _uklad(drut, normalna, odwroc):
    z = normalna * (-1 if odwroc else 1)
    x = _kierunek_x(drut, z)
    m = App.Rotation(x, z.cross(x), z, "ZXY")
    lokalny = drut.copy()
    lokalny.Placement = App.Placement(V(), m).inverse().multiply(lokalny.Placement)
    srodek = lokalny.BoundBox.Center
    return App.Placement(m.multVec(srodek), m)


def _kierunek_x(drut, z):
    """Oś X wzdłuż najdłuższego prostego boku, żeby długość i szerokość
    w panelu odpowiadały bokom pokrywy także na skośnej ścianie."""
    proste = [k for k in drut.Edges if isinstance(k.Curve, (Part.Line, Part.LineSegment))]
    podpora = V(1, 0, 0) if abs(z.x) < 0.9 else V(0, 1, 0)
    if proste:
        podpora = max(proste, key=lambda k: round(k.Length, 4)).tangentAt(0)
    x = (podpora - z * podpora.dot(z)).normalize()
    return x if x.dot(V(1, 0.1, 0.01)) >= 0 else x * -1


def _obrys(uklad, zewnetrzny, wewnetrzne):
    wynik = ObrysZModelu(uklad, _lokalny(zewnetrzny, uklad))
    for drut in (_lokalny(w, uklad) for w in wewnetrzne):
        okrag = jako_okrag(drut)
        if okrag and okrag[2] <= SRUBA_MAKS:
            wynik.otwory.append(okrag)
        else:
            wynik.okna.append(drut)
    # Stała kolejność: numery pomijanych otworów nie mogą skakać po przeliczeniu.
    wynik.otwory.sort(key=lambda o: (round(o[1], 3), round(o[0], 3)))
    return wynik


def _lokalny(drut, uklad):
    kopia = drut.copy()
    kopia.Placement = uklad.inverse().multiply(kopia.Placement)
    # Resztki rzędu 1e-15 w Z psują później wykrywanie płaszczyzny XY.
    return uporzadkuj(Part.Wire([_splaszczona(k) for k in kopia.Edges]))


def _splaszczona(krawedz):
    if abs(krawedz.BoundBox.ZMin) < 1e-4 and abs(krawedz.BoundBox.ZMax) < 1e-4:
        return krawedz
    raise BladGeometrii(T("Kontur nie leży w jednej płaszczyźnie."))


def jako_okrag(drut):
    """(x, y, średnica), jeśli kontur jest jednym okręgiem."""
    krzywe = [k.Curve for k in drut.Edges]
    if not all(isinstance(k, Part.Circle) for k in krzywe):
        return None
    c = krzywe[0]
    if any(abs(k.Radius - c.Radius) > 1e-5 or k.Center.distanceToPoint(c.Center) > 1e-5 for k in krzywe):
        return None
    return c.Center.x, c.Center.y, 2 * c.Radius


def _walec(sciana, odwroc=False):
    powierzchnia = sciana.Surface
    u0, u1, v0, v1 = sciana.ParameterRange
    if u1 - u0 < math.pi - 1e-3:
        raise BladGeometrii(T("Ta ściana to tylko fragment walca, a nie wałek ani otwór."))
    p = sciana.valueAt((u0 + u1) / 2, (v0 + v1) / 2)
    na_osi = powierzchnia.Center + powierzchnia.Axis * (p - powierzchnia.Center).dot(powierzchnia.Axis)
    otwor = _normalna(sciana).dot(p - na_osi) < 0
    uklad = App.Placement(na_osi, App.Rotation(V(0, 0, 1), powierzchnia.Axis * (-1 if odwroc else 1)))
    return Walec(2 * powierzchnia.Radius, otwor, abs(v1 - v0), uklad)


# --- Istniejący rowek --------------------------------------------------------

def zmierz_rowek(ksztalt, podelement):
    """Wymiary rowka ze wskazanego dna: płaskiego pierścienia albo walca."""
    dno = ksztalt.getElement(podelement)
    if isinstance(dno.Surface, Part.Cylinder):
        walec = _walec(dno)
        return Rowek(_glebokosc_promieniowa(ksztalt, dno, walec), walec.dlugosc, walec=walec)
    if not isinstance(dno.Surface, Part.Plane) or len(dno.Wires) != 2:
        raise BladGeometrii(T("Wskaż dno rowka: płaski pas między dwiema ściankami albo walec."))
    return _rowek_czolowy(ksztalt, dno)


def _rowek_czolowy(ksztalt, dno):
    obrys = _z_powierzchni(dno, False)
    wewnetrzny = obrys.okna[0] if obrys.okna else Part.Wire(Part.makeCircle(obrys.otwory[0][2] / 2, V(*obrys.otwory[0][:2], 0)))
    szerokosc = wewnetrzny.distToShape(obrys.zewnetrzny)[0]
    os = obrys.umiejscowienie.Rotation.multVec(V(0, 0, 1))
    poziom = obrys.umiejscowienie.Base.dot(os)
    glebokosc = max((w.Point.dot(os) - poziom for s in _sasiednie(ksztalt, dno) for w in s.Vertexes), default=0.0)
    if glebokosc < 0.05:
        raise BladGeometrii(T("Wskazana ściana nie jest dnem rowka: nic nie wznosi się po jej bokach."))
    linia = ObrysZModelu(obrys.umiejscowienie, odsun(obrys.zewnetrzny, -szerokosc / 2))
    linia.umiejscowienie = App.Placement(obrys.umiejscowienie.Base + os * glebokosc, obrys.umiejscowienie.Rotation)
    return Rowek(glebokosc, szerokosc, obrys=linia)


def _sasiednie(ksztalt, sciana):
    return [s for s in ksztalt.Faces if not s.isSame(sciana)
            and any(k.isSame(m) for k in s.Edges for m in sciana.Edges)]


def _glebokosc_promieniowa(ksztalt, dno, walec):
    os = walec.umiejscowienie.Rotation.multVec(V(0, 0, 1))
    srodek = walec.umiejscowienie.Base

    def promien(p):
        d = p - srodek
        return (d - os * d.dot(os)).Length

    skrajne = [promien(w.Point) for s in _sasiednie(ksztalt, dno) for w in s.Vertexes]
    if not skrajne:
        return 0.0
    r = walec.srednica / 2
    return max(r - min(skrajne), 0.0) if walec.otwor else max(max(skrajne) - r, 0.0)


# --- Podpowiedzi ---------------------------------------------------------------

def otwory_w_pasie(obrys, zewnetrzny, wewnetrzny, pominiete=()):
    """Otwory, które przecinają materiał uszczelki, bez pominiętych numerów."""
    druty = [zewnetrzny] + ([wewnetrzny] if wewnetrzny else [])
    material = Part.Face(druty, "Part::FaceMakerBullseye")
    wynik = []
    for nr, (x, y, d) in enumerate(obrys.otwory, 1):
        kolo = Part.Face(Part.Wire(Part.makeCircle(d / 2, V(x, y, 0))))
        if nr not in pominiete and material.common(kolo).Area > 1e-6:
            wynik.append((x, y, d))
    return wynik


def numery(tekst):
    """„1; 3” → {1, 3}; przecinek i spacja też rozdzielają."""
    return {int(t) for t in tekst.replace(",", " ").replace(";", " ").split() if t.isdigit()}


def kolizje_z_otworami(droga, otwory, polowa_szerokosci, zapas=0.8):
    """Otwory, po których przejechałaby uszczelka."""
    return [(x, y, d) for x, y, d in otwory
            if droga.distToShape(Part.Vertex(x, y, 0))[0] < d / 2 + polowa_szerokosci + zapas]


def zaproponuj_odsuniecie(obrys, szerokosc_rowka, margines=1.6):
    """Najmniejsze cofnięcie, przy którym rowek omija otwory i nie wychodzi
    za krawędź. Najlepiej wewnątrz linii śrub, bo tam uszczelka chroni
    także same otwory; jeśli się nie da, na zewnątrz od nich."""
    polowa, na_zewnatrz_srub = szerokosc_rowka / 2, None
    for i in range(80):
        o = -(polowa + margines + 0.5 * i)
        try:
            droga = odsun(obrys.zewnetrzny, o)
        except BladGeometrii:
            break
        if any(droga.distToShape(okno)[0] < polowa + margines or _otacza(okno, droga) for okno in obrys.okna):
            break
        if kolizje_z_otworami(droga, obrys.otwory, polowa):
            continue
        if not any(_wewnatrz(droga, x, y) for x, y, _ in obrys.otwory):
            return o
        na_zewnatrz_srub = na_zewnatrz_srub or o
    return na_zewnatrz_srub or -(polowa + margines)


def _wewnatrz(droga, x, y):
    return Part.Face(droga).isInside(V(x, y, 0), 1e-6, True)


def _otacza(okno, droga):
    return Part.Face(okno).isInside(droga.Vertexes[0].Point, 1e-6, True)
