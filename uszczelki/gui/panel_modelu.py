"""Część panelu, która pracuje na modelu: zaznaczenie, rowki, złożenie i własne przekroje."""

import json

import FreeCADGui as Gui
from PySide import QtWidgets

from .. import obiekty, rowki, wlasne_profile, zalezne
from ..jezyk import T
from ..kontur import BladGeometrii
from ..uwagi import liczba
from .kontrolki import Pole, etykieta, przycisk, rzad
from .stan import BLEDY, dokument


class DzialaniaModelu:
    """Domieszka panelu. Korzysta z jego stanu, pól i `_wykonaj`."""

    def _sekcja_modelu(self):
        s = self.sekcje["model"]
        s.dodaj_szeroko(rzad(
            przycisk(T("Z zaznaczenia"), T("Zaznacz w modelu ścianę, zamknięte krawędzie, szkic, wałek albo otwór i naciśnij. Położenie uszczelki "
                                        "zostanie dobrane tak, by ominąć otwory na śruby."), self._z_zaznaczenia),
            przycisk(T("Istniejący rowek"), T("Zaznacz dno rowka. Program zmierzy jego głębokość i szerokość i policzy zgniot."),
                     lambda: self._z_zaznaczenia(True)),
            przycisk(T("Odepnij"), T("Zrywa powiązanie z modelem. Uszczelka zostaje w ostatnim położeniu."), self._odepnij)))
        self.opis_zrodla = etykieta("")
        s.dodaj_szeroko(self.opis_zrodla)
        for p in obiekty.PARAMETRY_ZRODLA:
            if p.nazwa != "zrodlo_jest_rowkiem":
                self._dodaj_pole(s, p)

    def _sekcja_rowka(self):
        s = self.sekcje["rowek"]
        self.pola_rowka = {}
        for p in rowki.PARAMETRY:
            pole = Pole(p, self._zmiana_rowka)
            pole.ustaw(p.domyslna)
            self.pola_rowka[p.nazwa] = pole
            s.dodaj_pole(pole)
        s.dodaj_szeroko(przycisk(T("Wytnij w zaznaczonej części"), T("Zaznacz obudowę, wałek albo pokrywę. Powstaje nowe wycięcie, a oryginał "
                                                                     "zostaje w dokumencie. Ctrl+Z cofa zmianę."), self._wytnij_rowek))
        s.dodaj_szeroko(przycisk(T("Utwórz samo narzędzie"), T("Dodaje przezroczystą bryłę rowka albo gniazda, zależną od uszczelki. Odejmij ją "
                                                               "sam, jeśli część powstaje w innym miejscu."), self._utworz_rowek))
        self.przycisk_zlozenia = przycisk(T("Pokaż złożenie w modelu"), T("Dodaje wycinki obu części z odsłoniętą ćwiartką i przestawia uszczelkę "
                                                                          "w położenie po założeniu."), self._pokaz_zlozenie)
        s.dodaj_szeroko(self.przycisk_zlozenia)

    def _dodatki_montazu(self):
        s = self.sekcje["montaz"]
        if self.stan.rodzina == "płaska":
            s.dodaj_szeroko(przycisk(T("Dodaj tuleje dystansowe"), T("Sztywne tuleje w otworach śrub. Po dokręceniu śruby opierają się na nich, "
                                                                     "więc zgniot uszczelki nie zależy od siły dokręcania."), self._dodaj_tuleje))
        self.przycisk_porownania = przycisk(T("Porównaj przed i po wywinięciu"), T("Stawia obok kopię uszczelki w drugiej postaci. Pokazuje samą "
                                                                                   "geometrię, a nie symulację materiału."), self._porownaj)
        s.dodaj_szeroko(self.przycisk_porownania)

    # --- Obiekt i model ---

    def _utworz(self):
        def dzialanie():
            self._sprawdz()
            obj = self.stan.zapisz(dokument())
            if not obj.isValid():
                tresc = obj.getStatusString()
                self.stan.obiekt = None
                obj.Document.undo()
                raise BladGeometrii(tresc)
            return obj
        if self._wykonaj(dzialanie):
            self._dodaj_dzwignie_do_nowej()
            self.odswiez()
            _pokaz_nowy_model(self.stan.obiekt)

    def _nowa(self):
        self.stan.obiekt, self.stan.zrodlo = None, None
        self.lista_zastosowan.setCurrentIndex(0)
        self.odswiez()

    def wczytaj_obiekt(self, obj):
        self.zegar.stop()
        self.stan.wczytaj(obj)
        self.odswiez_wszystko()

    def _z_zaznaczenia(self, dno_rowka=False):
        def dzialanie():
            wybor = [s for s in Gui.Selection.getSelectionEx("", 0) if not obiekty.jest_uszczelka(s.Object)]
            if len(wybor) != 1:
                raise BladGeometrii(T("Zaznacz elementy jednego obiektu: ścianę, krawędzie, szkic, wałek albo otwór."))
            elementy = [n.split(".")[-1] for n in wybor[0].SubElementNames if n.split(".")[-1]]
            obj, elementy = _obiekt_i_elementy(wybor[0], elementy)
            przed = dict(self.stan.dane), self.stan.zrodlo
            try:
                opis = self.stan.z_zaznaczenia(obj, elementy, dno_rowka)
                self._sprawdz()
            except BLEDY:
                # Nieudane dopasowanie nie może zostawić zmienionych wymiarów.
                self.stan.dane, self.stan.zrodlo = przed
                raise
            self.stan.zapisz(obj.Document)
            return opis
        opis = self._wykonaj(dzialanie)
        if opis:
            self.odswiez_wszystko()
            self._pokaz_blad_obiektu()
            self.opis_zrodla.setText(f"{self._opis_zrodla()}\n{opis}")

    def _odepnij(self):
        self.stan.zrodlo = None
        for klucz in ("ksztalt_drogi", "ksztalt_obrysu"):
            if self.stan.dane.get(klucz) == obiekty.Z_MODELU:
                self.stan.dane[klucz] = "prostokąt"
        self.odswiez_wszystko()
        self.zaplanuj()

    def _istniejaca(self):
        if not self.stan.obiekt_istnieje():
            raise BladGeometrii(T("Najpierw utwórz uszczelkę."))
        return self.stan.obiekt

    def _rowek_uszczelki(self):
        return zalezne.rowek_uszczelki(self.stan.obiekt) if self.stan.obiekt_istnieje() else None

    def _utworz_rowek(self):
        rowek = self._wykonaj(self._rowek_albo_nowy)
        if rowek:
            self.pokaz_komunikat(T("● Narzędzie: {0}.").format('; '.join(rowek.Wyniki).lower()), "ok")
        return rowek

    def _rowek_albo_nowy(self):
        uszczelka = self._istniejaca()
        return self._rowek_uszczelki() or self._dodaj_zalezny(T("narzędzie rowka"), lambda: zalezne.utworz_rowek(uszczelka, self.parametry_rowka))

    def _dodaj_zalezny(self, nazwa, tworz):
        """Nieudany obiekt nie zostaje w drzewie: błąd cofa całą operację."""
        def dzialanie():
            wynik = tworz()
            self.stan.obiekt.Document.recompute()
            for obj in wynik if isinstance(wynik, list) else [wynik]:
                if not obj.isValid():
                    raise BladGeometrii(obj.getStatusString())
            return wynik
        return self._w_transakcji(T("Uszczelki: {0}").format(nazwa), dzialanie)

    def _pokaz_zlozenie(self):
        def dzialanie():
            uszczelka = self._istniejaca()
            czesci = self._dodaj_zalezny(T("złożenie"), lambda: zalezne.utworz_zlozenie(uszczelka, self._rowek_uszczelki()))
            self.wczytaj_obiekt(uszczelka)
            return czesci
        if self._wykonaj(dzialanie):
            self.pokaz_komunikat(T("● Dodano obie części. Właściwość „OdslonWnetrze” zamyka odsłoniętą ćwiartkę."), "ok")

    def _porownaj(self):
        if self._wykonaj(lambda: self._dodaj_zalezny(T("porównanie"), lambda: zalezne.utworz_porownanie(self._istniejaca()))):
            self.pokaz_komunikat(T("● Obok stoi ta sama uszczelka przed wywinięciem albo po nim. Obie zmieniają się razem."), "ok")

    def _dodaj_tuleje(self):
        def dzialanie():
            uszczelka = self._istniejaca()
            # Tuleja o ściance 0,8 mm z luzem potrzebuje 2,4 mm więcej niż śruba.
            if self.stan.dane["naddatek_otworow"] < 2.4:
                self.stan.dane["naddatek_otworow"] = 2.4
                self.stan.zapisz(uszczelka.Document)
                self.odswiez_wszystko()
            return self._dodaj_zalezny(T("tuleje dystansowe"), lambda: zalezne.utworz_tuleje(uszczelka))
        tuleje = self._wykonaj(dzialanie)
        if tuleje:
            self.pokaz_komunikat(T("● {0}. Otwory w uszczelce mają na nie miejsce.").format('; '.join(tuleje.Wyniki)), "ok")

    def _wytnij_rowek(self):
        cele = [o for o in Gui.Selection.getSelection() if not obiekty.rodzina(o) and hasattr(o, "Shape")]
        if len(cele) != 1:
            self.pokaz_komunikat(T("■ Zaznacz jedną część, w której ma powstać rowek."), "blad")
            return
        rowek = self._utworz_rowek()
        if not rowek:
            return
        wyciecie = self._wykonaj(lambda: self._w_transakcji(T("Uszczelki: wycięcie rowka"), lambda: zalezne.wytnij(cele[0], rowek)))
        if wyciecie:
            ubytek = cele[0].Shape.Volume - wyciecie.Shape.Volume
            self.pokaz_komunikat(T("● Rowek wycięty, ubyło {0} mm³. Oryginał „{1}” jest ukryty, ale bez zmian.").format(
                liczba(ubytek, 0), cele[0].Label) if ubytek > 1e-3
                                 else T("▲ Narzędzie rowka nie dotyka tej części. Sprawdź położenie uszczelki."), "ok" if ubytek > 1e-3 else "blad")

    # --- Własne przekroje ---

    def _przekroj_ze_szkicu(self):
        def dzialanie():
            szkice = [o for o in Gui.Selection.getSelection() if hasattr(o, "Shape") and o.Shape.Edges and not o.Shape.Faces]
            if len(szkice) != 1:
                raise BladGeometrii(T("Zaznacz jeden zamknięty szkic przekroju."))
            wlasne_profile.z_ksztaltu(szkice[0].Shape, szkice[0].Placement)
            self.stan.szkic, self.stan.zapisany = szkice[0], ""
            return True
        if self._wykonaj(dzialanie):
            self.odswiez()
            self.zaplanuj()

    def _przekroj_z_pliku(self):
        sciezka, _ = QtWidgets.QFileDialog.getOpenFileName(self, T("Przekrój z pliku"), self._folder(), T("Kontury (*.dxf *.svg)"))
        if sciezka:
            self._zapamietaj_folder(sciezka)
            self._ustaw_zapisany(lambda: wlasne_profile.z_pliku(sciezka))

    def _przekroj_z_biblioteki(self, nazwa):
        if nazwa in wlasne_profile.lista():
            self._ustaw_zapisany(lambda: wlasne_profile.wczytaj(nazwa))

    def _ustaw_zapisany(self, zrodlo):
        przekroj = self._wykonaj(zrodlo)
        if przekroj:
            # Kontur trafia do dokumentu, więc plik otworzy się też na innym komputerze.
            self.stan.szkic, self.stan.zapisany = None, json.dumps(wlasne_profile.na_slownik(przekroj))
            self.odswiez()
            self.zaplanuj()

    def _zapisz_przekroj(self):
        nazwa, zgoda = QtWidgets.QInputDialog.getText(self, T("Przekrój w bibliotece"), T("Nazwa przekroju:"))
        if zgoda and self._wykonaj(lambda: wlasne_profile.zapisz(nazwa, self.stan.projekt().przekroj)):
            self.odswiez_wszystko()
            self.pokaz_komunikat(T("● Przekrój „{0}” jest w bibliotece własnej.").format(nazwa), "ok")


def _obiekt_i_elementy(wybor, elementy):
    """Zaznaczenie wewnątrz Body wskazuje na Body, a ściana należy do ostatniej
    operacji – oba mają ten sam kształt, więc wystarczy obiekt z drzewa."""
    obj = wybor.Object
    sciezka = wybor.SubElementNames[0].split(".") if wybor.SubElementNames else []
    for nazwa in sciezka[:-1]:
        nastepny = obj.Document.getObject(nazwa) if nazwa and not nazwa.startswith(";") else None
        if nastepny is not None and hasattr(nastepny, "Shape"):
            obj = nastepny
    return obj, elementy


def _pokaz_nowy_model(obj):
    """W istniejącym projekcie kamera zostaje tam, gdzie ustawił ją użytkownik."""
    if len(obj.Document.Objects) > 1:
        return
    widok = Gui.activeDocument().activeView()
    if hasattr(widok, "viewIsometric"):
        widok.viewIsometric()
        widok.fitAll()
