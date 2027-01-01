"""Dobór z pomiarów: od suwmiarki do wymiarów uszczelki."""

import math
import unittest

from pomoc import JEST_FREECAD, generator, wymaga_freecad
from uszczelki import dobor as D
from uszczelki import obliczenia as O
from uszczelki import warga_osiowa as W
from uszczelki.kontur import BladGeometrii
from uszczelki.projekt import DO_DRUKU, Projekt
from uszczelki.przekroje import PRZEKROJE as _RODZAJE

if JEST_FREECAD:
    import uszczelki_api
    from uszczelki import nakladki, obiekty, rowki
    from uszczelki.parametry import wartosci
    from uszczelki.projekt import W_ZABUDOWIE

PRZEKROJE = {r.kod for r in _RODZAJE}
CZAPKA = {"dno_rowka": 58.4, "srednica_szyjki": 61.3, "srednica_czapki": 62.0, "szerokosc_rowka": 2.3}


def projekt(d):
    return Projekt(d.kod, d.parametry)


def bledy(d):
    return [str(u) for u in projekt(d).uwagi(DO_DRUKU) if u.poziom == "błąd"]


class TestCzapka(unittest.TestCase):
    """Osłona anteny ze stacji BS: rowek 2,3 mm, lity pierścień był za ciasny."""

    def test_wymiary_pierscienia(self):
        d = D.dobierz("czapka", CZAPKA)
        p = projekt(d)
        self.assertEqual((d.kod, d.parametry["uklad_warg"]), ("wargowy_osiowy", W.JEDNA))
        self.assertLessEqual(p.przekroj.szerokosc(), 2.1 + 1e-9)
        self.assertAlmostEqual(p.zabudowa.promien_dna * 2, 58.4, places=6)
        self.assertAlmostEqual(p.zabudowa.wysokosc_wolna, 1.8, places=6)
        self.assertGreater(p.praca_wargi.ugiecie, 0.35)
        self.assertGreater(p.praca_wargi.zapas, 0.3)
        self.assertNotRegex(" ".join(map(str, p.uwagi(DO_DRUKU))), "[■▲]")

    def test_nasada_przechodzi_pod_czapka(self):
        """Czapka wchodzi od strony nasady, więc ta nie może wystawać poza jej otwór."""
        d = D.dobierz("czapka", CZAPKA)
        p = projekt(d).przekroj
        lewa = max(v for u, v in p.obrys.lamana(4) if u < -p.szerokosc() / 2 + 0.3)
        self.assertLess(58.4 / 2 + lewa, 62.0 / 2 - 0.15)

    def test_docisk_zmienia_ugiecie(self):
        ugiecia = [projekt(D.dobierz("czapka", {**CZAPKA, "docisk": x})).praca_wargi.ugiecie for x in (D.LEKKI, D.NORMALNY, D.MOCNY)]
        self.assertEqual(ugiecia, sorted(ugiecia))
        self.assertGreater(ugiecia[2] - ugiecia[0], 0.2)

    def test_szeroki_rowek_dostaje_dwie_wargi(self):
        self.assertEqual(D.dobierz("czapka", {**CZAPKA, "szerokosc_rowka": 4.1}).parametry["uklad_warg"], W.DWIE)

    def test_zrozumiale_bledy(self):
        for zmiana, wzor in (({"uklad_warg": W.DWIE}, "potrzebuje rowka"), ({"dno_rowka": 60.6}, "za ciasno na wargę"),
                             ({"srednica_czapki": 61.0}, "muszą rosnąć"), ({"rodzaj_pierscienia": D.O_RING, "szerokosc_rowka": 1.2}, "za wąski na O-ring")):
            with self.subTest(zmiana), self.assertRaisesRegex(BladGeometrii, wzor):
                D.dobierz("czapka", {**CZAPKA, **zmiana})
        with self.assertRaisesRegex(BladGeometrii, "Nieznany przypadek"):
            D.dobierz("kapelusz")

    def test_kupny_o_ring_miesci_sie_w_zakresie(self):
        opis = " ".join(D.dobierz("czapka", CZAPKA).opis)
        self.assertIn("58 × 2 mm", opis)


