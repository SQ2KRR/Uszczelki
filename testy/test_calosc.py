"""Spójność dodatku: wersje, nazwy, widoczność pól, dokumentacja i API."""

import ast
import os
import re
import tempfile
import unittest

from pomoc import JEST_FREECAD, KATALOG, wymaga_freecad
from uszczelki import WERSJA, plaskie_opis, rysunek, widocznosc
from uszczelki import obliczenia as obl
from uszczelki import przekroje as P
from uszczelki.projekt import PARAMETRY_WSPOLNE, POSTACIE, Projekt

if JEST_FREECAD:
    import FreeCAD as App
    import uszczelki_api
    from uszczelki import dokumentacja, obiekty


def pliki_pythona():
    for katalog, _, pliki in os.walk(KATALOG):
        for nazwa in pliki:
            if nazwa.endswith(".py"):
                yield os.path.join(katalog, nazwa)


class TestSpojnosc(unittest.TestCase):
    def test_wersja_jest_wszedzie_taka_sama(self):
        with open(os.path.join(KATALOG, "package.xml"), encoding="utf-8") as plik:
            self.assertEqual(re.search(r"<version>([^<]+)</version>", plik.read()).group(1), WERSJA + ".0")
        # Paczka instalacyjna nie ma strony README, bo jej baner i odnośniki działają tylko na GitHubie.
        strona = ("README.md",) if os.path.exists(os.path.join(KATALOG, "README.md")) else ()
        for nazwa in (*strona, "CHANGELOG.md", "STAN_PROJEKTU.md", "dokumentacja/INSTRUKCJA.md"):
            with open(os.path.join(KATALOG, nazwa), encoding="utf-8") as plik:
                self.assertIn(WERSJA, plik.read(), nazwa)

    def test_identyfikatory_bez_polskich_znakow(self):
        for sciezka in pliki_pythona():
            with open(sciezka, encoding="utf-8") as plik:
                drzewo = ast.parse(plik.read())
            for wezel in ast.walk(drzewo):
                for pole in ("id", "name", "attr", "arg"):
                    nazwa = getattr(wezel, pole, None)
                    if isinstance(nazwa, str):
                        self.assertTrue(nazwa.isascii(), f"{sciezka}: {nazwa}")

    def test_brak_polaczen_z_siecia(self):
        for sciezka in pliki_pythona():
            if "testy" in sciezka:
                continue
            with open(sciezka, encoding="utf-8") as plik:
                self.assertNotRegex(plik.read(), r"^\s*(import|from) (urllib|requests|socket|http)\b", sciezka)

    def test_ikony_istnieja(self):
        for nazwa in ("uszczelki", "uszczelka", "plaska", "przepust", "przyssawka", "rowek", "probki", "materialy"):
            self.assertTrue(os.path.isfile(os.path.join(KATALOG, "ikony", nazwa + ".svg")))


class TestWidocznosc(unittest.TestCase):
    def test_nazwy_w_regulach_istnieja(self):
        znane = {p.nazwa for p in PARAMETRY_WSPOLNE} | {p.nazwa for p in plaskie_opis.PARAMETRY}
        for zabudowa in obl.ZABUDOWY:
            for ksztalt in ("okrąg", "prostokąt", "kontur z modelu", "wielokąt", "owal"):
                d = {"zabudowa": zabudowa, "ksztalt_drogi": ksztalt, "ksztalt_obrysu": ksztalt, "bez_rowka": True, "glebokosc_rowka": 1}
                self.assertEqual(widocznosc.ukryte(d) - znane, set())

    def test_srednica_walka_tylko_dla_zabudowy_promieniowej(self):
        self.assertIn("srednica_walka", widocznosc.ukryte({"zabudowa": obl.OSIOWA, "ksztalt_drogi": "okrąg"}))
        self.assertNotIn("srednica_walka", widocznosc.ukryte({"zabudowa": obl.W_WALKU, "ksztalt_drogi": "okrąg"}))


class TestRysunki(unittest.TestCase):
    def test_kazdy_przekroj_we_wszystkich_postaciach(self):
        import xml.etree.ElementTree as ET
        for r in P.PRZEKROJE:
            for zabudowa in (obl.OSIOWA, obl.W_WALKU, obl.W_OTWORZE):
                p = Projekt(r.kod, {"zabudowa": zabudowa, "srednica": 80, "srednica_walka": 99, "srednica_otworu": 100})
                for postac in POSTACIE:
                    if postac == POSTACIE[3] and p.wywiniecie is None:
                        continue
                    with self.subTest(r.kod, zabudowa=zabudowa, postac=postac):
                        ET.fromstring(rysunek.dla_postaci(p, postac))


