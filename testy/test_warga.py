"""Warga pod czapkę: kształt, praca i drukowalność. Bez FreeCAD."""

import unittest

import pomoc  # noqa: F401 – ustawia ścieżki i folder danych
from uszczelki import obliczenia as O
from uszczelki import przekroje as P
from uszczelki import technologia as T
from uszczelki import warga_osiowa as W
from uszczelki.kontur import BladGeometrii
from uszczelki.parametry import wartosci
from uszczelki.projekt import DO_DRUKU, DO_WYWINIECIA, Projekt
from uszczelki.rysunek import _przeciecia_poziome
from uszczelki.uklad import DO_SRODKA, NA_ZEWNATRZ, ustaw_przekroj

SZEROKOSCI = {W.JEDNA: 2.1, W.DWIE: 3.8, W.TRZY: 5.8, W.ROZCHYLONE: 3.6}
ROWEK = {"srednica_walka": 61.3, "srednica_otworu": 62.0, "glebokosc_rowka": 1.45, "szerokosc_rowka": 2.3}


def przekroj(**dane):
    return P.rodzaj("wargowy_osiowy").buduj(dane)


def szczeliny(p, z):
    """Długości przerw między materiałem w warstwie na wysokości z."""
    pasy = _przeciecia_poziome(p, z)
    return [nastepny[0] - pas[1] for pas, nastepny in zip(pasy, pasy[1:])]


class TestKsztalt(unittest.TestCase):
    def test_gabaryt_jest_dokladny(self):
        for uklad, b in SZEROKOSCI.items():
            for h in (1.75, 2.2, 3.4):
                with self.subTest(uklad, h=h):
                    p = przekroj(uklad_warg=uklad, szerokosc=b, wysokosc=h)
                    T.sprawdz_geometrie(p)
                    self.assertAlmostEqual(p.wysokosc(), h, places=4)
                    self.assertAlmostEqual(p.szerokosc(), b, places=6)
                    self.assertAlmostEqual(p.szerokosc_podstawy(), b, places=6)

    def test_rosnie_ze_stolu_bez_podpor(self):
        for uklad, b in SZEROKOSCI.items():
            for kierunek in (NA_ZEWNATRZ, DO_SRODKA):
                with self.subTest(uklad, kierunek=kierunek):
                    p = ustaw_przekroj(przekroj(uklad_warg=uklad, szerokosc=b), kierunek, 30)
                    self.assertEqual(T.nawisy(p, T.Druk(warstwa=0.15)), [])

    def test_szczelina_pod_warga_nie_sklei_sie_w_druku(self):
        p = ustaw_przekroj(przekroj(), NA_ZEWNATRZ, 30)
        for z in (0.7, 1.0, 1.5, 2.0):
            with self.subTest(z=z):
                przerwy = szczeliny(p, z)
                self.assertEqual(len(przerwy), 1)
                self.assertGreater(przerwy[0], 0.21)

    def test_warga_ma_stala_grubosc_w_kazdej_warstwie(self):
        p = ustaw_przekroj(przekroj(grubosc_wargi=0.45), NA_ZEWNATRZ, 30)
        for z in (0.8, 1.2, 1.6):
            us = sorted(q for pas in _przeciecia_poziome(p, z) for q in pas)
            self.assertAlmostEqual(us[-1] - us[-2], 0.45, delta=0.01)

    def test_za_waski_pierscien_ma_zrozumialy_blad(self):
        with self.assertRaisesRegex(BladGeometrii, "co najmniej 3,1 mm"):
            przekroj(uklad_warg=W.DWIE, szerokosc=2.1)
        with self.assertRaisesRegex(BladGeometrii, "brakuje miejsca"):
            przekroj(wysokosc=1.5)


