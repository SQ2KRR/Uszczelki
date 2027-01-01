"""Część panelu, która zamienia pomiary suwmiarką na gotową uszczelkę.

W trybie prostym dobór liczy się sam po każdej zmianie pomiaru. W trybie
zaawansowanym robi to przycisk, żeby nie nadpisać ręcznych poprawek.
"""

from PySide import QtCore

from .. import dobor, przyssawki, zalezne
from ..jezyk import T
from ..panel_wspolny import dodaj_rysunki
from . import miniatury
from .kontrolki import Lista, Pole, etykieta, przycisk, rzad


class DoborZPomiarow:
    """Domieszka panelu. Korzysta z jego stanu i `_wykonaj`."""

    def _sekcja_doboru(self):
        s = self.sekcje["dobor"]
        self.lista_doboru = Lista()
        self.lista_doboru.setToolTip(T("<p>Co masz uszczelnić. Od tego zależy, które wymiary trzeba zmierzyć.</p>"))
        for p in dobor.PRZYPADKI.values():
            self.lista_doboru.addItem(T(p.nazwa), p.kod)
        dodaj_rysunki(self.lista_doboru, miniatury.przypadkow())
        self.lista_doboru.currentIndexChanged.connect(self._zmien_przypadek)
        self.opis_doboru, self.wynik_doboru, self.reczne_zmiany = etykieta(""), etykieta(""), etykieta("", "karta")
        self.zegar_doboru = QtCore.QTimer(self, singleShot=True, interval=250)
        self.zegar_doboru.timeout.connect(self._dobierz)
        s.dodaj_szeroko(self.reczne_zmiany)
        s.dodaj_szeroko(self.lista_doboru)
        s.dodaj_szeroko(self.opis_doboru)
        # Wszystkie pola istnieją od razu, a zmiana przypadku tylko je przełącza:
        # wpisane pomiary nie giną przy zaglądaniu do innego przypadku.
        self.pomiary, self.pola_doboru = {}, {}
        for p in dobor.PRZYPADKI.values():
            self.pomiary[p.kod] = {q.nazwa: q.domyslna for q in p.parametry}
            self.pola_doboru[p.kod] = [self._pole_pomiaru(s, p.kod, q) for q in p.parametry]
        self.przycisk_doboru = przycisk(T("Dobierz uszczelkę"), T("Ustawia rodzaj, przekrój i montaż według pomiarów. Zmienia bieżącą uszczelkę; "
                                                                  "kolejną zaczniesz przyciskiem „Nowa”."), self._dobierz, True)
        s.dodaj_szeroko(self.przycisk_doboru)
        s.dodaj_szeroko(self.wynik_doboru)
        self.przycisk_dzwigni = przycisk(T("Dodaj mechanizm napinający"), T("Dodaje do modelu wszystko, co napina przyssawkę: od cięgna po dźwignię i oś."),
                                         self._dodaj_dzwignie)
        self.przycisk_raczki = przycisk(T("Zamknij dźwignię"), T("Pokazuje rączkę opuszczoną albo podniesioną. Na wydruk nie ma to wpływu."), self._przestaw_raczke)
        self.przycisk_bez_dzwigni = przycisk(T("Usuń mechanizm"), T("Przyssawka ma teraz inne zakończenie, więc sztywne części do niej "
                                                                             "nie pasują."),
                                             self._usun_dzwignie)
        self.rzad_dzwigni = rzad(self.przycisk_dzwigni, self.przycisk_raczki, self.przycisk_bez_dzwigni)
        s.dodaj_szeroko(self.rzad_dzwigni)
        self._pokaz_przypadek()

    def _pole_pomiaru(self, sekcja, kod, parametr):
        pole = Pole(parametr, lambda p, wartosc: self._zmien_pomiar(kod, p, wartosc))
        pole.ustaw(parametr.domyslna)
        sekcja.dodaj_pole(pole)
        return pole

    def _zmien_pomiar(self, kod, parametr, wartosc):
        self.pomiary[kod][parametr.nazwa] = parametr.przytnij(wartosc)
        self._pokaz_przypadek()
        self._zaplanuj_dobor()

    def _zmien_przypadek(self, _numer=0):
        self._pokaz_przypadek()
        self._zaplanuj_dobor()

    def _zaplanuj_dobor(self):
        if not self.jest_zaawansowany:
            self.zegar_doboru.start()

    def _pokaz_przypadek(self):
        wybrany = self.lista_doboru.currentData()
        self.opis_doboru.setText(T(dobor.PRZYPADKI[wybrany].opis))
        self.wynik_doboru.setText("")
        niepotrzebne = dobor.ukryte_pomiary(wybrany, self.pomiary[wybrany])
        for kod, pola in self.pola_doboru.items():
            for pole in pola:
                pole.pokaz(kod == wybrany and pole.parametr.nazwa not in niepotrzebne)

    def _dobierz(self):
        def dzialanie():
            kod = self.lista_doboru.currentData()
            d = dobor.dobierz(kod, self.pomiary[kod], float(self.stan.dane["dysza"].replace(",", ".")))
            self.stan.przyjmij_dobor(d, kod, self.pomiary[kod])
            return d
        self.zegar_doboru.stop()
        self.wynik_doboru.setText("")
        d = self._wykonaj(dzialanie)
        if not d:
            return
        self.lista_zastosowan.setCurrentIndex(0)
        self.odswiez_wszystko()
        self.wynik_doboru.setText("\n".join(d.opis))
        self.zaplanuj()

    def _wczytaj_pomiary(self):
        """Pomiary zapisane w obiekcie wracają do pól, więc po miesiącu nadal widać, co było mierzone."""
        if not self.stan.dobor:
            return
        kod, pomiary = self.stan.dobor
        blokada = QtCore.QSignalBlocker(self.lista_doboru)
        self.lista_doboru.setCurrentIndex(self.lista_doboru.findData(kod))
        del blokada
        for pole in self.pola_doboru[kod]:
            nazwa = pole.parametr.nazwa
            self.pomiary[kod][nazwa] = pole.parametr.przytnij(pomiary.get(nazwa, pole.parametr.domyslna))
            pole.ustaw(self.pomiary[kod][nazwa])
        self._pokaz_przypadek()

    def _odswiez_dobor(self):
        prosty = not self.jest_zaawansowany
        self.przycisk_doboru.setVisible(not prosty)
        opis = self.stan.reczne_zmiany() if prosty else ""
        self.reczne_zmiany.setVisible(bool(opis))
        self.reczne_zmiany.setText(opis)
        czesci = zalezne.czesci_dzwigni(self.stan.obiekt) if self.stan.obiekt_istnieje() else []
        pasuja = self._z_dzwignia()
        self.przycisk_dzwigni.setVisible(pasuja and not czesci and self.stan.obiekt_istnieje())
        self.przycisk_raczki.setVisible(pasuja and bool(czesci))
        self.przycisk_raczki.setText(T("Podnieś dźwignię") if czesci and czesci[0].Zamknieta else T("Zamknij dźwignię"))
        self.przycisk_bez_dzwigni.setVisible(bool(czesci) and not pasuja)
        self.rzad_dzwigni.setVisible(bool(czesci) or pasuja and self.stan.obiekt_istnieje())

    def _z_dzwignia(self):
        return self.stan.kod == "przyssawka" and self.stan.dane["zakonczenie"] == przyssawki.DZWIGNIA

    # --- Sztywne części przyssawki ---

    def _dodaj_dzwignie_do_nowej(self):
        """Sama tarcza z trzpieniem do niczego nie służy, więc reszta zestawu powstaje razem z nią."""
        if self._z_dzwignia():
            self._dodaj_dzwignie()

    def _uzgodnij_mechanizm(self):
        """Zmiana trzpienia na cięgno albo z powrotem dokłada lub usuwa jedną część."""
        obj = self.stan.obiekt
        if self._z_dzwignia() and zalezne.czesci_dzwigni(obj) and zalezne.mechanizm_niepelny(obj):
            self._dodaj_dzwignie()

    def _dodaj_dzwignie(self):
        if self._wykonaj(lambda: self._dodaj_zalezny(T("dźwignia"), lambda: zalezne.utworz_dzwignie(self._istniejaca()))):
            self.odswiez()

    def _usun_dzwignie(self):
        self._wykonaj(lambda: self._w_transakcji(T("Uszczelki: usunięcie dźwigni"), lambda: zalezne.usun_dzwignie(self.stan.obiekt)))
        self.odswiez()

    def _przestaw_raczke(self):
        obj = self.stan.obiekt
        zamknieta = zalezne.czesci_dzwigni(obj)[0].Zamknieta
        self._wykonaj(lambda: self._w_transakcji(T("Uszczelki: położenie dźwigni"), lambda: zalezne.zamknij_dzwignie(obj, not zamknieta)))
        self.odswiez()
