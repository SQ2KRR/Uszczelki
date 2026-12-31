"""Tłumaczenia: komplet zdań, zgodne pola i liczby oraz panel w każdym języku."""

import os
import re
import sys
import unittest
from collections import Counter
from contextlib import contextmanager
from unittest import mock

from pomoc import JEST_FREECAD, KATALOG, wymaga_freecad
from uszczelki import jezyk

sys.path.insert(0, os.path.join(KATALOG, "narzedzia"))
import zbierz_teksty as zbieracz  # noqa: E402

if JEST_FREECAD:
    import FreeCAD as App

JEST_OKNO = JEST_FREECAD and App.GuiUp
JEZYKI = ("en", "ru")


def _pola(tekst):
    return Counter(re.findall(r"\{[^}]*\}|</?[a-z]+>|[●○▲■←→]", tekst))


def _liczby(tekst):
    bez_pol = re.sub(r"\{[^}]*\}", "", tekst).replace(",", ".")
    return Counter(re.findall(r"\d+(?:\.\d+)?", bez_pol))


class _Rejestr(dict):
    """Zapamiętuje teksty, o które pytał interfejs, a których nie ma w tłumaczeniu."""

    def __init__(self, dane):
        super().__init__(dane)
        self.braki = set()

    def get(self, klucz, domyslna=None):
        if klucz not in self:
            self.braki.add(klucz)
        return super().get(klucz, domyslna)


@contextmanager
def w_jezyku(kod):
    """Przełącza język na czas testu; w programie zmienia się dopiero po ponownym uruchomieniu."""
    dawny, dawna = os.environ.get("SQ2KRR_JEZYK"), jezyk.katalog
    rejestr = _Rejestr(dawna(kod))
    os.environ["SQ2KRR_JEZYK"], jezyk.katalog = kod, lambda _kod: rejestr
    jezyk.jezyk.cache_clear()
    try:
        yield rejestr
    finally:
        os.environ["SQ2KRR_JEZYK"], jezyk.katalog = dawny, dawna
        jezyk.jezyk.cache_clear()


class TestPliki(unittest.TestCase):
    def test_te_same_zdania_w_obu_jezykach(self):
        self.assertEqual(set(zbieracz.tlumaczenie("en")), set(zbieracz.tlumaczenie("ru")))
        self.assertGreater(len(zbieracz.tlumaczenie("en")), 1400)

    def test_kazdy_tekst_z_kodu_ma_tlumaczenie(self):
        for kod in JEZYKI:
            znane = zbieracz.tlumaczenie(kod)
            self.assertEqual([t for t in zbieracz.z_kodu() if zbieracz.do_tlumaczenia(t) and t not in znane], [], kod)

    def test_pola_i_liczby_sie_zgadzaja(self):
        """Zgubione {0} wywróciłoby komunikat, a zmieniona liczba dałaby złą radę."""
        for kod in JEZYKI:
            for zrodlo, wynik in zbieracz.tlumaczenie(kod).items():
                with self.subTest(kod, zrodlo=zrodlo):
                    self.assertEqual(_pola(zrodlo), _pola(wynik))
                    self.assertEqual(_liczby(zrodlo), _liczby(wynik))
                    self.assertEqual((zrodlo[:1] == " ", zrodlo[-1:] == " "), (wynik[:1] == " ", wynik[-1:] == " "))
                    self.assertNotRegex(wynik, "[ąćęłńśźż]")

    def test_zapis_liczb(self):
        from uszczelki.uwagi import liczba
        for kod, zapis in (("pl", "4,75"), ("ru", "4,75"), ("en", "4.75")):
            with w_jezyku(kod):
                self.assertEqual(liczba(4.75), zapis)

    def test_komunikat_w_trzech_jezykach(self):
        from uszczelki import przyssawki
        from uszczelki.kontur import BladGeometrii
        from uszczelki.parametry import wartosci
        w = wartosci(przyssawki.PARAMETRY, {"zakonczenie": przyssawki.BOCZNE, "srednica_przyssawki": 16, "srednica_szyjki": 6})
        for kod, poczatek in (("pl", "Gniazdo rurki"), ("en", "The tube socket"), ("ru", "Гнездо трубки")):
            with w_jezyku(kod), self.assertRaisesRegex(BladGeometrii, poczatek):
                przyssawki.przekroj(w)

    def test_podpisy_rysunkow(self):
        """Podpis taki sam jak polski znaczy, że ktoś zapomniał go przetłumaczyć."""
        from uszczelki import rysunek
        from uszczelki import obliczenia as obl
        from uszczelki.projekt import POSTACIE, Projekt
        from uszczelki.przekroje import PRZEKROJE

        def podpisy():
            wynik = set()
            for r in PRZEKROJE:
                p = Projekt(r.kod, {"zabudowa": obl.W_WALKU, "srednica_walka": 150.0, "srednica_otworu": 150.4})
                for postac in POSTACIE:
                    wynik |= set(re.findall(r">([^<>]*[A-Za-zą-ż]{4}[^<>]*)</text>", rysunek.dla_postaci(p, postac)))
            return wynik
        polskie = podpisy()
        self.assertGreater(len(polskie), 5)
        for kod in JEZYKI:
            with self.subTest(kod), w_jezyku(kod):
                self.assertEqual(polskie & podpisy(), set())

    def test_dobor_nie_zalezy_od_jezyka(self):
        """Do projektu trafiają polskie nazwy, więc plik otworzy się tak samo wszędzie."""
        from uszczelki import dobor
        oczekiwane = {kod: dobor.dobierz(kod).parametry for kod in dobor.PRZYPADKI}
        for kod_jezyka in JEZYKI:
            with w_jezyku(kod_jezyka):
                self.assertEqual({kod: dobor.dobierz(kod).parametry for kod in dobor.PRZYPADKI}, oczekiwane)


