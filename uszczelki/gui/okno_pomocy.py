"""Instrukcja w oknie programu.

Osobna przeglądarka plików Markdown nie zawsze jest pod ręką (Flatpak,
Windows), a Qt umie taki plik pokazać razem z obrazami.
"""

import os

from PySide import QtCore, QtWidgets

from ..jezyk import T, jezyk
from ..sciezki import KATALOG_DODATKU
from . import styl
from .kontrolki import etykieta, przycisk, rzad

DOKUMENTACJA = os.path.join(KATALOG_DODATKU, "dokumentacja")
DZIALY = (("Instrukcja", "INSTRUKCJA.md"), ("Przyssawki", "PRZYSSAWKI.md"), ("Druk z TPU", "DRUK_TPU.md"),
          ("Biblioteka przekrojów", "BIBLIOTEKA_PRZEKROJOW.md"), ("Wzory", "WZORY.md"), ("Źródła", "ZRODLA.md"))


class OknoPomocy(QtWidgets.QDialog):
    def __init__(self, rodzic):
        super().__init__(rodzic, objectName="UszczelkiOkno")
        self.setWindowTitle(T("Uszczelki – instrukcja"))
        self.setStyleSheet(styl.arkusz(styl.kolory()))
        self.resize(860, 760)
        self.tresc = QtWidgets.QTextBrowser()
        self.tresc.setOpenExternalLinks(True)
        self.tresc.setSearchPaths([DOKUMENTACJA])
        przyciski = [przycisk(T(nazwa), T("Pokazuje dział „{0}”.").format(T(nazwa)), lambda p=plik: self.pokaz(p)) for nazwa, plik in DZIALY]
        uklad = QtWidgets.QVBoxLayout(self)
        uklad.addWidget(rzad(*przyciski))
        if jezyk() != "pl":
            uklad.addWidget(etykieta(T("Instrukcja jest tylko po polsku.")))
        uklad.addWidget(self.tresc, 1)
        uklad.addWidget(przycisk(T("Zamknij"), T("Zamyka okno."), self.accept))
        self.pokaz(DZIALY[0][1])

    def pokaz(self, plik):
        self.tresc.setSource(QtCore.QUrl.fromLocalFile(os.path.join(DOKUMENTACJA, plik)))
