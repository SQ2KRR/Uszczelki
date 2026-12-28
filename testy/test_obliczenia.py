"""Obliczenia konstrukcyjne, wywijanie i technologia."""

import math
import unittest

import pomoc  # noqa: F401 – ustawia ścieżki i folder danych
from uszczelki import obliczenia as O
from uszczelki import przekroje as P
from uszczelki import technologia as T
from uszczelki import wywijanie as W
from uszczelki.kontur import BladGeometrii
from uszczelki.projekt import DO_WYWINIECIA, Projekt


class TestZabudowa(unittest.TestCase):
    def setUp(self):
        self.o3 = P.rodzaj("o_ring").buduj()

    def test_rowek_czolowy(self):
        z = O.dobierz_zabudowe(O.OSIOWA, self.o3, 20, 80, 0, 0)
        self.assertAlmostEqual(z.glebokosc, 2.4)
        self.assertAlmostEqual(z.szerokosc * z.wysokosc_wolna * 0.8, self.o3.pole())

    def test_szczelina_zmniejsza_glebokosc_a_nie_zgniot(self):
        z = O.dobierz_zabudowe(O.OSIOWA, self.o3, 20, 80, 0, 0.3)
        self.assertAlmostEqual(z.glebokosc, 2.1)
        self.assertAlmostEqual(z.zgniot, 20)

    def test_rowek_w_walku(self):
        z = O.dobierz_zabudowe(O.W_WALKU, self.o3, 20, 80, 3, 0, walek=49.6, otwor=50)
        self.assertAlmostEqual(2 * z.promien_dna + 2 * z.wysokosc_wolna, 50)
        self.assertAlmostEqual(z.promien_podstawy * 1.03, z.promien_dna)
        self.assertAlmostEqual(z.wysokosc_po_naciagnieciu, 3 / math.sqrt(1.03))

    def test_rowek_w_otworze(self):
        z = O.dobierz_zabudowe(O.W_OTWORZE, self.o3, 20, 80, 2, 0, walek=20, otwor=20.4)
        self.assertAlmostEqual(z.promien_dna, 10 + 2.4)
        self.assertGreater(z.promien_podstawy, z.promien_dna)

    def test_istniejacy_rowek_jest_nadrzedny(self):
        z = O.dobierz_zabudowe(O.OSIOWA, self.o3, 20, 80, 0, 0, glebokosc=2.7, szerokosc=4)
        self.assertAlmostEqual(z.zgniot, 10)
        self.assertAlmostEqual(z.wypelnienie, self.o3.pole() / 10.8 * 100)

    def test_bez_rowka_zgniot_wynika_ze_szczeliny(self):
        z = O.dobierz_zabudowe(O.W_WALKU, self.o3, 20, 80, 0, 0, walek=30, otwor=35, bez_rowka=True)
        self.assertAlmostEqual(z.zgniot, (3 - 2.5) / 3 * 100)
        self.assertAlmostEqual(z.promien_dna, 15)

    def test_niemozliwe_zabudowy(self):
        for argumenty in ({"walek": 50, "otwor": 40}, {"walek": 20, "otwor": 40}, {"walek": 3, "otwor": 3.2}):
            with self.subTest(argumenty), self.assertRaises(BladGeometrii):
                O.dobierz_zabudowe(O.W_WALKU, self.o3, 20, 80, 3, 0, **argumenty)

    def test_ostrzega_o_przepelnieniu_i_zlym_zgniocie(self):
        z = O.dobierz_zabudowe(O.OSIOWA, self.o3, 45, 80, 0, 0, szerokosc=3.0)
        tresci = " ".join(u.tresc for u in O.ocen_zabudowe(z, O.STATYCZNA))
        self.assertIn("nie mieści się", tresci)
        self.assertIn("powyżej zakresu", tresci)

    def test_ruch_obrotowy_ma_ostrzezenie_i_predkosc(self):
        z = O.dobierz_zabudowe(O.W_OTWORZE, self.o3, 10, 80, 0, 0, walek=40, otwor=40.4)
        tresci = " ".join(u.tresc for u in O.ocen_zabudowe(z, O.OBROTOWA, 1000, 40))
        self.assertIn("eksperymentem", tresci)
        self.assertIn("2,09 m/s", tresci)


class TestWzory(unittest.TestCase):
    def test_sila_lindleya(self):
        self.assertAlmostEqual(O.sila_o_ringu(3, 20, 10), 10 * 3 * (1.25 * 0.2 ** 1.5 + 50 * 0.2 ** 6))
        self.assertIsNone(O.sila_o_ringu(3, 20, None))
        self.assertIsNone(O.sila_o_ringu(3, 45, 10))

    def test_sily_nie_ma_dla_innych_przekrojow(self):
        nazwy = [w[1] for w in Projekt("profil_d").wyniki()]
        self.assertNotIn("Szacowana siła docisku", nazwy)

    def test_kazdy_wzor_ma_zrodlo_jednostke_i_zakres(self):
        for klucz, w in O.WZORY.items():
            with self.subTest(klucz):
                self.assertTrue(all((w.wzor, w.jednostka, w.zrodlo, w.zakres, w.rodzaj)))

    def test_skurcz_jest_odwracalny(self):
        self.assertAlmostEqual(O.ze_skurczem(40, 1.5) * (1 - 0.015), 40)

    def test_faza_wejsciowa_wedlug_przekroju(self):
        self.assertEqual(O.dlugosc_fazy(1.5), 2.5)
        self.assertEqual(O.dlugosc_fazy(3.0, 20), 2.5)
        self.assertEqual(O.dlugosc_fazy(9.0), 6.0)


