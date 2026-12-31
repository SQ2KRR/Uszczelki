"""Rejestracja środowiska pracy Uszczelki."""

import FreeCADGui as Gui


class UszczelkiWorkbench(Gui.Workbench):
    MenuText = "Uszczelki"

    def __init__(self):
        # FreeCAD wykonuje ten plik wewnątrz funkcji, więc klasa nie widzi importów z góry pliku.
        from uszczelki.jezyk import T, nazwa_z_dopiskiem
        from uszczelki.sciezki import ikona
        self.__class__.MenuText = nazwa_z_dopiskiem(self.MenuText)
        self.__class__.Icon = ikona("uszczelki")
        self.__class__.ToolTip = T("Uszczelki, rowki i próbki do druku 3D z materiałów elastycznych")

    def Initialize(self):
        from uszczelki.gui.polecenia import zarejestruj
        from uszczelki.jezyk import dodaj_menu_jezyka
        polecenia = zarejestruj()
        self.appendToolbar("Uszczelki", polecenia)
        self.appendMenu(self.MenuText, polecenia)
        dodaj_menu_jezyka(self, self.MenuText)

    def Activated(self):
        from uszczelki.gui.panel import pokaz_panel
        pokaz_panel()

    def Deactivated(self):
        from uszczelki.gui.panel import ukryj_panel
        ukryj_panel()

    def GetClassName(self):
        return "Gui::PythonWorkbench"


Gui.addWorkbench(UszczelkiWorkbench())
