"""Góra panelu, taka sama jak w pozostałych dodatkach: tytuł, podpowiedzi,
wygląd, menu, tryb i szukanie."""

from PySide import QtCore, QtGui, QtWidgets

from .. import WERSJA, dobor
from ..jezyk import T, przycisk_jezyka
from ..sciezki import ikona
from ..zastosowania import ZASTOSOWANIA
from . import styl
from .kontrolki import Wybor, etykieta, przycisk, rzad, wskaz
from .stan import grupy
from .wyszukiwarka import Trafienie, Wyszukiwarka

PROSTY, ZAAWANSOWANY = "prosty", "zaawansowany"


class NaglowekPanelu:
    """Domieszka panelu. Korzysta z jego sekcji, pól i ustawień."""

    def _naglowek(self):
        znak = QtWidgets.QLabel()
        znak.setPixmap(QtGui.QIcon(ikona("uszczelki")).pixmap(30, 30))
        tytul = QtWidgets.QWidget()
        pion = QtWidgets.QVBoxLayout(tytul)
        pion.setContentsMargins(0, 0, 0, 0)
        pion.setSpacing(0)
        pion.addWidget(etykieta(T("Uszczelki"), "tytul"))
        pion.addWidget(etykieta(T("Z TPU do druku 3D · {0}").format(WERSJA), "podtytul"))
        gora = rzad(znak, tytul, *self._przyciski_naglowka())
        gora.layout().setStretch(1, 1)
        self.wybor_trybu = Wybor((
            (PROSTY, T("Prosty"), T("Wpisujesz pomiary z suwmiarki, a program dobiera resztę.")),
            (ZAAWANSOWANY, T("Zaawansowany"), T("Wszystkie rodzaje, wymiary, rowki, obliczenia i dokumentacja. Ustawienia z trybu prostego zostają."))),
            lambda klucz: self.ustaw_tryb(klucz == ZAAWANSOWANY))
        self.wyszukiwarka = Wyszukiwarka(self._spis_ustawien)
        ramka = QtWidgets.QWidget()
        uklad = QtWidgets.QVBoxLayout(ramka)
        uklad.setContentsMargins(10, 8, 10, 6)
        uklad.setSpacing(6)
        for w in (gora, self.wybor_trybu, self.wyszukiwarka):
            uklad.addWidget(w)
        return ramka

    def _przyciski_naglowka(self):
        self.dymki = przycisk("?", T("Włącza i wyłącza podpowiedzi po najechaniu myszą. Instrukcja jest w menu."), self._zapamietaj_dymki)
        self.dymki.setCheckable(True)
        self.dymki.setChecked(self.ustawienia.GetBool("Dymki", True))
        wyglad = przycisk(T("Wygląd"), T("Przełącza panel między jasnym i ciemnym."), self._zmien_wyglad)
        glowne = przycisk(T("Menu"), T("Gotowe zastosowania, próbki, materiały i instrukcja."), lambda: None)
        glowne.setMenu(self._menu(glowne))
        for p in (self.dymki, wyglad, glowne):
            p.setProperty("rola", "maly")
        return self.dymki, wyglad, przycisk_jezyka(), glowne

    def _polecenia_menu(self):
        """[(nazwa, podpowiedź, akcja)]; te same pozycje znajduje wyszukiwarka."""
        return [(T("Nowa uszczelka"), T("Zaczyna kolejną uszczelkę. Poprzednia zostaje w dokumencie."), self._nowa),
                (T("Próbki technologiczne…"), T("Zestawy próbek, przyrządy do prób i zapis wyników."), self._okno_probek),
                (T("Biblioteka materiałów…"), T("Profile filamentów: edycja, kopie, eksport i import."), self._edytor_materialow),
                (T("Instrukcja…"), T("Pierwsza uszczelka, druk z TPU, przyssawki, wzory i źródła."), self._pomoc)]

    def _menu(self, rodzic):
        menu = QtWidgets.QMenu(rodzic)
        menu.setToolTipsVisible(True)
        for nazwa, podpowiedz, akcja in self._polecenia_menu():
            pozycja = menu.addAction(nazwa)
            pozycja.setToolTip(f"<p>{podpowiedz}</p>")
            pozycja.triggered.connect(lambda *_, a=akcja: a())
        gotowe = menu.addMenu(T("Gotowe zastosowania"))
        gotowe.setToolTipsVisible(True)
        for numer, z in enumerate(ZASTOSOWANIA, 1):
            pozycja = gotowe.addAction(T(z.nazwa))
            pozycja.setToolTip(f"<p>{T(z.opis)}</p>")
            pozycja.triggered.connect(lambda *_, n=numer: self._gotowe_zastosowanie(n))
        return menu

    def _gotowe_zastosowanie(self, numer):
        self.ustaw_tryb(True)
        self.lista_zastosowan.setCurrentIndex(numer)
        self._wybierz_zastosowanie(numer)

    # --- Podpowiedzi i wygląd ---

    def _zapamietaj_dymki(self):
        wlaczone = self.dymki.isChecked()
        self.ustawienia.SetBool("Dymki", wlaczone)
        self.pokaz_komunikat(T("○ Podpowiedzi są włączone.") if wlaczone else T("○ Podpowiedzi są wyłączone. Włączysz je przyciskiem „?”."))

    def eventFilter(self, obiekt, zdarzenie):
        """Gasi dymki tylko w tym panelu; reszta FreeCAD zachowuje swoje."""
        return (zdarzenie.type() == QtCore.QEvent.Type.ToolTip and not self.dymki.isChecked() and isinstance(obiekt, QtWidgets.QWidget)
                and obiekt is not self.dymki and self.isAncestorOf(obiekt))

    def _zmien_wyglad(self):
        self.barwy = styl.przelacz_motyw()
        self.glowny.setStyleSheet(styl.arkusz(self.barwy))
        self.odswiez()

    # --- Tryb ---

    @property
    def jest_zaawansowany(self):
        return self.wybor_trybu.przyciski[ZAAWANSOWANY].isChecked()

    def ustaw_tryb(self, zaawansowany):
        self.wybor_trybu.ustaw(ZAAWANSOWANY if zaawansowany else PROSTY)
        self.ustawienia.SetBool("Zaawansowany", zaawansowany)
        self.odswiez()

    # --- Szukanie ---

    def _spis_ustawien(self):
        return [*self._spis_przypadkow(), *self._spis_pol(), *self._spis_rodzajow(), *self._spis_polecen()]

    def _spis_przypadkow(self):
        return [Trafienie(T(p.nazwa), T("Co uszczelniasz"), f"{T(p.opis)} {' '.join(T(q.etykieta) for q in p.parametry)}", lambda k=p.kod: self._otworz_przypadek(k))
                for p in dobor.PRZYPADKI.values()]

    def _spis_pol(self):
        wynik = []
        for klucz, sekcja in self.sekcje.items():
            wynik += [Trafienie(pole.etykieta.text(), T("Zaawansowany › {0}").format(sekcja.tytul), T(pole.parametr.podpowiedz), lambda k=klucz, p=pole: self._otworz_pole(k, p))
                      for pole in {**self.pola, **self.pola_rowka}.values() if sekcja.isAncestorOf(pole.kontrolka)]
        return wynik

    def _spis_rodzajow(self):
        return [Trafienie(nazwa, T("Rodzaj › {0}").format(grupa), opis, lambda k=kod: self._otworz_rodzaj(k)) for grupa, pozycje in grupy().items() for kod, nazwa, opis in pozycje]

    def _spis_polecen(self):
        return [Trafienie(nazwa.rstrip("…"), T("Polecenie"), opis, akcja) for nazwa, opis, akcja in [*self._polecenia_menu(), *self._polecenia_eksportu()]]

    def _otworz_przypadek(self, kod):
        self.lista_doboru.setCurrentIndex(self.lista_doboru.findData(kod))
        self._pokaz_element("dobor", self.lista_doboru)

    def _otworz_pole(self, klucz, pole):
        self.ustaw_tryb(True)
        cel = pole.kontrolka if not pole.kontrolka.isHidden() else self.sekcje[klucz].naglowek
        if cel is not pole.kontrolka:
            self.pokaz_komunikat(T("○ „{0}” nie ma znaczenia przy obecnych ustawieniach, więc jest ukryte.").format(pole.etykieta.text()))
        self._pokaz_element(klucz, cel)

    def _otworz_rodzaj(self, kod):
        self.ustaw_tryb(True)
        self._ustaw_rodzaj(kod)
        self._pokaz_element("rodzaj", self.lista_rodzajow)

    def _pokaz_element(self, klucz, element):
        self.sekcje[klucz].otworz()
        # Otwarta sekcja dostaje rozmiar dopiero po powrocie do pętli zdarzeń.
        QtCore.QTimer.singleShot(60, self, lambda: wskaz(self.obszar, element))
