"""Gwinty otworów po dławikach i przyłączach: wymiary i zarys rowka między zwojami.

Moduł nie zna FreeCAD. Rowek w korku wycina `bryly_korka`.
"""

import math
from dataclasses import dataclass

from .jezyk import T
from .kontur import BladGeometrii
from .uwagi import liczba

CAL = 25.4
INNY = "inny (wpisz niżej)"
GLEBOKOSC_M, GLEBOKOSC_G = 0.61343, 0.640327    # części skoku: ISO 68-1 do dna zwoju śruby i ISO 228-1


@dataclass(frozen=True)
class Gwint:
    """Gwint zewnętrzny. Zarys to trapez: łuków o promieniu 0,15 mm drukarka i tak nie odda."""
    nazwa: str
    srednica: float     # na grzbietach zwojów
    rdzen: float        # na dnie rowków
    skok: float
    kat: float          # między bokami zwoju

    @property
    def glebokosc(self):
        return (self.srednica - self.rdzen) / 2

    def polowa_rowka(self, promien, luz=0.0):
        """Połowa szerokości rowka wzdłuż osi. W połowie głębokości rowek i zwój są równe.

        `luz` jest na średnicy i zmniejsza cały zarys, więc boki zwojów też się odsuwają.
        """
        return self.skok / 4 + (promien - self._sredni(luz)) * math.tan(math.radians(self.kat / 2))

    def promien(self, od_srodka, luz=0.0):
        """Promień korka w tej odległości od środka rowka, mierzonej wzdłuż osi."""
        na_boku = self._sredni(luz) + (od_srodka - self.skok / 4) / math.tan(math.radians(self.kat / 2))
        return min(max(na_boku, (self.rdzen - luz) / 2), (self.srednica - luz) / 2)

    def _sredni(self, luz):
        return (self.srednica + self.rdzen) / 4 - luz / 2


def _metryczny(nazwa, srednica, skok=1.5):
    return Gwint(nazwa, srednica, srednica - 2 * GLEBOKOSC_M * skok, skok, 60.0)


def _pg(nazwa, srednica, zwojow_na_cal, rdzen):
    return Gwint(nazwa, srednica, rdzen, CAL / zwojow_na_cal, 80.0)


def _rurowy(nazwa, srednica, zwojow_na_cal):
    skok = CAL / zwojow_na_cal
    return Gwint(nazwa, srednica, srednica - 2 * GLEBOKOSC_G * skok, skok, 55.0)


GWINTY = {g.nazwa: g for g in (
    # DIN 40430
    _pg("PG7", 12.5, 20, 11.28), _pg("PG9", 15.2, 18, 13.86), _pg("PG11", 18.6, 18, 17.26), _pg("PG13,5", 20.4, 18, 19.06),
    _pg("PG16", 22.5, 18, 21.16), _pg("PG21", 28.3, 16, 26.78), _pg("PG29", 37.0, 16, 35.48),
    # EN 60423
    _metryczny("M12×1,5", 12.0), _metryczny("M16×1,5", 16.0), _metryczny("M20×1,5", 20.0), _metryczny("M25×1,5", 25.0),
    _metryczny("M32×1,5", 32.0),
    # ISO 228-1
    _rurowy("G 3/8", 16.662, 19), _rurowy("G 1/2", 20.955, 14), _rurowy("G 3/4", 26.441, 14))}


def znajdz(nazwa, srednica, skok):
    """Gwint z listy albo metryczny o podanej średnicy i skoku."""
    if nazwa in GWINTY:
        return GWINTY[nazwa]
    if skok > srednica / 6:
        raise BladGeometrii(T("Skok jest za duży na tę średnicę gwintu. Zmierz dziesięć zwojów i podziel przez dziesięć."))
    return _metryczny(f"M{liczba(srednica)}×{liczba(skok, 3)}", srednica, skok)
