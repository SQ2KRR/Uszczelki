"""Zestawy próbek, przyrządy i zapis wyników w profilu materiału."""

import os

import FreeCAD as App
from PySide import QtCore, QtWidgets

from .. import bambu, materialy, probki, wydruk
from ..kontur import BladGeometrii
from ..parametry import wartosci
from ..projekt import PARAMETRY_DRUKU, Projekt
from ..uwagi import liczba
from . import styl
from .kontrolki import Lista, etykieta, przycisk, rzad

BLEDY = (BladGeometrii, bambu.BrakProfili, materialy.BladProfilu, ValueError, OSError)


class OknoProbek(QtWidgets.QDialog):
    def __init__(self, rodzic):
        super().__init__(rodzic, objectName="UszczelkiOkno")
        self.setWindowTitle("Próbki technologiczne")
        self.setStyleSheet(styl.arkusz(styl.kolory()))
        self.resize(640, 640)
        zakladki = QtWidgets.QTabWidget()
        zakladki.addTab(self._zakladka_zestawow(), "Zestawy próbek")
        zakladki.addTab(self._zakladka_wynikow(), "Zapis wyników")
        self.komunikat = etykieta("", "uwaga")
        uklad = QtWidgets.QVBoxLayout(self)
        uklad.addWidget(zakladki, 1)
        uklad.addWidget(self.komunikat)
        uklad.addWidget(przycisk("Zamknij", "Zamyka okno.", self.accept))

    # --- Zestawy ---

    def _zakladka_zestawow(self):
        self.lista = QtWidgets.QListWidget()
        for nazwa, _, wskazowka in probki.ZESTAWY:
            self._pozycja(nazwa, wskazowka)
        self._pozycja("Przyrząd do próby zgniotu", "Dwie płytki i tuleje ustalające zgniot 10–30%. Drukuj z twardego materiału.")
        self._pozycja("Kubek do próby szczelności", "Tylko woda bez ciśnienia. Nie podłączaj sprężonego powietrza ani pompy.")
        self.lista.currentRowChanged.connect(lambda i: self.opis.setText(self.lista.item(i).toolTip()) if i >= 0 else None)
        self.opis = etykieta("Zaznacz jeden albo kilka zestawów.")
        self.material = Lista([m["nazwa"] for m in materialy.wszystkie()])
        self.material.setCurrentText("Bambu TPU 95A HF")
        self.material.setToolTip("<p>Materiał, z którego będą próbki. Trafia do karty próbek i ustawień druku.</p>")
        self.dysza = Lista(next(p for p in PARAMETRY_DRUKU if p.nazwa == "dysza").opcje)
        self.dysza.setToolTip("<p>Średnica dyszy w milimetrach. Grubości ścianek i warg są jej wielokrotnością.</p>")
        ramka = QtWidgets.QWidget(objectName="UszczelkiTresc")
        uklad = QtWidgets.QVBoxLayout(ramka)
        uklad.addWidget(self.lista, 1)
        uklad.addWidget(self.opis)
        uklad.addWidget(rzad(QtWidgets.QLabel("Materiał"), self.material, QtWidgets.QLabel("Dysza"), self.dysza))
        uklad.addWidget(rzad(przycisk("Wstaw do dokumentu", "Tworzy próbki jako bryły w dokumencie, każda z opisem parametrów.", self._wstaw),
                             przycisk("Zapisz 3MF i kartę…", "Osobny plik 3MF na każdy zestaw oraz karta CSV z parametrami i miejscem na wyniki. "
                                      "Jeżeli jest Bambu Studio z drukarką X2D, plik zawiera też ustawienia druku.", self._zapisz, True)))
        return ramka

    def _pozycja(self, nazwa, wskazowka):
        pozycja = QtWidgets.QListWidgetItem(nazwa)
        pozycja.setFlags(pozycja.flags() | QtCore.Qt.ItemFlag.ItemIsUserCheckable)
        pozycja.setCheckState(QtCore.Qt.CheckState.Unchecked)
        pozycja.setToolTip(wskazowka)
        self.lista.addItem(pozycja)

    def _druk(self):
        return Projekt("o_ring", vars(wartosci(PARAMETRY_DRUKU, {"dysza": self.dysza.currentText(), "warstwa": 0.0}))).druk

    def _wybrane(self):
        """[(nazwa, [Probka])] zaznaczonych pozycji."""
        druk, generatory = self._druk(), [f for _, f, _ in probki.ZESTAWY]
        generatory += [lambda _d: probki.przyrzad_zgniotu(), lambda _d: probki.przyrzad_szczelnosci()]
        numery = [i for i in range(self.lista.count()) if self.lista.item(i).checkState() == QtCore.Qt.CheckState.Checked]
        if not numery:
            raise BladGeometrii("Zaznacz co najmniej jeden zestaw.")
        return [(self.lista.item(i).text(), generatory[i](druk)) for i in numery]

    def _wykonaj(self, dzialanie):
        QtWidgets.QApplication.setOverrideCursor(QtCore.Qt.CursorShape.WaitCursor)
        try:
            self.komunikat.setText(dzialanie())
        except BLEDY as blad:
            self.komunikat.setText(f"■ {blad}")
        finally:
            QtWidgets.QApplication.restoreOverrideCursor()

    def _wstaw(self):
        def dzialanie():
            zestawy = self._wybrane()
            dok = App.ActiveDocument or App.newDocument("Probki")
            dok.openTransaction("Uszczelki: próbki")
            y = 0.0
            for nazwa, lista in zestawy:
                y = wydruk.wstaw_zestaw(dok, nazwa, lista, y)
            dok.recompute()
            dok.commitTransaction()
            return f"● Wstawiono próbek: {sum(len(z) for _, z in zestawy)}."
        self._wykonaj(dzialanie)

    def _zapisz(self):
        katalog = QtWidgets.QFileDialog.getExistingDirectory(self, "Folder na próbki", os.path.expanduser("~"))
        if katalog:
            self._wykonaj(lambda: "\n".join(["● Zapisano:", *(wydruk.zapisz_zestaw(katalog, nazwa, lista, self.material.currentText(), self._druk())
                                                             for nazwa, lista in self._wybrane())]))

    # --- Wyniki ---

    def _zakladka_wynikow(self):
        self.material_wyniku = Lista([m["nazwa"] for m in materialy.wszystkie()])
        self.material_wyniku.setToolTip("<p>Profil, do którego trafi wynik.</p>")
        self.identyfikator = QtWidgets.QLineEdit()
        self.identyfikator.setPlaceholderText("np. C3")
        self.identyfikator.setToolTip("<p>Znak z chorągiewki próbki.</p>")
        self.wielkosc = Lista(["Skurcz w poziomie", "Skurcz w pionie", "Trwałe odkształcenie po zgniocie", "Siła docisku", "Szczelność",
                               "Najcieńsza udana warga", "Inna wielkość"])
        self.wielkosc.setToolTip("<p>Skurcz trafia do pola profilu i od razu jest używany do kompensacji.</p>")
        self.pomiary = [_pole(o) for o in ("Wymiar modelu lub wysokość początkowa [mm]", "Wymiar zmierzony albo wartość", "Wysokość ściśnięta [mm]")]
        self.obserwacje = QtWidgets.QPlainTextEdit()
        self.obserwacje.setToolTip("<p>Warunki próby i obserwacje, np. czas, temperatura, miejsce przecieku.</p>")
        ramka = QtWidgets.QWidget(objectName="UszczelkiTresc")
        uklad = QtWidgets.QFormLayout(ramka)
        uklad.addRow("Materiał", self.material_wyniku)
        uklad.addRow("Identyfikator próbki", self.identyfikator)
        uklad.addRow("Wielkość", self.wielkosc)
        for pole in self.pomiary:
            uklad.addRow(pole.toolTip().replace("<p>", "").replace("</p>", ""), pole)
        uklad.addRow("Obserwacje", self.obserwacje)
        uklad.addRow(przycisk("Zapisz wynik w profilu", "Dopisuje wynik do profilu materiału. Profil wbudowany jest wtedy kopiowany do własnych.",
                              self._zapisz_wynik, True))
        return ramka

    def _zapisz_wynik(self):
        def dzialanie():
            wartosci_pola = [float(p.text().replace(",", ".")) if p.text().strip() else None for p in self.pomiary]
            nazwa, wynik = self.wielkosc.currentText(), oblicz_wynik(self.wielkosc.currentText(), *wartosci_pola)
            material = self.material_wyniku.currentText()
            profil = materialy.dodaj_wynik(material, self.identyfikator.text().strip(), wynik, self.obserwacje.toPlainText().strip())
            klucz = {"Skurcz w poziomie": "skurcz_xy", "Skurcz w pionie": "skurcz_z"}.get(nazwa)
            if klucz:
                profil[klucz] = round(wynik["skurcz [%]"], 3)
                materialy.zapisz(profil)
            return f"● Zapisano w profilu „{material}”: " + ", ".join(f"{k} = {liczba(v, 3)}" for k, v in wynik.items() if v is not None)
        self._wykonaj(dzialanie)


def _pole(opis):
    pole = QtWidgets.QLineEdit()
    pole.setToolTip(f"<p>{opis}</p>")
    return pole


def oblicz_wynik(wielkosc, pierwszy, drugi, trzeci):
    """Zamienia pomiary na wynik zapisywany w profilu."""
    if drugi is None:
        raise ValueError("Podaj wynik pomiaru.")
    if wielkosc.startswith("Skurcz"):
        if pierwszy is None:
            raise ValueError("Do skurczu potrzebny jest wymiar modelu i wymiar zmierzony.")
        return {"model [mm]": pierwszy, "pomiar [mm]": drugi, "skurcz [%]": probki.skurcz_z_pomiaru(pierwszy, drugi)}
    if wielkosc.startswith("Trwałe"):
        if pierwszy is None or trzeci is None:
            raise ValueError("Podaj wysokość początkową, po próbie i ściśniętą.")
        return {"przed [mm]": pierwszy, "po [mm]": drugi, "ściśnięta [mm]": trzeci,
                "odkształcenie trwałe [%]": probki.odksztalcenie_trwale(pierwszy, trzeci, drugi)}
    return {wielkosc: drugi}