class TestPraca(unittest.TestCase):
    def test_sila_zgodna_z_calka_energii(self):
        """Niezależnie: energia zginania i ściskania obwodu z linii ugięcia wspornika."""
        t, l, y, r, modul, n = 0.45, 1.65, 0.38, 31.0, 9.8, 4000
        energia = 0.0
        for i in range(n):
            x = (i + 0.5) / n
            krzywizna = 3 * y / l ** 2 * (1 - x)
            ugiecie = y * (3 * x * x - x ** 3) / 2
            energia += (modul / 0.75 * t ** 3 / 12 * krzywizna ** 2 + modul * t * (ugiecie / r) ** 2) / 2 * l / n
        # Dla układu liniowego F = 2U/y.
        self.assertAlmostEqual(W.sila_wargi(t, l, y, r, modul) / (2 * energia / y), 1, delta=0.01)

    def test_odksztalcenie_z_krzywizny(self):
        w = wartosci(W.PARAMETRY)
        p = W.praca(w, 2.2, 1.8, 31.0)
        l = W.dlugosc_wargi(w)
        self.assertAlmostEqual(p.odksztalcenie, 100 * (3 * 0.4 / l ** 2) * w.grubosc_wargi / 2, places=9)
        self.assertIsNone(p.sila)

    def test_warga_jest_duzo_miekksza_od_o_ringu(self):
        """Powód, dla którego powstała: ten sam rowek i materiał."""
        def docisk(kod, dane):
            wyniki = Projekt(kod, {"zabudowa": O.W_WALKU, **ROWEK, **dane}).wyniki()
            return next(w for _, n, w, _ in wyniki if n == "Docisk na całym obwodzie")
        self.assertGreater(docisk("o_ring", {"srednica_przekroju": 2.05}), 20 * docisk("wargowy_osiowy", {}))

    def test_wyniki_zamiast_zgniotu(self):
        nazwy = [n for _, n, _, _ in Projekt("wargowy_osiowy", ROWEK).wyniki()]
        self.assertIn("Ugięcie wargi", nazwy)
        self.assertNotIn("Zgniot", nazwy)

    def test_uwagi(self):
        def tresc(**dane):
            return " ".join(str(u) for u in Projekt("wargowy_osiowy", {**ROWEK, **dane}).uwagi(DO_DRUKU))
        self.assertNotRegex(tresc(warstwa=0.15), "[■▲]")
        self.assertIn("nie dotyka", tresc(wysokosc=1.75))
        self.assertIn("lity i twardy", tresc(grubosc_podstawy=1.4, wysokosc=2.3))
        self.assertIn("przesunięta w bok", tresc(wysokosc=2.05))
        self.assertIn("jedną ścieżkę dookoła", tresc())
        self.assertIn("Program tnący ją pominie", tresc(grubosc_wargi=0.3))
        self.assertIn("dowolną stroną", tresc(uklad_warg=W.ROZCHYLONE, szerokosc=3.6, szerokosc_rowka=3.8))

    def test_domyslnie_lezy_na_walku(self):
        p = Projekt("wargowy_osiowy")
        self.assertEqual((p.zabudowa_rodzaj, p.kierunek), (O.W_WALKU, NA_ZEWNATRZ))
        self.assertEqual(Projekt("wargowy_osiowy", {"zabudowa": O.W_OTWORZE}).kierunek, DO_SRODKA)

    def test_po_prostokacie_dalej_patrzy_w_bok(self):
        p = Projekt("wargowy_osiowy", {"ksztalt_drogi": "prostokąt"})
        self.assertEqual((p.zabudowa_rodzaj, p.kierunek), (O.SWOBODNA, NA_ZEWNATRZ))

    def test_nie_wywija_sie(self):
        p = Projekt("wargowy_osiowy")
        self.assertIsNone(p.wywiniecie)
        with self.assertRaisesRegex(BladGeometrii, "od razu w położeniu roboczym"):
            p.ulozenie(DO_WYWINIECIA)


class TestPolozenieDoDruku(unittest.TestCase):
    def test_pierscien_promieniowy_staje_na_szerszej_stronie(self):
        """Klin ma jedną stronę szerszą; kontrola i geometria muszą wybrać tę samą."""
        dane = {"zabudowa": O.W_WALKU, "srednica_walka": 50, "srednica_otworu": 50.6, "szerokosc": 5, "wysokosc": 4, "wysokosc_mniejsza": 2}
        p = Projekt("klinowy", dane)
        na_stole = T.przekroj_do_druku(p.przekroj_na_stole(False))
        geometria = ustaw_przekroj(*p.ulozenie(DO_DRUKU))
        self.assertAlmostEqual(geometria.szerokosc_podstawy(), na_stole.szerokosc_podstawy(), places=6)
        self.assertGreater(geometria.szerokosc_podstawy(), 3)

    def test_nakladka_z_garbem_bocznym_nie_jest_odwracana(self):
        """Po odwróceniu ma szersze oparcie, ale garb wisiałby w powietrzu."""
        p = P.rodzaj("krawedziowy").buduj({"dodatek_nakladki": "garb z boku"})
        self.assertFalse(T.odwroc_do_druku(p))
        self.assertTrue(all(n.mostek for n in T.nawisy(p, T.Druk())))

    def test_tasma_dostaje_obrzeze_a_pierscien_nie(self):
        przekroj_wargi = Projekt("wargowy_osiowy").przekroj_na_stole(False)
        self.assertNotIn("brim_width", T.ustawienia_procesu(T.Druk(), przekroj_wargi))
        self.assertEqual(T.ustawienia_procesu(T.Druk(), przekroj_wargi, obrzeze=True)["brim_width"], "3")
        tasma = Projekt("krawedziowy", {"ksztalt_drogi": "odcinek prosty"})
        self.assertIn("z obrzeżem", " ".join(u.tresc for u in tasma.uwagi()))


if __name__ == "__main__":
    unittest.main()
