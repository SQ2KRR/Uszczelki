"""Panel boczny Uszczelek."""

import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtCore, QtWidgets

from .. import materialy, obiekty, podpory, rowki, rysunek, specjalne, wlasne_profile
from .. import obliczenia as obl
from .. import technologia as tech
from ..jezyk import T
from ..panel_wspolny import OpisOpcji, dodaj_rysunki
from ..parametry import wartosci
from ..projekt import DO_DRUKU, DO_WYWINIECIA, PARAMETRY_DRUKU, POSTACIE, ROBOCZA, W_ZABUDOWIE
from ..przekroje import KOD_WLASNEGO
from ..uwagi import liczba
from ..uklad import OKRAG
from ..widocznosc import ukryte
from ..wyglad import pokaz_dok, ubierz
from ..zastosowania import ZASTOSOWANIA
from . import miniatury, styl
from .kontrolki import Lista, Podglad, Pole, Sekcja, etykieta, przycisk, rzad
from .panel_doboru import DoborZPomiarow
from .panel_modelu import DzialaniaModelu
from .panel_naglowka import NaglowekPanelu
from .panel_plikow import DzialaniaPlikow
from .stan import BLEDY, Stan, grupy

OPOZNIENIE = 350  # ms; tyle czekamy na koniec wpisywania, zanim przeliczymy bryłę
# Sekcje trybu prostego w kolejności, w jakiej się przez nie przechodzi.
KROKI = ("dobor", "material")
_panel = None


