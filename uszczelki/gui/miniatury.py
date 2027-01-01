"""Rysunki przy pozycjach list: przekrój każdego rodzaju uszczelki i każdego przypadku doboru.

Powstają z tych samych funkcji co podgląd w panelu, więc pokazują prawdziwy kształt, a nie symbol.
"""

from functools import lru_cache

from PySide import QtCore, QtGui, QtSvg

from .. import dobor, dokumentacja, plaskie, rysunek, specjalne
from ..kontur import BladGeometrii
from ..parametry import wartosci
from ..uklad import Z_MODELU
from .stan import Stan

ROZMIAR = (128, 96)
DOKLADNOSC_OBRYSU = 0.1      # mm; w miniaturze 128 px drobniejszego podziału łuku nie widać


def _mapa(svg):
    rysownik = QtSvg.QSvgRenderer(QtCore.QByteArray(svg.encode("utf-8")))
    mapa = QtGui.QPixmap(*ROZMIAR)
    mapa.fill(QtGui.QColor(rysunek.JASNY["tlo"]))
    malarz = QtGui.QPainter(mapa)
    rysownik.render(malarz)
    malarz.end()
    return mapa


def _rysunek(stan):
    """SVG samego kształtu, bez wymiarów: w miniaturze byłyby nieczytelne."""
    projekt = stan.projekt()
    if projekt:
        plotno = rysunek.Plotno(*ROZMIAR, rysunek.JASNY, marginesy=(10, 10, 10, 10))
        plotno.przekroj(projekt.przekroj, rysunek.JASNY["material"], rysunek.JASNY["linia"])
        return plotno.svg()
    if stan.rodzina == "specjalna":
        return dokumentacja.przekroj_specjalnej(stan.kod, wartosci(stan.wszystkie(), stan.dane), rysunek.JASNY)
    return _z_gory(wartosci(stan.wszystkie(), stan.dane))


def _z_gory(w):
    """Uszczelka płaska widziana z góry, z oknem i otworami. Jej przekrój to sam prostokąt i nic by nie mówił."""
    if w.ksztalt_obrysu == Z_MODELU:
        return None      # obrys bierze się ze wskazanej ściany, więc przed wyborem nie ma czego rysować
    bryla, _ = plaskie.zbuduj(w)
    # Po normalnej i środku ciężkości, a nie po gabarycie: gabaryt ściany z krawędzią B-sklejaną wychodzi o setne milimetra za gruby.
    poziome = [s for s in bryla.Faces if s.Surface.TypeId == "Part::GeomPlane" and abs(s.Surface.Axis.z) > 0.999]
    spod = min(s.CenterOfMass.z for s in poziome)
    obrysy = [[(p.x, p.y) for p in drut.discretize(Deflection=DOKLADNOSC_OBRYSU)]
              for sciana in poziome if sciana.CenterOfMass.z - spod < 1e-3 for drut in sciana.Wires]
    plotno = rysunek.Plotno(*ROZMIAR, rysunek.JASNY, marginesy=(10, 10, 10, 10))
    plotno.ksztalt(obrysy, rysunek.JASNY["material"], rysunek.JASNY["linia"])
    return plotno.svg()


def _narysuj(przygotuj):
    stan = Stan()
    try:
        przygotuj(stan)
        svg = _rysunek(stan)
    except (BladGeometrii, ValueError, KeyError, ArithmeticError):
        return None      # pozycja bez rysunku zostaje na liście z samą nazwą
    return _mapa(svg) if svg else None


@lru_cache(maxsize=None)
def rodzaju(kod):
    return _narysuj(lambda stan: stan.zmien_rodzaj(kod))


@lru_cache(maxsize=None)
def przypadku(kod):
    return _narysuj(lambda stan: stan.przyjmij_dobor(dobor.dobierz(kod)))


def rodzajow(kody):
    """{kod: rysunek} dla tych rodzajów, które mają przekrój."""
    return {kod: mapa for kod in kody if (mapa := rodzaju(kod)) is not None}


def przypadkow():
    return {kod: mapa for kod in dobor.PRZYPADKI if (mapa := przypadku(kod)) is not None}


__all__ = ["przypadkow", "rodzajow"]