class TestWywijanie(unittest.TestCase):
    def setUp(self):
        self.d = P.rodzaj("profil_d").buduj()

    def test_podstawa_trafia_na_walek_z_zadanym_naciagiem(self):
        w = W.analizuj(self.d, 40, W.DO_WALKA, 5)
        m = self.d.momenty()
        self.assertAlmostEqual(w.promien_montazu, 20 + m.sv)
        self.assertAlmostEqual(w.promien_druku * 1.05, w.promien_montazu)

    def test_odksztalcenie_z_dlugosci_obwodu(self):
        """Porównanie z niezależnym przeliczeniem długości włókien przed i po."""
        w = W.analizuj(self.d, 40, W.DO_WALKA, 5)
        m = self.d.momenty()
        for u, v, eps in w.punkty:
            przed = w.promien_druku + (u - m.su)
            po = w.promien_montazu + (v - m.sv)
            self.assertAlmostEqual((po - przed) / przed * 100, eps, places=9)

    def test_moment_to_pochodna_energii(self):
        """Moment powrotny liczony numerycznie z energii pierścienia."""
        m, r = self.d.momenty(), 30.0

        def energia(fi):
            a, b = math.cos(fi) - 1, math.sin(fi)
            return 0.5 / r ** 2 * (m.iuu * a * a + m.ivv * b * b - 2 * m.iuv * a * b)

        h = 1e-5
        numerycznie = (energia(math.pi / 2 + h) - energia(math.pi / 2 - h)) / (2 * h)
        self.assertAlmostEqual(numerycznie, m.iuu / r ** 2, places=6)

    def test_wiekszy_pierscien_latwiej_ustalic(self):
        maly, duzy = (W.analizuj(self.d, d, naciag=5) for d in (20, 100))
        self.assertGreater(maly.naciag_wymagany, duzy.naciag_wymagany)
        self.assertGreater(maly.odksztalcenie_maks, duzy.odksztalcenie_maks)

    def test_o_ring_nie_ma_czym_sie_ustalic(self):
        w = W.analizuj(P.rodzaj("o_ring").buduj(), 40)
        self.assertTrue(math.isinf(w.naciag_wymagany))

    def test_za_mala_srednica_jest_odrzucana(self):
        with self.assertRaises(BladGeometrii):
            W.analizuj(self.d, 1)

    def test_wargi_do_srodka_ostrzegaja_o_falowaniu(self):
        p = Projekt("wargowy_2", {"zabudowa": O.W_OTWORZE, "srednica_walka": 40, "srednica_otworu": 40.4})
        self.assertIn("pofalować", " ".join(u.tresc for u in p.uwagi(DO_WYWINIECIA)))

    def test_model_nie_udaje_symulacji(self):
        self.assertIn("modelu geometrycznego", W.analizuj(self.d, 40).uwagi[0].tresc)


class TestTechnologia(unittest.TestCase):
    def test_minimum_zalezy_od_dyszy_i_warstwy(self):
        self.assertAlmostEqual(T.minimalna_grubosc(T.Druk(0.4), True), 0.42)
        self.assertAlmostEqual(T.minimalna_grubosc(T.Druk(0.8, 0.4), True), 0.82)
        self.assertAlmostEqual(T.minimalna_grubosc(T.Druk(0.4, 0.1), False), 0.2)

    def test_za_cienka_warga_to_blad(self):
        p = P.rodzaj("wargowy_1").buduj({"grubosc_wargi": 0.35, "grubosc_konca": 0.35})
        self.assertIn("błąd", [u.poziom for u in T.kontrola_druku(p, T.Druk(0.4))])
        self.assertNotIn("błąd", [u.poziom for u in T.kontrola_druku(p, T.Druk(0.2, 0.1))])

    def test_kropla_zamyka_sie_bez_mostka(self):
        dane = {"szerokosc": 14, "wysokosc": 14}
        kropla = P.rodzaj("komorowy").buduj(dane)
        plaska = P.rodzaj("komorowy").buduj({**dane, "obrys": "prostokąt", "ksztalt_komory": "zgodna ze ścianką"})
        self.assertEqual(T.nawisy(kropla, T.Druk()), [])
        self.assertIn("Strop bez podparcia", " ".join(u.tresc for u in T.kontrola_druku(plaska, T.Druk())))

    def test_d_odwrocone_drukuje_sie_plaska_strona_w_dol(self):
        p = P.rodzaj("profil_d_odwrocony").buduj()
        self.assertTrue(T.odwroc_do_druku(p))
        self.assertAlmostEqual(T.przekroj_do_druku(p).szerokosc_podstawy(), 4)

    def test_struktura_szczelna_jest_koncentryczna_i_pelna(self):
        u = T.ustawienia_procesu(T.Druk(), P.rodzaj("profil_d").buduj())
        self.assertEqual((u["sparse_infill_density"], u["internal_solid_infill_pattern"]), ("100%", "concentric"))
        self.assertGreaterEqual(int(u["wall_loops"]) * 2 * 0.42, 4)

    def test_struktura_miekka_ma_wypelnienie_i_zamkniete_dno(self):
        u = T.ustawienia_procesu(T.Druk(struktura=T.GABCZASTA, wypelnienie=22), P.rodzaj("prostokatny").buduj())
        self.assertEqual((u["sparse_infill_density"], u["sparse_infill_pattern"], u["wall_loops"]), ("22%", "gyroid", "2"))
        self.assertGreaterEqual(int(u["bottom_shell_layers"]) * 0.2, 0.8)


if __name__ == "__main__":
    unittest.main()
