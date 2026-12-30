"""Wygląd obiektów w drzewie i w widoku 3D."""

import FreeCADGui as Gui

from ..obiekty import jest_uszczelka
from ..sciezki import ikona

_IKONY = {"rowek": "rowek", "pokaz": "rowek", "płaska": "plaska", "specjalna": "przepust", "dźwignia": "przyssawka"}
_BARWY = {"rowek": (0.95, 0.66, 0.0), "pokaz": (0.72, 0.75, 0.78), "kopia": (0.04, 0.43, 0.56), "tuleje": (0.72, 0.75, 0.78), "dźwignia": (0.85, 0.55, 0.2), "płaska": (0.16, 0.2, 0.24), "specjalna": (0.16, 0.2, 0.24)}


class Widok:
    def __init__(self, vobj):
        vobj.Proxy = self
        rodzina = getattr(vobj.Object.Proxy, "rodzina", "")
        vobj.ShapeColor = _BARWY.get(rodzina, (0.16, 0.2, 0.24))
        # Dokładniejsza siatka ekranowa: małe promienie warg wyglądały kanciasto.
        vobj.Deviation = 0.1

    def getIcon(self):
        if getattr(getattr(self, "Object", None), "Kod", "") == "przyssawka":
            return ikona("przyssawka")
        return ikona(_IKONY.get(getattr(self, "rodzina", ""), "uszczelka"))

    def attach(self, vobj):
        self.Object = vobj.Object
        self.rodzina = getattr(vobj.Object.Proxy, "rodzina", "")

    def claimChildren(self):
        return []

    def doubleClicked(self, vobj):
        from .panel import pokaz_panel
        if not jest_uszczelka(vobj.Object):
            return False
        if Gui.activeWorkbench().name() != "UszczelkiWorkbench":
            Gui.activateWorkbench("UszczelkiWorkbench")
        pokaz_panel().wczytaj_obiekt(vobj.Object)
        return True

    def dumps(self):
        return None

    def loads(self, stan):
        return None
