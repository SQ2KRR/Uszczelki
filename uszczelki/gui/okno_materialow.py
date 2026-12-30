"""Biblioteka materiałów: przeglądanie, edycja i wyniki prób."""

import os

from PySide import QtCore, QtGui, QtWidgets

from .. import materialy
from ..jezyk import T
from ..sciezki import nazwa_pliku
from ..uwagi import liczba
from . import styl
from .kontrolki import etykieta, przycisk, rzad


class OknoMaterialow(QtWidgets.QDialog):
    def __init__(self, rodzic, wybrany=None):
        super().__init__(rodzic, objectName="UszczelkiOkno")
        self.setWindowTitle(T("Biblioteka materiałów"))
        self.barwy = styl.kolory()
        self.setStyleSheet(styl.arkusz(self.barwy))
        self.resize(820, 620)
        self._zbuduj()
        self._wypelnij(wybrany)

    def _zbuduj(self):
        self.lista = QtWidgets.QListWidget()
        self.lista.setToolTip(T("<p>Profile z gwiazdką są własne i można je zmieniać. Pozostałe są wbudowane – skopiuj, żeby je edytować.</p>"))
        self.lista.currentRowChanged.connect(self._pokaz)
        self.pola = {}
        formularz = QtWidgets.QWidget(objectName="UszczelkiTresc")
        uklad_pol = QtWidgets.QFormLayout(formularz)
        for klucz, nazwa, jednostka, opis in materialy.POLA:
            pole = QtWidgets.QLineEdit()
            pole.setPlaceholderText(T("brak danych"))
            pole.setToolTip(f"<p>{T(opis)}</p>")
            if klucz not in materialy.TEKSTOWE:
                pole.setValidator(QtGui.QRegularExpressionValidator(QtCore.QRegularExpression(r"-?\d{0,6}([.,]\d{0,4})?"), pole))
            self.pola[klucz] = pole
            uklad_pol.addRow(f"{T(nazwa)} [{T(jednostka)}]" if jednostka else T(nazwa), pole)
        self.proby = QtWidgets.QTextBrowser()
        self.proby.setMinimumHeight(110)
        self.proby.setToolTip(T("<p>Wyniki dopisane w oknie próbek technologicznych.</p>"))
        uklad_pol.addRow(T("Wyniki prób"), self.proby)
        przewijanie = QtWidgets.QScrollArea()
        przewijanie.setWidgetResizable(True)
        przewijanie.setWidget(formularz)
        podzial = QtWidgets.QSplitter()
        podzial.addWidget(self.lista)
        podzial.addWidget(przewijanie)
        podzial.setSizes([270, 550])
        self.komunikat = etykieta("", "opis")
        uklad = QtWidgets.QVBoxLayout(self)
        uklad.addWidget(podzial, 1)
        uklad.addWidget(self.komunikat)
        uklad.addWidget(self._przyciski())

    def _przyciski(self):
        self.zapisz = przycisk(T("Zapisz"), T("Zapisuje zmiany we własnym profilu."), self._zapisz, True)
        self.usun = przycisk(T("Usuń"), T("Usuwa własny profil. Profilu wbudowanego nie da się usunąć."), self._usun)
        return rzad(przycisk(T("Nowy"), T("Pusty profil do wypełnienia."), self._nowy),
                    przycisk(T("Kopiuj"), T("Tworzy własną kopię zaznaczonego profilu, którą można zmieniać."), self._kopiuj),
                    przycisk(T("Importuj…"), T("Wczytuje profil z pliku JSON."), self._importuj),
                    przycisk(T("Eksportuj…"), T("Zapisuje profil do pliku JSON."), self._eksportuj), self.usun, self.zapisz,
                    przycisk(T("Zamknij"), T("Zamyka okno."), self.accept))

    def _wypelnij(self, wybrany=None):
        self.profile = materialy.wszystkie()
        blokada = QtCore.QSignalBlocker(self.lista)
        self.lista.clear()
        self.lista.addItems([f"{p['nazwa']} *" if materialy.jest_wlasny(p["nazwa"]) else T(p["nazwa"]) for p in self.profile])
        del blokada
        numer = next((i for i, p in enumerate(self.profile) if p["nazwa"] == wybrany), 0)
        self.lista.setCurrentRow(numer)
        self._pokaz(numer)

    def _pokaz(self, numer):
        if numer < 0:
            return
        profil = self.profile[numer]
        wlasny = materialy.jest_wlasny(profil["nazwa"])
        for klucz, pole in self.pola.items():
            wartosc = profil.get(klucz)
            pole.setText("" if wartosc in (None, "") else liczba(wartosc, 4) if isinstance(wartosc, (int, float)) else str(wartosc) if wlasny else T(str(wartosc)))
            pole.setCursorPosition(0)
            pole.setReadOnly(not wlasny)
        self.zapisz.setEnabled(wlasny)
        self.usun.setEnabled(wlasny)
        self.proby.setPlainText("\n".join(_opis_proby(w) for w in profil.get("wyniki_prob", [])) or T("Brak zapisanych prób."))

    def _odczytaj(self):
        profil = dict(self.profile[self.lista.currentRow()])
        for klucz, pole in self.pola.items():
            tekst = pole.text().strip()
            if klucz in materialy.TEKSTOWE:
                profil[klucz] = tekst
            else:
                profil[klucz] = float(tekst.replace(",", ".")) if tekst not in ("", "-") else None
        return profil

    def _wykonaj(self, dzialanie, wybrany=None):
        try:
            dzialanie()
        except (materialy.BladProfilu, OSError) as blad:
            self.komunikat.setText(f"■ {blad}")
            return
        self.komunikat.setText("")
        if wybrany:
            self._wypelnij(wybrany)

    def _zapisz(self):
        stara, profil = self.profile[self.lista.currentRow()]["nazwa"], self._odczytaj()

        def dzialanie():
            materialy.zapisz(profil)
            if profil["nazwa"] != stara:
                materialy.usun(stara)
        self._wykonaj(dzialanie, profil["nazwa"])

    def _wolna_nazwa(self, podstawa):
        zajete = {p["nazwa"] for p in self.profile}
        nazwa, nr = podstawa, 2
        while nazwa in zajete:
            nazwa, nr = f"{podstawa} {nr}", nr + 1
        return nazwa

    def _nowy(self):
        nazwa = self._wolna_nazwa(T("Nowy materiał"))
        self._wykonaj(lambda: materialy.zapisz(materialy.pusty_profil(nazwa)), nazwa)

    def _kopiuj(self):
        profil = self.profile[self.lista.currentRow()]
        nazwa = self._wolna_nazwa(T("{0} – kopia").format(profil['nazwa']))
        self._wykonaj(lambda: materialy.zapisz(materialy.kopiuj(profil, nazwa)), nazwa)

    def _usun(self):
        nazwa = self.profile[self.lista.currentRow()]["nazwa"]
        zgoda = QtWidgets.QMessageBox.question(self, T("Usuwanie profilu"), T("Usunąć własny profil „{0}” razem z wynikami prób?").format(nazwa))
        if zgoda == QtWidgets.QMessageBox.StandardButton.Yes:
            self._wykonaj(lambda: materialy.usun(nazwa), self.profile[0]["nazwa"])

    def _importuj(self):
        sciezka, _ = QtWidgets.QFileDialog.getOpenFileName(self, T("Import profilu"), os.path.expanduser("~"), T("Profil materiału") + " (*.json)")
        if not sciezka:
            return
        try:
            profil = materialy.wczytaj(sciezka)
        except materialy.BladProfilu as blad:
            self.komunikat.setText(f"■ {blad}")
            return
        # Import nie zastępuje po cichu profilu o tej samej nazwie.
        profil["nazwa"] = self._wolna_nazwa(profil["nazwa"])
        self._wykonaj(lambda: materialy.zapisz(profil), profil["nazwa"])

    def _eksportuj(self):
        profil = self.profile[self.lista.currentRow()]
        domyslny = os.path.join(os.path.expanduser("~"), nazwa_pliku(profil["nazwa"]) + ".json")
        sciezka, _ = QtWidgets.QFileDialog.getSaveFileName(self, T("Eksport profilu"), domyslny, T("Profil materiału") + " (*.json)")
        if sciezka:
            self._wykonaj(lambda: materialy.eksportuj(profil, sciezka))
            self.komunikat.setText(T("● Zapisano: {0}").format(sciezka))


def _opis_proby(w):
    wartosci = ", ".join(f"{T(k)}: {liczba(v, 3) if isinstance(v, (int, float)) else v}" for k, v in w["wartosci"].items())
    return f"{w['data']}  {w['probka']}  {wartosci}  {w['uwagi']}".strip()