class TestORing(unittest.TestCase):
    """Zwykły O-ring ma być pierwszy na liście i przyjmować wymiary z opakowania."""

    def test_jest_pierwszy_i_nazywa_sie_o_ring(self):
        pierwszy = next(iter(D.PRZYPADKI.values()))
        self.assertEqual(pierwszy.kod, "o_ring")
        self.assertTrue(pierwszy.nazwa.startswith("O-ring"))

    def test_wymiary_ze_sklepu(self):
        p = projekt(D.dobierz("o_ring", {"srednica_oringu": 40, "grubosc_sznura": 3}))
        d1, d2, _ = p.srednice()
        self.assertAlmostEqual(d1, 40)
        self.assertAlmostEqual(d2, 46)
        self.assertAlmostEqual(p.przekroj.wysokosc(), 2.7)
        self.assertAlmostEqual(p.przekroj.szerokosc(), 3)

    def test_pomiar_z_zewnatrz_daje_ten_sam_pierscien(self):
        self.assertEqual(D.dobierz("o_ring", {"srednica_oringu": 46, "mierzona_srednica": D.NA_ZEWNATRZ}).parametry, D.dobierz("o_ring").parametry)
        with self.assertRaisesRegex(BladGeometrii, "za gruby"):
            D.dobierz("o_ring", {"srednica_oringu": 6, "mierzona_srednica": D.NA_ZEWNATRZ})

    def test_podany_rowek_naprawde_pasuje(self):
        for sznur in (1.5, 3, 6):
            p = projekt(D.dobierz("o_ring", {"grubosc_sznura": sznur}))
            z = O.dobierz_zabudowe(O.OSIOWA, p.przekroj, 18, 80, 0, 0)
            self.assertAlmostEqual(z.zgniot, 18)
            self.assertIn(f"głęboki na {z.glebokosc:.1f} mm".replace(".", ","), " ".join(D.dobierz("o_ring", {"grubosc_sznura": sznur}).opis))

    def test_sciety_spod_trzyma_sie_stolu(self):
        """Pełny okrąg dawał ostrzeżenie o wąskiej pierwszej warstwie już przy domyślnych wymiarach."""
        def ostrzezenia(kod, **pomiary):
            return [str(u) for u in projekt(D.dobierz(kod, pomiary)).uwagi(DO_DRUKU) if "Pierwsza warstwa" in str(u)]
        for kod, pomiary in (("o_ring", {}), ("o_ring", {"grubosc_sznura": 2}), ("pokrywa", {"rodzaj_czolowej": D.O_RING}),
                             ("pokrywa_prostokatna", {"rodzaj_czolowej": D.O_RING})):
            with self.subTest(kod, **pomiary):
                self.assertEqual(ostrzezenia(kod, **pomiary), [])
        self.assertTrue(ostrzezenia("o_ring", spod_oringu=D.OKRAGLY))


class TestPozostale(unittest.TestCase):
    def test_domyslne_pomiary_nie_daja_bledow(self):
        for kod, przypadek in D.PRZYPADKI.items():
            for p in przypadek.parametry:
                for opcja in p.opcje or (p.domyslna,):
                    with self.subTest(kod, parametr=p.nazwa, opcja=opcja):
                        try:
                            d = D.dobierz(kod, {p.nazwa: opcja})
                        except BladGeometrii as blad:
                            # Rowek 2,3 mm jest za wąski na więcej warg, a przewód hamulcowy na korek; dobór ma to powiedzieć.
                            self.assertRegex(str(blad), "potrzebuje rowka|wybierz kapturek")
                            continue
                        self.assertTrue(d.opis)
                        if d.kod in PRZEKROJE:
                            self.assertEqual(bledy(d), [])

    def test_losowe_pomiary(self):
        """Każdy wynik mieści się w rowku i dotyka drugiej części albo jest błąd z opisem."""
        los, udane = generator(20261229), 0
        for _ in range(400):
            dno = los.uniform(8, 200)
            szyjka = dno + 2 * los.uniform(0.5, 5)
            w = {"dno_rowka": dno, "srednica_szyjki": szyjka, "srednica_czapki": szyjka + 2 * los.uniform(0.05, 0.6), "szerokosc_rowka": los.uniform(1.2, 9),
                 "docisk": los.choice((D.LEKKI, D.NORMALNY, D.MOCNY)), "rodzaj_pierscienia": los.choice((D.MIEKKA, D.O_RING))}
            with self.subTest(w):
                try:
                    d = D.dobierz("czapka", w)
                except BladGeometrii as blad:
                    self.assertGreater(len(str(blad)), 30)
                    continue
                udane += 1
                p = projekt(d)
                self.assertLess(p.przekroj.szerokosc(), w["szerokosc_rowka"])
                self.assertLess(p.zabudowa.wypelnienie, 100)
                self.assertGreater(p.zabudowa.wysokosc_po_naciagnieciu, p.zabudowa.wysokosc_wolna)
                self.assertEqual(bledy(d), [])
        self.assertGreater(udane, 250)

    def test_rowek_w_otworze(self):
        p = projekt(D.dobierz("otwor"))
        self.assertEqual(p.zabudowa_rodzaj, O.W_OTWORZE)
        self.assertAlmostEqual(2 * p.zabudowa.promien_dna, 43.6)
        self.assertGreater(p.praca_wargi.ugiecie, 0.3)

    def test_rowek_w_pokrywie(self):
        for rodzaj in (D.PROFIL_D, D.O_RING, D.KOMOROWY):
            with self.subTest(rodzaj):
                p = projekt(D.dobierz("pokrywa", {"rodzaj_czolowej": rodzaj}))
                d1, d2, dp = p.srednice()
                self.assertAlmostEqual(dp, 64)
                self.assertTrue(60 < d1 < d2 < 68)
                self.assertTrue(10 < p.zabudowa.zgniot < 30)
                self.assertLess(p.zabudowa.wypelnienie, 85.5)

    def test_dysza_i_warstwa(self):
        for dysza in (0.4, 0.6):
            with self.subTest(dysza):
                d = D.dobierz("czapka", CZAPKA, dysza)
                self.assertEqual(d.parametry["dysza"], f"{dysza:g}".replace(".", ","))
                warstwy = d.parametry["szerokosc"] / d.parametry["warstwa"]
                self.assertAlmostEqual(warstwy, round(warstwy), places=6)

    def test_krawedz_i_przewod(self):
        d = D.dobierz("blacha", {"grubosc_blachy": 1.0})
        self.assertAlmostEqual(d.parametry["grubosc_krawedzi_panelu"], 1.1)
        self.assertEqual(D.dobierz("przewod", {"rodzaj_przepustu": D.ZASLEPKA}).kod, "zaslepka")
        with self.assertRaisesRegex(BladGeometrii, "Powiększ otwór"):
            D.dobierz("przewod", {"srednica_kabla": 11.5})

    def test_korek_dlawika(self):
        luzy = [D.dobierz("dlawik", {"docisk": x}).parametry["luz_gwintu"] for x in (D.MOCNY, D.NORMALNY, D.LEKKI)]
        self.assertEqual(luzy, [-0.2, 0, 0.2])
        self.assertEqual(D.dobierz("dlawik").opis, ["Wystaje ze ścianki 5,6 mm, razem z przewodem."])
        self.assertIn("mogą wyjść niepełne", D.dobierz("dlawik", dysza=0.6).opis[-1])