class PanelUszczelek(NaglowekPanelu, DoborZPomiarow, DzialaniaModelu, DzialaniaPlikow, QtWidgets.QDockWidget):
    def __init__(self, rodzic):
        super().__init__(T("Uszczelki"), rodzic)
        self.setObjectName("UszczelkiPanelBoczny")
        self.stan, self.pola, self.barwy = Stan(), {}, styl.kolory()
        self.parametry_rowka = {p.nazwa: p.domyslna for p in rowki.PARAMETRY}
        self.ustawienia = App.ParamGet(styl.PREFERENCJE)
        self.zegar = QtCore.QTimer(self, singleShot=True, interval=OPOZNIENIE)
        self.zegar.timeout.connect(self._zastosuj)
        self._zbuduj()
        self._przywroc_material()
        self.odswiez_wszystko()
        self.ustaw_tryb(self.ustawienia.GetBool("Zaawansowany", False))
        self._zacznij_od_doboru()
        ubierz(self.glowny, styl.role, self._po_zmianie_wygladu)

    def _przywroc_material(self):
        """Szpula zwykle zostaje ta sama, więc program pamięta ostatni filament."""
        nazwa = self.ustawienia.GetString("Material", "")
        if materialy.znajdz(nazwa):
            self.stan.dane["material"] = nazwa

    def _zacznij_od_doboru(self):
        """Tryb prosty od razu pokazuje uszczelkę z przykładowych pomiarów, a nie przypadkowy O-ring."""
        if not self.jest_zaawansowany and not self.stan.obiekt_istnieje():
            self._dobierz()

    # --- Budowa okna ---

    def _zbuduj(self):
        self.glowny = QtWidgets.QWidget(objectName="UszczelkiPanel")
        uklad = QtWidgets.QVBoxLayout(self.glowny)
        uklad.setContentsMargins(0, 0, 0, 0)
        uklad.setSpacing(0)
        for czesc in self._naglowek():
            uklad.addWidget(czesc)
        uklad.addWidget(self._pasek_podgladu())
        uklad.addWidget(self._przewijanie(), 1)
        uklad.addWidget(self._stopka())
        self.setWidget(self.glowny)
        self.setMinimumWidth(372)

    def _pasek_podgladu(self):
        ramka = QtWidgets.QWidget()
        uklad = QtWidgets.QVBoxLayout(ramka)
        uklad.setContentsMargins(10, 0, 10, 6)
        self.podglad = Podglad()
        self.podglad.setToolTip(T("<p>Rysunek bieżącej uszczelki. Zmienia się razem z wymiarami, zanim powstanie bryła.</p>"))
        uklad.addWidget(self.podglad)
        self.widoki = QtWidgets.QButtonGroup(self)
        przyciski = []
        for nazwa, tekst, opis in ((ROBOCZA, T("Przekrój"), T("Położenie robocze luzem i zwymiarowany przekrój.")),
                                   (W_ZABUDOWIE, T("Złożenie"), T("Uszczelka po założeniu, rowek i część współpracująca.")),
                                   (DO_DRUKU, T("Na stole"), T("Geometria do bezpośredniego druku, warstwy i nawisy.")),
                                   (DO_WYWINIECIA, T("Wywijanie"), T("Geometria do wywinięcia po druku; porównanie przed i po."))):
            p = QtWidgets.QToolButton()
            p.setText(tekst)
            p.setToolTip(T("<p>{0} Zmienia też położenie bryły w modelu.</p>").format(opis))
            p.setCheckable(True)
            p.setProperty("rola", "widok")
            p.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)
            p.clicked.connect(lambda _=False, n=nazwa: self._zmien_postac(n))
            self.widoki.addButton(p, POSTACIE.index(nazwa))
            przyciski.append(p)
        self.rzad_widokow = rzad(*przyciski)
        uklad.addWidget(self.rzad_widokow)
        return ramka

    def _przewijanie(self):
        tresc = QtWidgets.QWidget(objectName="UszczelkiTresc")
        self.uklad_sekcji = QtWidgets.QVBoxLayout(tresc)
        self.uklad_sekcji.setContentsMargins(0, 0, 0, 0)
        self.uklad_sekcji.setSpacing(0)
        self.sekcje = {}
        for klucz, tytul, opis, otwarta in (
                ("dobor", T("Co uszczelniasz"), T("Wpisz wymiary zmierzone suwmiarką; program dobierze rodzaj i przekrój."), True),
                ("rodzaj", T("Rodzaj uszczelnienia"), T("Gotowe zastosowania i pełna lista rodzajów."), True),
                ("model", T("Dopasowanie do modelu"), T("Uszczelka według zaznaczonej ściany, krawędzi, szkicu, otworu albo rowka."), True),
                ("wymiary", T("Wymiary"), T("Kształt i wielkość całej uszczelki."), True),
                ("przekroj", T("Przekrój"), T("Wymiary samego przekroju."), True),
                ("montaz", T("Montaż"), T("Sposób zabudowy, zgniot i naciąg."), True),
                ("rowek", T("Rowek"), T("Bryła narzędziowa i wycięcie rowka w istniejącej części."), False),
                ("material", T("Materiał i dysza"), T("Profil filamentu z biblioteki i średnica dyszy."), True),
                ("struktura", T("Struktura wewnętrzna"), T("Pełna, z wypełnieniem, komorowa, wzmocniona albo mieszana."), False),
                ("druk", T("Technologia druku"), T("Warstwa i kompensacja skurczu."), False),
                ("obliczenia", T("Obliczenia"), T("Wyniki dla bieżących wymiarów."), False),
                ("eksport", T("Eksport"), T("STEP, STL, 3MF i ustawienia programu tnącego."), False),
                ("dokumentacja", T("Dokumentacja techniczna"), T("Karta PDF, rysunki SVG i strona TechDraw."), False)):
            self.sekcje[klucz] = Sekcja(tytul, opis, otwarta)
            self.uklad_sekcji.addWidget(self.sekcje[klucz])
        self.uklad_sekcji.addStretch(1)
        self._sekcje_stale()
        obszar = QtWidgets.QScrollArea()
        obszar.setWidgetResizable(True)
        obszar.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        obszar.setWidget(tresc)
        self.obszar = obszar
        return obszar

    def _sekcje_stale(self):
        """Sekcje, których zawartość nie zależy od rodzaju uszczelki."""
        self._sekcja_doboru()
        self._sekcja_rodzaju()
        self._sekcja_modelu()
        self._sekcja_rowka()
        self._sekcja_materialu()
        self._sekcja_obliczen()
        self._sekcja_eksportu()
        self._sekcja_dokumentacji()

    def _sekcja_rodzaju(self):
        s = self.sekcje["rodzaj"]
        self.lista_zastosowan = Lista([T("Wybierz zastosowanie…"), *(z.nazwa for z in ZASTOSOWANIA)])
        self.lista_zastosowan.setToolTip(T("<p>Gotowy punkt startowy z przykładowymi wymiarami. Zaczyna nową uszczelkę; bieżący obiekt zostaje w "
                                           "dokumencie.</p>"))
        self.lista_zastosowan.activated.connect(self._wybierz_zastosowanie)
        self.lista_grup, self.lista_rodzajow = Lista(grupy()), Lista()
        self.lista_grup.setToolTip(T("<p>Grupa rodzajów uszczelnień.</p>"))
        self.lista_rodzajow.setToolTip(T("<p>Rodzaj uszczelnienia. Zmiana zachowuje wartości, które zostały wpisane ręcznie.</p>"))
        self.lista_grup.activated.connect(self._zmien_grupe)
        self.lista_rodzajow.activated.connect(self._zmien_rodzaj)
        self.opis_rodzaju = etykieta("")
        for e in (self.lista_zastosowan, self.lista_grup, self.lista_rodzajow, self.opis_rodzaju):
            s.dodaj_szeroko(e)

    def _sekcja_materialu(self):
        s = self.sekcje["material"]
        self.lista_materialow = Lista()
        self.lista_materialow.setToolTip(T("<p>Profil filamentu. Decyduje o masie, ostrzeżeniach i ustawieniach druku.</p>"))
        self.lista_materialow.activated.connect(lambda _: self._zmien_material(self.lista_materialow.currentData()))
        self.opis_materialu = etykieta("")
        s.dodaj_szeroko(self.lista_materialow)
        s.dodaj_szeroko(self.opis_materialu)
        self._dodaj_pole(s, next(p for p in PARAMETRY_DRUKU if p.nazwa == "dysza"))
        s.dodaj_szeroko(przycisk(T("Biblioteka materiałów…"), T("Dodawanie, kopiowanie, edycja, eksport i import profili oraz wyniki prób."),
                                 self._edytor_materialow))

    def _sekcja_obliczen(self):
        s = self.sekcje["obliczenia"]
        self.tabela = QtWidgets.QTableWidget(0, 2)
        self.tabela.setHorizontalHeaderLabels([T("Wielkość"), T("Wartość")])
        self.tabela.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.ResizeMode.Stretch)
        self.tabela.verticalHeader().hide()
        self.tabela.setEditTriggers(QtWidgets.QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabela.setMinimumHeight(260)
        self.tabela.setToolTip(T("<p>Najedź na wiersz, żeby zobaczyć wzór, źródło i zakres stosowania.</p>"))
        s.dodaj_szeroko(self.tabela)

    def _stopka(self):
        self.komunikat = etykieta("", "uwaga")
        self.komunikat.setMinimumHeight(44)
        self.komunikat.setToolTip(T("<p>Wynik kontroli geometrii i drukowalności. ■ błąd, ▲ ostrzeżenie, ○ informacja.</p>"))
        obszar = QtWidgets.QScrollArea()
        obszar.setWidgetResizable(True)
        obszar.setWidget(self.komunikat)
        obszar.setFixedHeight(88)
        self.przycisk_glowny = przycisk(T("Utwórz uszczelkę"), T("Dodaje parametryczny obiekt do dokumentu. Późniejsze zmiany w panelu od razu go "
                                                                 "przeliczają."), self._utworz, True)
        nowa = przycisk(T("Nowa"), T("Zaczyna kolejną uszczelkę z tymi samymi wymiarami. Poprzednia zostaje w dokumencie."), self._nowa)
        zapis = przycisk(*self._polecenia_eksportu()[0])
        dokumentacja_modelu = przycisk(*self._polecenie_dokumentacji())
        self.stan_podpor = etykieta("", "opis")
        self.stan_podpor.setToolTip(T("<p>Czy wydruk obejdzie się bez podpór. Podpory z TPU zrastają się z uszczelką i psują jej powierzchnię.</p>"))
        self.przycisk_podpor = przycisk(T("Drukuj na płasko"), T("Przestawia uszczelkę w ułożenie bez podpór: drukujesz ją płasko i wywijasz po "
                                                                 "druku."),
                                        lambda: self._zmien_postac(DO_WYWINIECIA))
        podpory_ = rzad(self.stan_podpor, self.przycisk_podpor)
        podpory_.layout().setStretch(0, 1)
        ramka = QtWidgets.QWidget()
        uklad = QtWidgets.QVBoxLayout(ramka)
        uklad.setContentsMargins(10, 6, 10, 10)
        uklad.addWidget(OpisOpcji(self.glowny))
        uklad.addWidget(podpory_)
        uklad.addWidget(obszar)
        # Jak w pozostałych dodatkach: główny przycisk pierwszy, na całą szerokość, spokojne pod nim.
        uklad.addWidget(self.przycisk_glowny)
        uklad.addWidget(rzad(nowa, zapis, dokumentacja_modelu))
        return ramka

    # --- Pola zależne od rodzaju ---

    def _dodaj_pole(self, sekcja, parametr):
        pole = Pole(parametr, self._zmiana)
        pole.ustaw(self.stan.dane[parametr.nazwa])
        self.pola[parametr.nazwa] = pole
        sekcja.dodaj_pole(pole)

    def _przebuduj_pola(self):
        """Tworzy pola bieżącego rodzaju; położenie przewinięcia zostaje."""
        polozenie = self.obszar.verticalScrollBar().value()
        zostaja = {p.nazwa for p in obiekty.PARAMETRY_ZRODLA} | {"dysza"}
        self.pola = {n: p for n, p in self.pola.items() if n in zostaja}
        for klucz in ("wymiary", "przekroj", "montaz", "struktura", "druk"):
            self.sekcje[klucz].wyczysc()
        s = self.stan
        for klucz, parametry in (("wymiary", s.parametry_ksztaltu()), ("przekroj", s.parametry_przekroju()), ("montaz", s.parametry_zabudowy()),
                                 ("struktura", [p for p in PARAMETRY_DRUKU if p.nazwa in ("struktura", "obrysy", "wypelnienie_druku")]),
                                 ("druk", [p for p in PARAMETRY_DRUKU if p.nazwa in ("warstwa", "skurcz_xy", "skurcz_z", "korekta_srednicy")])):
            for p in parametry:
                self._dodaj_pole(self.sekcje[klucz], p)
        self._dodatki_przekroju()
        self._dodatki_montazu()
        self._dodatki_struktury()
        QtCore.QTimer.singleShot(0, lambda: self.obszar.verticalScrollBar().setValue(polozenie))

    def _dodatki_przekroju(self):
        s = self.sekcje["przekroj"]
        if self.stan.rodzina != "profilowa":
            return
        if self.stan.kod == KOD_WLASNEGO:
            s.dodaj_szeroko(etykieta(T("Profil rysuje się podstawą na dole. X szkicu to szerokość, Y wysokość.")))
            s.dodaj_szeroko(rzad(przycisk(T("Z zaznaczonego szkicu"), T("Zaznacz zamknięty szkic przekroju. Uszczelka będzie szła za jego zmianami."),
                                          self._przekroj_ze_szkicu),
                                 przycisk(T("Z pliku DXF/SVG…"), T("Wczytuje zamknięty kontur z pliku i zapisuje go w dokumencie."), self._przekroj_z_pliku)))
            lista = Lista([T("Wybierz z biblioteki…"), *wlasne_profile.lista()])
            lista.setToolTip(T("<p>Przekroje zapisane wcześniej w bibliotece użytkownika.</p>"))
            lista.activated.connect(lambda _: self._przekroj_z_biblioteki(lista.currentData()))
            s.dodaj_szeroko(lista)
        s.dodaj_szeroko(przycisk(T("Zapisz przekrój w bibliotece…"), T("Zapisuje bieżący przekrój jako własny, do użycia w kolejnych projektach."),
                                 self._zapisz_przekroj))

    def _dodatki_struktury(self):
        self.opis_struktury = etykieta("")
        self.sekcje["struktura"].dodaj_szeroko(self.opis_struktury)
        self.wzmocnij = przycisk(T("Wzmocnij przekrój"), T("Pogrubia podstawę o 25% i powiększa promienie przy nasadzie warg do połowy ich grubości."),
                                 self._wzmocnij)
        self.sekcje["struktura"].dodaj_szeroko(self.wzmocnij)

    def _pokaz_wlasciwe_pola(self):
        d, zaaw = self.stan.dane, self.jest_zaawansowany
        niepotrzebne = ukryte(d, "komor" in self.stan.kod or self.stan.kod == KOD_WLASNEGO)
        zrodlo, profilowa = self.stan.zrodlo is not None, self.stan.rodzina == "profilowa"
        niepotrzebne |= set() if zrodlo else {"odwroc_strone", "pominiete_otwory", "polozenie_na_osi"}
        if not profilowa:
            # Gniazdo przepustu to otwór z załamaną krawędzią, bez reszty wymiarów rowka.
            niepotrzebne |= {p.nazwa for p in rowki.PARAMETRY} - {"faza_krawedzi"}
        for nazwa, pole in {**self.pola, **self.pola_rowka}.items():
            pole.pokaz(nazwa not in niepotrzebne and (zaaw or not pole.parametr.zaawansowany))
        widoczne = {"montaz": bool(self.stan.parametry_zabudowy()), "przekroj": self.stan.rodzina != "płaska", "wymiary": self.stan.rodzina != "specjalna",
                    "rowek": profilowa or self.stan.kod in specjalne.W_SCIANCE, "obliczenia": True}
        for klucz, sekcja in self.sekcje.items():
            sekcja.setVisible(widoczne.get(klucz, True) if zaaw else klucz in KROKI)
            sekcja.ponumeruj(0 if zaaw else KROKI.index(klucz) + 1 if klucz in KROKI else 0)
        self.opis_struktury.setText(T(tech.OPISY_STRUKTUR[d["struktura"]]))
        self.wzmocnij.setVisible(d["struktura"] == tech.WZMOCNIONA and "grubosc_podstawy" in d and "grubosc_podstawy" in self.pola)
        self.przycisk_zlozenia.setVisible(profilowa)
        self.przycisk_porownania.setVisible(profilowa and d["zabudowa"] in (obl.W_WALKU, obl.W_OTWORZE) and d["ksztalt_drogi"] == OKRAG)
        self.rzad_widokow.setVisible(profilowa)

    # --- Odświeżanie ---

    def odswiez_wszystko(self):
        """Po zmianie rodzaju, obiektu albo trybu."""
        for grupa, pozycje in grupy().items():
            if any(kod == self.stan.kod for kod, *_ in pozycje):
                self.lista_grup.wybierz(grupa)
                self._wypelnij_rodzaje(pozycje)
        self._przebuduj_pola()
        self._odswiez_materialy()
        self._wczytaj_pomiary()
        for nazwa, pole in self.pola.items():
            pole.ustaw(self.stan.dane[nazwa])
        self.odswiez()

    def _wypelnij_rodzaje(self, pozycje):
        self.lista_rodzajow.clear()
        for kod, nazwa, opis in pozycje:
            self.lista_rodzajow.addItem(nazwa, kod)
            self.lista_rodzajow.setItemData(self.lista_rodzajow.count() - 1, opis, QtCore.Qt.ItemDataRole.ToolTipRole)
        dodaj_rysunki(self.lista_rodzajow, miniatury.rodzajow(kod for kod, _, _ in pozycje))
        self.lista_rodzajow.setCurrentIndex(max(0, self.lista_rodzajow.findData(self.stan.kod)))

    def odswiez(self):
        """Podgląd, wyniki i uwagi; nie dotyka dokumentu."""
        self._pokaz_wlasciwe_pola()
        self._odswiez_dobor()
        self.widoki.button(POSTACIE.index(self.stan.postac)).setChecked(True)
        istnieje = self.stan.obiekt_istnieje()
        self.przycisk_glowny.setText(self._skrocona(T("Edytujesz: {0}").format(self.stan.obiekt.Label)) if istnieje else T("Utwórz uszczelkę"))
        self.przycisk_glowny.setEnabled(not istnieje)
        opis = next((o for p in grupy().values() for k, _, o in p if k == self.stan.kod), "")
        self.opis_rodzaju.setText(opis)
        self.opis_zrodla.setText(self._opis_zrodla())
        try:
            self._pokaz_projekt()
        except BLEDY as blad:
            self.pokaz_komunikat(f"■ {blad}", "blad")
            self.przycisk_glowny.setEnabled(False)

    def _skrocona(self, tekst):
        """Długa nazwa obiektu nie może rozpychać panelu."""
        return self.przycisk_glowny.fontMetrics().elidedText(tekst, QtCore.Qt.TextElideMode.ElideRight, 230)

    def _opis_zrodla(self):
        if not self.stan.zrodlo:
            return T("Brak powiązania z modelem. Wymiary pochodzą z pól poniżej.")
        obj, elementy = self.stan.zrodlo
        return T("Powiązano z: {0} {1}").format(obj.Label, ', '.join(e for e in elementy if e))

    def _pokaz_projekt(self):
        projekt = self.stan.projekt()
        kolory = rysunek.JASNY if self.barwy["nazwa"] == "jasny" else rysunek.CIEMNY
        self._pokaz_podpory(projekt)
        if projekt:
            self.podglad.pokaz(rysunek.dla_postaci(projekt, self.stan.postac, kolory))
            wyniki = [(klucz, n, f"{liczba(w, 3)} {T(j)}") for klucz, n, w, j in projekt.wyniki()]
            uwagi = [str(u) for u in projekt.uwagi(self.stan.postac)]
        else:
            wyniki, uwagi = self._pokaz_inne(kolory)
        if self.stan.obiekt_istnieje():
            # Obiekt zna to samo, co podgląd, a oprócz tego masę, pole docisku i odległość od otworów w modelu.
            wyniki += [("", *w.split(": ", 1)) for w in self.stan.obiekt.Wyniki[len(wyniki):]]
            uwagi = list(dict.fromkeys([*obiekty.uwagi_o_otworach(self.stan.obiekt), *uwagi]))
        self._pokaz_wyniki(wyniki)
        self.pokaz_komunikat("\n".join(uwagi) or T("● Kontrola geometrii i druku bez uwag."), "ok" if not uwagi else "")

    def _pokaz_podpory(self, projekt):
        rada = podpory.porada(projekt, DO_WYWINIECIA if self.stan.postac == DO_WYWINIECIA else DO_DRUKU) if projekt else self._porada_innych()
        self.stan_podpor.setText(T("▲ Potrzebne podpory. {0}").format(rada.opis) if rada.potrzebne else T("● Drukuje się bez podpór."))
        self.stan_podpor.setStyleSheet(f"color: {self.barwy['uwaga' if rada.potrzebne else 'ok']};")
        self.przycisk_podpor.setVisible(bool(rada.postac))

    def _porada_innych(self):
        """Uszczelki płaskie leżą na stole całe; w specjalnych decyduje przekrój."""
        if self.stan.rodzina != "specjalna":
            return podpory.Porada(False)
        w = wartosci(self.stan.wszystkie(), self.stan.dane)
        wisi = [n for n in tech.nawisy(specjalne.RODZAJE[self.stan.kod].przekroj(w), tech.Druk()) if not n.mostek]
        return podpory.Porada(bool(wisi), T("Zmień wymiary zaznaczone w uwagach niżej."))

    def _pokaz_inne(self, kolory):
        """Uszczelki płaskie i specjalne: rysunek z bryły albo z przekroju obrotu."""
        from .. import dokumentacja, plaskie
        w = wartosci(self.stan.wszystkie(), self.stan.dane)
        if self.stan.rodzina == "specjalna":
            r = specjalne.RODZAJE[self.stan.kod]
            self.podglad.pokaz(dokumentacja.przekroj_specjalnej(self.stan.kod, w, kolory))
            uwagi = obiekty.uwagi_rodzaju(self.stan.kod, w, obiekty.Projekt("prostokatny", self.stan.dane).druk, materialy.znajdz(w.material))
            wyniki = [(klucz, n, f"{liczba(x, 1)} {T(j)}") for klucz, n, x, j in (r.wyniki(w) if r.wyniki else ())]
            return wyniki, [str(u) for u in uwagi]
        if w.ksztalt_obrysu == obiekty.Z_MODELU:
            if not self.stan.obiekt_istnieje():
                return [], [T("○ Zaznacz ścianę pokrywy i naciśnij „Z zaznaczenia”.")]
            self.podglad.pokaz(dokumentacja.obrys_z_gory(self.stan.obiekt.Shape, kolory, obiekty.otwory_zrodla(self.stan.obiekt)))
            return [], list(self.stan.obiekt.Uwagi)
        bryla, uwagi = plaskie.zbuduj(w)
        self.podglad.pokaz(dokumentacja.obrys_z_gory(bryla, kolory))
        return [("", T("Objętość"), T("{0} mm³").format(liczba(bryla.Volume, 1)))], [str(u) for u in uwagi + plaskie.uwaga_o_docisku(w)]

    def _pokaz_wyniki(self, wyniki):
        from ..obliczenia import WZORY
        self.tabela.setRowCount(len(wyniki))
        for i, (klucz, nazwa, wartosc) in enumerate(wyniki):
            opis = WZORY.get(klucz)
            for kolumna, tekst in enumerate((T(nazwa), wartosc)):
                pozycja = QtWidgets.QTableWidgetItem(tekst)
                if opis:
                    pozycja.setToolTip(T("<p><b>{0}</b></p><p>Źródło: {1}</p><p>{2}</p>").format(T(opis.wzor), T(opis.zrodlo), T(opis.zakres)))
                self.tabela.setItem(i, kolumna, pozycja)

    def pokaz_komunikat(self, tekst, stan=""):
        barwa = {"blad": self.barwy["blad"], "ok": self.barwy["ok"]}.get(stan, self.barwy["tekst"])
        self.komunikat.setText(tekst)
        self.komunikat.setStyleSheet(f"color: {barwa};")

    def _odswiez_materialy(self):
        self.lista_materialow.wstaw(m["nazwa"] for m in materialy.wszystkie())
        self.lista_materialow.wybierz(self.stan.dane["material"])
        m = materialy.znajdz(self.stan.dane["material"])
        self.opis_materialu.setText(_skrot_materialu(m))

    # --- Zmiany wartości ---

    def _zmiana(self, parametr, wartosc):
        self.stan.dane[parametr.nazwa] = parametr.przytnij(wartosc)
        self.odswiez()
        self.zaplanuj()
        if parametr.nazwa == "dysza" and self.stan.dobor:
            self._zaplanuj_dobor()

    def _zmiana_rowka(self, parametr, wartosc):
        self.parametry_rowka[parametr.nazwa] = parametr.przytnij(wartosc)
        rowek = self._rowek_uszczelki()
        if rowek:
            self._w_transakcji(T("Uszczelki: zmiana rowka"), lambda: obiekty.ustaw(rowek, rowki.PARAMETRY, self.parametry_rowka))

    def zaplanuj(self):
        if self.stan.obiekt_istnieje():
            self.zegar.start()

    def _zastosuj(self):
        """Przelicza obiekt. Błędne wymiary zostawiają ostatnią dobrą bryłę."""
        if not self.stan.obiekt_istnieje():
            return
        try:
            self._sprawdz()
            self.stan.zapisz(self.stan.obiekt.Document)
        except BLEDY as blad:
            self.pokaz_komunikat(f"■ {blad}", "blad")
            return
        self._uzgodnij_mechanizm()
        self.odswiez()
        self._pokaz_blad_obiektu()

    def _sprawdz(self):
        projekt = self.stan.projekt()
        if projekt:
            projekt.uwagi(self.stan.postac)
            projekt.ulozenie(self.stan.postac)

    def _pokaz_blad_obiektu(self):
        if not self.stan.obiekt.isValid():
            self.pokaz_komunikat(f"■ {self.stan.obiekt.getStatusString()}", "blad")

    def _zmien_postac(self, postac):
        self.stan.postac = postac
        self.odswiez()
        self.zaplanuj()

    def _zmien_grupe(self, _numer):
        pozycje = grupy()[self.lista_grup.currentData()]
        self._ustaw_rodzaj(pozycje[0][0])

    def _zmien_rodzaj(self, _numer):
        self._ustaw_rodzaj(self.lista_rodzajow.currentData())

    def _ustaw_rodzaj(self, kod):
        if kod == self.stan.kod:
            return
        self.stan.zmien_rodzaj(kod)
        self.odswiez_wszystko()
        self.zaplanuj()

    def _wybierz_zastosowanie(self, numer):
        if numer < 1:
            return
        self.stan.zastosowanie(ZASTOSOWANIA[numer - 1])
        self.odswiez_wszystko()
        self.lista_zastosowan.setToolTip(f"<p>{T(ZASTOSOWANIA[numer - 1].opis)}</p>")

    def _zmien_material(self, nazwa):
        self.stan.dane["material"] = nazwa
        self.ustawienia.SetString("Material", nazwa)
        m = materialy.znajdz(nazwa) or {}
        # Zmierzony skurcz należy do materiału, więc przychodzi razem z nim.
        for klucz in ("skurcz_xy", "skurcz_z"):
            self.stan.dane[klucz] = m.get(klucz) or 0.0
            self.pola[klucz].ustaw(self.stan.dane[klucz])
        self.opis_materialu.setText(_skrot_materialu(m))
        self.odswiez()
        self.zaplanuj()

    def _wzmocnij(self):
        d = self.stan.dane
        d["grubosc_podstawy"] = round(d["grubosc_podstawy"] * 1.25, 2)
        if "grubosc_wargi" in d and "promien_przejscia" in d:
            d["promien_przejscia"] = max(d["promien_przejscia"], round(d["grubosc_wargi"] / 2, 2))
        self.odswiez_wszystko()
        self.zaplanuj()

    def _wykonaj(self, dzialanie):
        """Błąd użytkownika trafia do paska uwag, a nie do okna dialogowego."""
        try:
            return dzialanie()
        except BLEDY as blad:
            self.pokaz_komunikat(f"■ {blad}", "blad")
            return None

    def _w_transakcji(self, nazwa, dzialanie):
        dok = App.ActiveDocument
        dok.openTransaction(nazwa)
        try:
            wynik = dzialanie()
            dok.recompute()
            dok.commitTransaction()
            return wynik
        except Exception:
            dok.abortTransaction()
            raise

    def _edytor_materialow(self):
        from .okno_materialow import OknoMaterialow
        OknoMaterialow(self, self.stan.dane["material"]).exec()
        self._odswiez_materialy()
        self.odswiez()

    def _okno_probek(self):
        from .okno_probek import OknoProbek
        OknoProbek(self).exec()

    def _pomoc(self):
        from .okno_pomocy import OknoPomocy
        OknoPomocy(self).show()


def _skrot_materialu(m):
    if not m:
        return T("Tego profilu nie ma w bibliotece.")
    czesci = [m["twardosc"] or T("twardość nieznana"), f"E = {liczba(m['modul'], 1)} {T('MPa')}" if m.get("modul") else T("moduł nieznany"),
              f"{liczba(m['temperatura_dyszy'])} °C" if m.get("temperatura_dyszy") else "",
              T("do {0} mm³/s").format(liczba(m['przeplyw'], 1)) if m.get("przeplyw") else ""]
    return ", ".join(c for c in czesci if c)


class _Obserwator:
    """Zaznaczenie uszczelki w drzewie wczytuje ją do panelu."""

    def addSelection(self, dok, nazwa, _element, _punkt):
        obj = App.getDocument(dok).getObject(nazwa)
        panel = _panel
        if panel is None or not panel.isVisible() or not obiekty.jest_uszczelka(obj) or obj is panel.stan.obiekt:
            return
        # Zmiana okna w trakcie obsługi zaznaczenia potrafi zawiesić drzewo.
        QtCore.QTimer.singleShot(0, lambda: panel.wczytaj_obiekt(obj))


_obserwator = None


def pokaz_panel():
    global _panel, _obserwator
    okno = Gui.getMainWindow()
    if _panel is None:
        _panel = PanelUszczelek(okno)
        _obserwator = _Obserwator()
        Gui.Selection.addObserver(_obserwator)
    return pokaz_dok(_panel)


def ukryj_panel():
    if _panel is not None:
        _panel.hide()
