"""Część panelu, która zamienia pomiary suwmiarką na gotową uszczelkę."""

from .. import dobor
from .kontrolki import Lista, Pole, etykieta, przycisk


class DoborZPomiarow:
    """Domieszka panelu. Korzysta z jego stanu i `_wykonaj`."""

    def _sekcja_doboru(self):
        s = self.sekcje["dobor"]
        self.lista_doboru = Lista()
        self.lista_doboru.setToolTip("<p>Co masz uszczelnić. Od tego zależy, które wymiary trzeba zmierzyć.</p>")
        for p in dobor.PRZYPADKI.values():
            self.lista_doboru.addItem(p.nazwa, p.kod)
        self.lista_doboru.currentIndexChanged.connect(self._pokaz_przypadek)
        self.opis_doboru, self.wynik_doboru = etykieta(""), etykieta("")
        s.dodaj_szeroko(self.lista_doboru)
        s.dodaj_szeroko(self.opis_doboru)
        # Wszystkie pola istnieją od razu, a zmiana przypadku tylko je przełącza:
        # wpisane pomiary nie giną przy zaglądaniu do innego przypadku.
        self.pomiary, self.pola_doboru = {}, {}
        for p in dobor.PRZYPADKI.values():
            self.pomiary[p.kod] = {q.nazwa: q.domyslna for q in p.parametry}
            self.pola_doboru[p.kod] = [self._pole_pomiaru(s, p.kod, q) for q in p.parametry]
        s.dodaj_szeroko(przycisk("Dobierz uszczelkę", "Ustawia rodzaj, przekrój i montaż według pomiarów. Zmienia bieżącą uszczelkę; kolejną "
                                 "zaczniesz przyciskiem „Nowa”.", self._dobierz, True))
        s.dodaj_szeroko(self.wynik_doboru)
        self._pokaz_przypadek()

    def _pole_pomiaru(self, sekcja, kod, parametr):
        pole = Pole(parametr, lambda p, wartosc: self.pomiary[kod].update({p.nazwa: p.przytnij(wartosc)}))
        pole.ustaw(parametr.domyslna)
        sekcja.dodaj_pole(pole)
        return pole

    def _pokaz_przypadek(self, _numer=0):
        wybrany = self.lista_doboru.currentData()
        self.opis_doboru.setText(dobor.PRZYPADKI[wybrany].opis)
        self.wynik_doboru.setText("")
        for kod, pola in self.pola_doboru.items():
            for pole in pola:
                pole.pokaz(kod == wybrany)

    def _dobierz(self):
        def dzialanie():
            kod = self.lista_doboru.currentData()
            d = dobor.dobierz(kod, self.pomiary[kod], float(self.stan.dane["dysza"].replace(",", ".")))
            self.stan.przyjmij_dobor(d)
            return d
        self.wynik_doboru.setText("")
        d = self._wykonaj(dzialanie)
        if not d:
            return
        self.lista_zastosowan.setCurrentIndex(0)
        self.odswiez_wszystko()
        self.wynik_doboru.setText("\n".join(d.opis))
        self.zaplanuj()