@wymaga_freecad
class TestBryly(unittest.TestCase):
    def test_pierscien_lezy_w_rowku_i_dotyka_tylko_warga(self):
        for docisk in (D.LEKKI, D.NORMALNY, D.MOCNY):
            for kod, pomiary in (("czapka", CZAPKA), ("otwor", {})):
                with self.subTest(kod, docisk=docisk):
                    p = projekt(D.dobierz(kod, {**pomiary, "docisk": docisk}))
                    dolna, gorna = rowki.czesci_pokazowe(p, wartosci(rowki.PARAMETRY, {"promien_dna": 0.0}))
                    uszczelka = obiekty.bryla_uszczelki(p, W_ZABUDOWIE)
                    z_rowkiem, przeciwna = (dolna, gorna) if kod == "czapka" else (gorna, dolna)
                    self.assertLess(uszczelka.common(z_rowkiem).Volume, 1e-3 * uszczelka.Volume)
                    udzial = uszczelka.common(przeciwna).Volume / uszczelka.Volume
                    self.assertTrue(0.01 < udzial < 0.15, udzial)

    def test_api(self):
        self.assertEqual(set(uszczelki_api.przypadki_doboru()), set(D.PRZYPADKI))
        for kod in uszczelki_api.przypadki_doboru():
            with self.subTest(kod):
                d = uszczelki_api.dobierz(kod)
                self.assertTrue(uszczelki_api.bryla(d["kod"], d["parametry"], DO_DRUKU).isValid())
        with self.assertRaisesRegex(uszczelki_api.BladGeometrii, "srednica_czapy"):
            uszczelki_api.dobierz("czapka", {"srednica_czapy": 62})
        with self.assertRaisesRegex(uszczelki_api.BladGeometrii, "Nieznany przypadek"):
            uszczelki_api.dobierz("kapelusz", {"x": 1})

    def test_tasma_ma_objetosc_pola_razy_dlugosc(self):
        for dodatek in nakladki.DODATKI:
            with self.subTest(dodatek):
                d = D.dobierz("blacha", {"dodatek_nakladki": dodatek, "dlugosc_tasmy": 120})
                b = uszczelki_api.bryla(d.kod, d.parametry, DO_DRUKU)
                self.assertTrue(b.isValid())
                self.assertAlmostEqual(b.Volume / (projekt(d).przekroj.pole() * 120), 1, places=6)
                self.assertAlmostEqual(b.BoundBox.XLength, 120, places=4)
                self.assertAlmostEqual(b.BoundBox.ZMin, 0, places=4)

    def test_warga_po_prostokacie(self):
        b = uszczelki_api.bryla("wargowy_osiowy", {"ksztalt_drogi": "prostokąt", "dlugosc_konturu": 80, "szerokosc_konturu": 60, "promien_konturu": 10})
        gabaryt = b.optimalBoundingBox(False)
        self.assertAlmostEqual(gabaryt.XLength, 80 + 2 * 2.2, places=2)
        self.assertAlmostEqual(gabaryt.ZLength, 2.1, places=3)

    def test_stozek_przepustu_konczy_sie_szczytem(self):
        b = uszczelki_api.bryla("przepust_stopniowany", {"srednica_najwieksza": 7, "srednica_najmniejsza": 3, "liczba_stopni": 3, "wysokosc_stopnia": 5})
        self.assertAlmostEqual(b.BoundBox.ZMax, 8.5 + 15 + 1.5 + math.sqrt(2) * 0.9, places=3)


if __name__ == "__main__":
    unittest.main()
