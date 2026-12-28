"""Geometria przekrojów w czystym Pythonie."""

import math
import unittest

from pomoc import generator, losowe
from uszczelki import kontur as K
from uszczelki import przekroje as P
from uszczelki import technologia as T
from uszczelki.kontur import BladGeometrii


class TestKontur(unittest.TestCase):
    def test_momenty_okregu(self):
        m = K.Przekroj(K.okrag((2.0, 5.0), 3.0)).momenty()
        self.assertAlmostEqual(m.pole, math.pi * 9, places=9)
        self.assertAlmostEqual(m.su, 2.0, places=9)
        self.assertAlmostEqual(m.iuu, math.pi * 81 / 4, places=8)
        self.assertAlmostEqual(m.iuv, 0.0, places=8)

    def test_momenty_prostokata(self):
        m = P.rodzaj("prostokatny").buduj({"szerokosc": 6, "wysokosc": 2, "promien": 0}).momenty()
        self.assertAlmostEqual(m.pole, 12, places=9)
        self.assertAlmostEqual(m.iuu, 2 * 6 ** 3 / 12, places=8)
        self.assertAlmostEqual(m.ivv, 6 * 2 ** 3 / 12, places=8)

    def test_pole_d_to_prostokat_i_polelipsa(self):
        p = P.rodzaj("profil_d").buduj({"szerokosc": 4, "wysokosc": 5, "wysokosc_scianki": 2})
        self.assertAlmostEqual(p.pole(), 4 * 2 + math.pi * 2 * 3 / 2, places=8)

    def test_za_duzy_promien_jest_zmniejszany(self):
        p = P.rodzaj("prostokatny").buduj({"szerokosc": 4, "wysokosc": 2, "promien": 10})
        self.assertTrue(p.uwagi)
        self.assertAlmostEqual(p.szerokosc(), 4, places=6)

    def test_skalowanie_luku_daje_prawdziwe_polosie(self):
        luk = K.Luk((0, 0), (3, 0), (0, 3), 0.2, 1.1).przeksztalc(K.obrot(0.7)).przeksztalc(K.skalowanie(2, 0.5))
        self.assertAlmostEqual(luk.a[0] * luk.b[0] + luk.a[1] * luk.b[1], 0, places=9)

    def test_otwarty_kontur_jest_odrzucany(self):
        with self.assertRaises(BladGeometrii):
            K.Kontur([K.Odcinek((0, 0), (1, 0)), K.Odcinek((1, 0), (1, 1))])

    def test_wykrywa_samoprzeciecie(self):
        osemka = K.Kontur([K.Odcinek((0, 0), (3, 2)), K.Odcinek((3, 2), (3, 0)), K.Odcinek((3, 0), (0, 3)), K.Odcinek((0, 3), (0, 0))])
        self.assertIsNotNone(K.samoprzeciecie(K.Przekroj(osemka)))


class TestBiblioteka(unittest.TestCase):
    def test_nazwy_i_kody_sa_niepowtarzalne(self):
        self.assertEqual(len({r.kod for r in P.PRZEKROJE}), len(P.PRZEKROJE))
        self.assertEqual(len({r.nazwa for r in P.PRZEKROJE}), len(P.PRZEKROJE))

    def test_domyslne_wymiary_daja_zadany_gabaryt(self):
        for r in P.PRZEKROJE:
            with self.subTest(r.kod):
                p, d = r.buduj(), {q.nazwa: q.domyslna for q in r.parametry}
                T.sprawdz_geometrie(p)
                self.assertAlmostEqual(p.zakres()[2], 0, places=6)
                if "wysokosc" in d:
                    self.assertAlmostEqual(p.wysokosc(), d["wysokosc"], places=3)
                if "szerokosc" in d and r.grupa == P.PELNE:
                    self.assertAlmostEqual(p.szerokosc(), d["szerokosc"], places=3)

    def test_kazdy_przekroj_ma_wymiary_i_podpowiedzi(self):
        for r in P.PRZEKROJE:
            with self.subTest(r.kod):
                self.assertTrue(r.buduj().wymiary)
                self.assertTrue(all(len(p.podpowiedz) > 10 for p in r.parametry))

    def test_domyslne_wymiary_daja_sie_drukowac_dysza_04(self):
        for r in P.PRZEKROJE:
            with self.subTest(r.kod):
                bledy = [u for u in T.kontrola_druku(r.buduj(), T.Druk()) if u.poziom == "błąd"]
                self.assertEqual(bledy, [])

    def test_x_ring_ma_zadane_przewezenie(self):
        p = P.rodzaj("x_ring").buduj({"szerokosc": 5, "wysokosc": 5, "promien_platka": 1, "glebokosc_przewezenia": 0.6})
        lewy = max(u for u, v in p.obrys.lamana(8) if abs(v - 2.5) < 0.2 and u < 0)
        self.assertAlmostEqual(lewy, -2.5 + 0.6, places=3)

    def test_komora_zachowuje_scianki(self):
        for ksztalt in P.KSZTALTY_KOMORY:
            with self.subTest(ksztalt):
                p = P.rodzaj("komorowy").buduj({"ksztalt_komory": ksztalt, "obrys": "prostokąt"})
                self.assertGreaterEqual(K.najmniejsza_grubosc(p).wartosc, 1.2 - 0.02)

    def test_liczba_komor(self):
        for n in range(1, 9):
            p = P.rodzaj("wielokomorowy").buduj({"liczba_komor": n, "szerokosc": 30})
            self.assertEqual(len(p.komory), n)

    def test_losowe_wymiary_nie_wywracaja_programu(self):
        """Każdy zestaw daje poprawny przekrój albo zrozumiały błąd."""
        los, udane = generator(), 0
        for r in P.PRZEKROJE:
            for _ in range(60):
                dane = losowe(r.parametry, los)
                with self.subTest(r.kod, dane=dane):
                    try:
                        p = r.buduj(dane)
                        T.sprawdz_geometrie(p)
                    except BladGeometrii as blad:
                        self.assertGreater(len(str(blad)), 15)
                        continue
                    udane += 1
                    self.assertGreater(p.pole(), 0)
        self.assertGreater(udane, 60 * len(P.PRZEKROJE) * 0.6)


if __name__ == "__main__":
    unittest.main()
