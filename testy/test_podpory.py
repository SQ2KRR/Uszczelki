"""Porada o podporach: kiedy są potrzebne i czy rada naprawdę je usuwa."""

import unittest

import pomoc  # noqa: F401 – ustawia katalog danych
from uszczelki import dobor, podpory
from uszczelki import obliczenia as obl
from uszczelki.projekt import DO_DRUKU, DO_WYWINIECIA, Projekt
from uszczelki.przekroje import PRZEKROJE


def pierscien(kod, zabudowa, srednica=80.0):
    return Projekt(kod, {"zabudowa": zabudowa, "srednica": srednica, "srednica_walka": srednica, "srednica_otworu": srednica + 0.4})


class TestPorada(unittest.TestCase):
    def test_dobor_nigdy_nie_wymaga_podpor(self):
        kody = {r.kod for r in PRZEKROJE}
        for kod, przypadek in dobor.PRZYPADKI.items():
            for p in przypadek.parametry:
                for opcja in p.opcje:
                    try:
                        d = dobor.dobierz(kod, {p.nazwa: opcja})
                    except dobor.BladGeometrii:
                        continue
                    if d.kod in kody:
                        with self.subTest(kod, opcja=opcja):
                            self.assertFalse(podpory.porada(Projekt(d.kod, d.parametry)).potrzebne)

    def test_czolowe_poza_soczewka_stoja_same(self):
        potrzebuja = {r.kod for r in PRZEKROJE if podpory.porada(pierscien(r.kod, obl.OSIOWA)).potrzebne}
        self.assertEqual(potrzebuja, {"soczewkowy", "wargowy_osiowy"})

    def test_proponowane_ulozenie_usuwa_podpory(self):
        propozycje = 0
        for r in PRZEKROJE:
            for zabudowa in (obl.W_WALKU, obl.W_OTWORZE):
                p = pierscien(r.kod, zabudowa, 150.0)
                rada = podpory.porada(p, DO_DRUKU)
                self.assertEqual(bool(rada.opis), rada.potrzebne)
                if rada.postac:
                    propozycje += 1
                    with self.subTest(r.kod, zabudowa=zabudowa):
                        self.assertEqual(rada.postac, DO_WYWINIECIA)
                        self.assertFalse(podpory.porada(p, rada.postac).potrzebne)
        self.assertGreater(propozycje, 3)

    def test_warga_w_poprzek_odsyla_do_wargi_pod_czapke(self):
        rada = podpory.porada(pierscien("wargowy_1", obl.W_WALKU))
        self.assertTrue(rada.potrzebne)
        self.assertIn("Warga pod czapkę", rada.opis)


if __name__ == "__main__":
    unittest.main()
