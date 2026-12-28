"""Rejestracja środowiska pracy Uszczelki."""

import FreeCADGui as Gui


class UszczelkiWorkbench(Gui.Workbench):
    MenuText = "Uszczelki"
    ToolTip = "Uszczelki, rowki i próbki do druku 3D z materiałów elastycznych"

    def __init__(self):
        from uszczelki.sciezki import ikona
        self.__class__.Icon = ikona("uszczelki")

    def Initialize(self):
        from uszczelki.gui.polecenia import zarejestruj
        polecenia = zarejestruj()
        self.appendToolbar("Uszczelki", polecenia)
        self.appendMenu("Uszczelki", polecenia)

    def Activated(self):
        from uszczelki.gui.panel import pokaz_panel
        pokaz_panel()

    def Deactivated(self):
        from uszczelki.gui.panel import ukryj_panel
        ukryj_panel()

    def GetClassName(self):
        return "Gui::PythonWorkbench"


Gui.addWorkbench(UszczelkiWorkbench())
