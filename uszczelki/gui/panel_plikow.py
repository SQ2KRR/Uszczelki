"""Część panelu, która zapisuje pliki: eksport, profile druku i dokumentacja."""

import os

from PySide import QtWidgets

from .. import dokumentacja, wydruk
from ..jezyk import T
from ..kontur import BladGeometrii
from ..sciezki import nazwa_pliku
from . import styl
from .kontrolki import przycisk, rzad


class DzialaniaPlikow:
    """Domieszka panelu. Korzysta z jego stanu, ustawień i `_wykonaj`."""

    def _polecenia_eksportu(self):
        """[(napis, podpowiedź, akcja)]; te same pozycje znajduje wyszukiwarka."""
        return (
            (T("Zapisz do druku…"), T("Komplet plików 3MF: część z TPU z ustawieniami, a dla dźwigni także drugi plik ze sztywnymi częściami."),
             self._zapisz_do_druku),
            (T("Projekt Bambu Studio (X2D)…"), T("Plik 3MF z ustawieniami obrysów, wypełnienia, szwu i materiału dla Bambu Lab X2D. Wymaga "
                                                 "zainstalowanego Bambu Studio z dodaną drukarką X2D."), self._zapisz_bambu),
            (T("3MF bez ustawień…"), T("Sam kształt, dla dowolnego programu tnącego."), lambda: self._zapisz_ksztalt("3mf")),
            (T("Profile druku…"), T("Profil procesu i filamentu do importu w Bambu Studio i OrcaSlicer oraz konfiguracja PrusaSlicera."),
             self._zapisz_profile),
            ("STEP…", T("Dokładna bryła do innych programów CAD."), lambda: self._zapisz_ksztalt("step")),
            ("STL…", T("Siatka trójkątów, odchyłka 0,01 mm."), lambda: self._zapisz_ksztalt("stl")),
            (T("Pokaż ustawienia druku"), T("Lista ustawień do ręcznego przepisania."), self._pokaz_ustawienia))

    def _polecenie_dokumentacji(self):
        return (T("Dokumentacja…"), T("Widok uszczelki i jej wnętrza z modelu, rysunki przekroju i złożenia, wymiary, ustawienia druku i "
                                      "ograniczenia w jednym dokumencie. Zapis do PDF albo HTML."), self._dokumentacja_modelu)

    def _dokumentacja_modelu(self):
        """Dokument w układzie wspólnym dla dodatków SQ2KRR; karta PDF z sekcji „Dokumentacja techniczna” zostaje bez zmian."""
        from .. import dokumentacja_wspolna
        self._wykonaj(lambda: dokumentacja_wspolna.pokaz(dokumentacja.dokument_modelu(self._obiekt_do_zapisu()), self))

    def _sekcja_eksportu(self):
        # Zapis do druku jest stale widoczny na dole panelu, więc tu go nie powtarzamy.
        for polecenie in self._polecenia_eksportu()[1:]:
            self.sekcje["eksport"].dodaj_szeroko(przycisk(*polecenie))

    def _sekcja_dokumentacji(self):
        s = self.sekcje["dokumentacja"]
        s.dodaj_szeroko(przycisk(T("Zapisz kartę PDF…"), T("Rysunki, wymiary, obliczenia, wzory ze źródłami i ustawienia druku."), self._zapisz_pdf))
        s.dodaj_szeroko(przycisk(T("Zapisz rysunki SVG…"), T("Zwymiarowany przekrój, rowek i położenie do druku."), self._zapisz_svg))
        s.dodaj_szeroko(przycisk(T("Utwórz stronę TechDraw"), T("Rzut, przekrój osiowy i zwymiarowany profil na arkuszu A4."), self._techdraw))

    # --- Pliki ---

    def _folder(self):
        return self.ustawienia.GetString("OstatniFolder", os.path.expanduser("~"))

    def _zapamietaj_folder(self, sciezka):
        self.ustawienia.SetString("OstatniFolder", os.path.dirname(sciezka))

    def _obiekt_do_zapisu(self):
        if self.zegar.isActive():
            self.zegar.stop()
            self._zastosuj()
        if not self.stan.obiekt_istnieje() or not self.stan.obiekt.isValid():
            raise BladGeometrii(T("Najpierw utwórz poprawną uszczelkę."))
        return self.stan.obiekt

    def _spytaj_o_plik(self, tytul, rozszerzenie, opis):
        domyslny = os.path.join(self._folder(), nazwa_pliku(self.stan.obiekt.Label) + f".{rozszerzenie}")
        sciezka, _ = QtWidgets.QFileDialog.getSaveFileName(self, tytul, domyslny, f"{opis} (*.{rozszerzenie})")
        if sciezka and not sciezka.lower().endswith(f".{rozszerzenie}"):
            sciezka += f".{rozszerzenie}"
        if sciezka:
            self._zapamietaj_folder(sciezka)
        return sciezka

    def _zapisz(self, tytul, rozszerzenie, opis, dzialanie):
        def calosc():
            obj = self._obiekt_do_zapisu()
            sciezka = self._spytaj_o_plik(tytul, rozszerzenie, opis)
            if sciezka:
                dzialanie(obj, sciezka)
                self.pokaz_komunikat(T("● Zapisano: {0}").format(sciezka), "ok")
        self._wykonaj(calosc)

    def _zapisz_ksztalt(self, rozszerzenie):
        opisy = {"3mf": T("Model 3MF"), "step": T("Bryła STEP"), "stl": T("Siatka STL")}
        self._zapisz(T("Zapisz {0}").format(rozszerzenie.upper()), rozszerzenie, opisy[rozszerzenie], wydruk.zapisz_ksztalt)

    def _zapisz_do_druku(self):
        """Działa też przed utworzeniem bryły, bo w trybie prostym liczy się plik, a nie obiekt w drzewie."""
        if not self.stan.obiekt_istnieje():
            self._utworz()
        if not self.stan.obiekt_istnieje():
            return

        def calosc():
            obj = self._obiekt_do_zapisu()
            sciezka = self._spytaj_o_plik(T("Zapisz do druku"), "3mf", T("Pliki 3MF"))
            if sciezka:
                pliki, z_ustawieniami = wydruk.zapisz_do_druku(obj, sciezka)
                uwaga = "" if z_ustawieniami else T("\n▲ Nie znalazłem profili Bambu Studio dla X2D, więc plik zawiera sam kształt. Nastawy pokaże "
                                                    "polecenie „Pokaż ustawienia druku”.")
                self.pokaz_komunikat(T("● Zapisano: ") + ", ".join(os.path.basename(p) for p in pliki) + uwaga, "ok" if z_ustawieniami else "")
        self._wykonaj(calosc)

    def _zapisz_bambu(self):
        self._zapisz(T("Projekt Bambu Studio"), "3mf", T("Projekt Bambu Studio"), wydruk.zapisz_projekt_bambu)

    def _zapisz_profile(self):
        def calosc():
            obj = self._obiekt_do_zapisu()
            katalog = QtWidgets.QFileDialog.getExistingDirectory(self, T("Folder na profile druku"), self._folder())
            if katalog:
                pliki = wydruk.zapisz_profile(obj, katalog)
                self.pokaz_komunikat(T("● Zapisano:") + "\n" + "\n".join(os.path.basename(p) for p in pliki), "ok")
        self._wykonaj(calosc)

    def _pokaz_ustawienia(self):
        lista = self._wykonaj(lambda: wydruk.lista_ustawien(self._obiekt_do_zapisu()))
        if lista:
            _okno_tabeli(self, T("Ustawienia druku"), (T("Ustawienie"), T("Wartość"), T("Nazwa w pliku")), lista)

    def _zapisz_pdf(self):
        self._zapisz(T("Karta techniczna"), "pdf", T("Dokument PDF"), lambda obj, s: dokumentacja.zapisz_pdf(s, dokumentacja.karta(obj)))

    def _zapisz_svg(self):
        self._zapisz(T("Rysunki"), "svg", T("Rysunek SVG"), lambda obj, s: dokumentacja.zapisz_svg(s, dokumentacja.karta(obj)))

    def _techdraw(self):
        strona = self._wykonaj(lambda: self._w_transakcji(T("Uszczelki: rysunek"), lambda: dokumentacja.strona_techdraw(self._obiekt_do_zapisu())))
        if strona:
            strona.ViewObject.show()


def _okno_tabeli(rodzic, tytul, naglowki, wiersze):
    okno = QtWidgets.QDialog(rodzic, objectName="UszczelkiOkno")
    okno.setWindowTitle(tytul)
    okno.setStyleSheet(styl.arkusz(styl.kolory()))
    tabela = QtWidgets.QTableWidget(len(wiersze), len(naglowki))
    tabela.setHorizontalHeaderLabels(naglowki)
    for i, wiersz in enumerate(wiersze):
        for j, tekst in enumerate(wiersz):
            tabela.setItem(i, j, QtWidgets.QTableWidgetItem(str(tekst)))
    tabela.resizeColumnsToContents()
    uklad = QtWidgets.QVBoxLayout(okno)
    uklad.addWidget(tabela)
    kopiuj = przycisk(T("Kopiuj do schowka"), T("Kopiuje tabelę jako tekst rozdzielony tabulatorami."),
                      lambda: QtWidgets.QApplication.clipboard().setText("\n".join("\t".join(map(str, w)) for w in wiersze)))
    uklad.addWidget(rzad(kopiuj, przycisk(T("Zamknij"), T("Zamyka okno."), okno.accept, True)))
    okno.resize(640, 560)
    okno.exec()