@wymaga_freecad
class TestDane(unittest.TestCase):
    def test_tabele_maja_tlumaczenie(self):
        for kod in JEZYKI:
            self.assertEqual(zbieracz.braki(kod), [])


@unittest.skipUnless(JEST_OKNO, "wymaga okna FreeCAD")
class TestPanel(unittest.TestCase):
    def _nieprzetlumaczone(self, rejestr):
        """Gotowe zdanie z wstawionymi liczbami i nazwy nadane przez użytkownika to nie braki."""
        wzory = [re.compile(re.sub(r"\\\{.*?\\\}", ".*?", re.escape(t)), re.S) for t in rejestr.values() if "{" in t]
        wartosci = set(rejestr.values())
        return sorted(t for t in rejestr.braki if zbieracz.do_tlumaczenia(t) and t not in wartosci and not any(w.fullmatch(t) for w in wzory))

    def _obejdz(self, panel):
        from uszczelki import dobor
        from uszczelki.gui.stan import grupy
        for zaawansowany in (False, True):
            panel.ustaw_tryb(zaawansowany)
            for kod in dobor.PRZYPADKI:
                panel.lista_doboru.setCurrentIndex(panel.lista_doboru.findData(kod))
                panel._dobierz()
        for pozycje in grupy().values():
            for kod, *_ in pozycje:
                panel._ustaw_rodzaj(kod)
        self.assertGreater(len(panel._spis_ustawien()), 80)

    def _napisy(self, panel):
        from PySide import QtWidgets
        for w in panel.findChildren(QtWidgets.QWidget):
            yield w.toolTip()
            if isinstance(w, (QtWidgets.QLabel, QtWidgets.QAbstractButton)):
                yield w.text()
            if isinstance(w, QtWidgets.QComboBox):
                yield from (w.itemText(i) for i in range(w.count()))

    def test_panel_i_okna(self):
        from uszczelki.gui import okno_materialow, okno_probek, panel
        import FreeCADGui as Gui
        for kod in JEZYKI:
            with self.subTest(kod), w_jezyku(kod) as rejestr:
                p = panel.PanelUszczelek(Gui.getMainWindow())
                try:
                    self._obejdz(p)
                    for okno in (okno_materialow.OknoMaterialow(p), okno_probek.OknoProbek(p)):
                        okno.deleteLater()
                    zostaly = {t for t in self._napisy(p) if re.search("[ąćęłńśźż]", t.replace("Język", ""))}
                    self.assertEqual(zostaly, set())
                    self.assertEqual(self._nieprzetlumaczone(rejestr), [])
                finally:
                    p.close()
                    p.deleteLater()

    def test_projekt_z_innego_jezyka(self):
        """Uszczelka utworzona po rosyjsku ma te same dane co polska i liczy się bez zmian."""
        from uszczelki import dokumentacja, obiekty, przyssawki
        objetosci = set()
        for kod in ("pl", *JEZYKI):
            dok = App.newDocument("Jezyk", hidden=True)
            try:
                with w_jezyku(kod):
                    u = obiekty.utworz_specjalna(dok, "przyssawka", {"zakonczenie": przyssawki.BOCZNE})
                    dok.recompute()
                    self.assertTrue(u.isValid())
                    karta = dokumentacja.tresc_html(dokumentacja.karta(u))
                self.assertEqual(u.Zakonczenie, przyssawki.BOCZNE)
                self.assertEqual(kod == "pl", bool(re.search("[ąćęłńśźż]", karta)))
                objetosci.add(round(u.Shape.Volume, 3))
            finally:
                App.closeDocument(dok.Name)
        self.assertEqual(len(objetosci), 1)


class TestNazwy(unittest.TestCase):
    def test_dopisek_tylko_poza_polskim(self):
        for kod, nazwa in (("pl", "Uszczelki"), ("en", "Uszczelki (Seals and Gaskets)")):
            with self.subTest(kod), mock.patch.object(jezyk, "jezyk", return_value=kod):
                self.assertEqual(jezyk.nazwa_z_dopiskiem("Uszczelki"), nazwa)


if __name__ == "__main__":
    unittest.main()