@wymaga_freecad
class TestApiIDokumentacja(unittest.TestCase):
    def setUp(self):
        self.dok = App.newDocument("Api", hidden=True)

    def tearDown(self):
        App.closeDocument(self.dok.Name)

    def test_wszystkie_rodzaje_przez_api(self):
        for kod in uszczelki_api.rodzaje():
            if kod == "plaska_z_konturu":
                continue
            with self.subTest(kod):
                self.assertTrue(uszczelki_api.bryla(kod).isValid())
                self.assertTrue(uszczelki_api.opis_parametrow(kod))

    def test_literowka_w_parametrze(self):
        with self.assertRaisesRegex(uszczelki_api.BladGeometrii, "srednca"):
            uszczelki_api.utworz(self.dok, "o_ring", {"srednca": 3})
        with self.assertRaisesRegex(uszczelki_api.BladGeometrii, "czołowa"):
            uszczelki_api.oblicz("o_ring", {"zabudowa": "czolowa"})
        with self.assertRaisesRegex(uszczelki_api.BladGeometrii, "od 0 do"):
            uszczelki_api.bryla("profil_d", {"zgniot": -5})

    def test_przyklad_z_dokumentacji(self):
        """Uruchamia blok kodu z API.md, żeby przykład nie zestarzał się po cichu."""
        with open(os.path.join(KATALOG, "dokumentacja", "API.md"), encoding="utf-8") as plik:
            bloki = re.findall(r"```python\n(.*?)```", plik.read(), re.S)
        self.assertGreaterEqual(len(bloki), 3)
        for nr, blok in enumerate(bloki):
            with self.subTest(nr):
                exec(compile(blok, f"API.md blok {nr}", "exec"), {"App": App, "dokument": self.dok})
        self.dok.recompute()
        self.assertEqual([o.Label for o in self.dok.Objects if not o.isValid()], [])

    def test_karta_techniczna(self):
        u = obiekty.utworz_profilowa(self.dok, "o_ring", {"srednica": 40})
        s = obiekty.utworz_specjalna(self.dok, "przepust")
        p = obiekty.utworz_plaska(self.dok, "plaska_kolnierzowa")
        self.dok.recompute()
        for obj in (u, s, p):
            k = dokumentacja.karta(obj)
            html = dokumentacja.tresc_html(k)
            self.assertIn("nie zastępuje fabrycznego", html)
            self.assertTrue(k.wyniki and k.rysunki and k.material)
            sciezka = dokumentacja.zapisz_svg(os.path.join(tempfile.mkdtemp(), "k.svg"), k)
            self.assertGreater(os.path.getsize(sciezka), 1000)
        wzory = [w[0] for w in dokumentacja.karta(u).wzory]
        self.assertIn("Siła docisku O-ringu", wzory)


@wymaga_freecad
class TestPrzyklady(unittest.TestCase):
    def test_przyklady_otwieraja_sie_i_przeliczaja(self):
        katalog = os.path.join(KATALOG, "przyklady")
        pliki = sorted(p for p in os.listdir(katalog) if p.endswith(".FCStd"))
        self.assertEqual(len(pliki), 14)
        for nazwa in pliki:
            with self.subTest(nazwa):
                # Przykłady zostają w wersji, która je zapisała, więc sprawdzają też zgodność wsteczną.
                self.assertRegex(nazwa, r"-\d+\.\d\.FCStd$")
                dok = App.openDocument(os.path.join(katalog, nazwa), True)
                try:
                    objetosci = {o.Name: o.Shape.Volume for o in dok.Objects if hasattr(o, "Shape")}
                    for o in dok.Objects:
                        o.touch()
                    dok.recompute()
                    for o in dok.Objects:
                        self.assertTrue(o.isValid(), f"{o.Label}: {o.getStatusString()}")
                        if o.Name in objetosci:
                            self.assertAlmostEqual(o.Shape.Volume, objetosci[o.Name], places=2)
                        self.assertFalse([u for u in getattr(o, "Uwagi", []) if u.startswith("■")])
                finally:
                    App.closeDocument(dok.Name)


if __name__ == "__main__":
    unittest.main()
