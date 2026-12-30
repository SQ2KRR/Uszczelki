"""Polecenia paska i menu."""

import FreeCADGui as Gui

from ..jezyk import T
from ..sciezki import ikona


class _Polecenie:
    def __init__(self, tekst, podpowiedz, znak, dzialanie):
        self.teksty = (tekst, podpowiedz)
        self._zasoby = {"MenuText": T(tekst), "ToolTip": T(podpowiedz), "Pixmap": ikona(znak)}
        self._dzialanie = dzialanie

    def GetResources(self):
        return self._zasoby

    def IsActive(self):
        return True

    def Activated(self, _numer=0):
        self._dzialanie()


def _panel():
    from .panel import pokaz_panel
    pokaz_panel()


def _probki():
    from .okno_probek import OknoProbek
    OknoProbek(Gui.getMainWindow()).exec()


def _materialy():
    from .okno_materialow import OknoMaterialow
    OknoMaterialow(Gui.getMainWindow()).exec()


POLECENIA = {
    "Uszczelki_Panel": _Polecenie("Panel uszczelek", "Otwiera panel projektowania uszczelek i rowków.", "uszczelka", _panel),
    "Uszczelki_Probki": _Polecenie("Próbki technologiczne", "Zestawy próbek z identyfikatorami, przyrządy do prób i zapis wyników.", "probki", _probki),
    "Uszczelki_Materialy": _Polecenie("Biblioteka materiałów", "Profile filamentów elastycznych: edycja, kopie, eksport i import.", "materialy", _materialy),
}


def zarejestruj():
    for nazwa, polecenie in POLECENIA.items():
        Gui.addCommand(nazwa, polecenie)
    return list(POLECENIA)
