"""Rączki dźwigni: kształty, moletowanie, osie i skala ze średnicą przyssawki."""

import itertools
import unittest

from pomoc import JEST_FREECAD, wymaga_freecad, zwisajace
from uszczelki import dobor
from uszczelki import przyssawki as ps
from uszczelki.kontur import BladGeometrii
from uszczelki.parametry import wartosci

if JEST_FREECAD:
    import FreeCAD as App
    import Part
    from uszczelki import bryly_przyssawek as bp
    from uszczelki import specjalne

SREDNICE = (30, 40, 50, 80, 120, 200)


def z_doboru(srednica, **reszta):
    pomiary = {"zakonczenie": ps.DZWIGNIA, "srednica_przyssawki": srednica, **reszta}
    return wartosci(ps.PARAMETRY, dobor.dobierz("przyssawka", pomiary).parametry)


class TestProporcje(unittest.TestCase):
    def test_wszystko_rosnie_z_przyssawka(self):
        zestawy = [ps.proporcje_dzwigni(d) for d in SREDNICE]
        self.assertEqual([z["srednica_sworznia"] for z in zestawy], [3, 3, 4, 4, 5, 5])
        for nazwa in ("skok", "dlugosc_dzwigni", "otwor_zaczepu"):
            self.assertEqual([z[nazwa] for z in zestawy], sorted(z[nazwa] for z in zestawy), nazwa)

    def test_mechanizm_miesci_sie_od_trzech_centymetrow(self):
        """W 3.1 dźwignia 2,5 mm skoku nie wchodziła na przyssawkę 30 mm."""
        for srednica in SREDNICE:
            for os in (dobor.DO_SREDNICY, *dobor.OSIE):
                if srednica == 30 and os in ("4 mm", "5 mm"):
                    with self.assertRaisesRegex(BladGeometrii, "cieńszą oś"):
                        z_doboru(srednica, srednica_osi=os)
                    continue
                with self.subTest(srednica=srednica, os=os):
                    self.assertGreater(ps.mechanizm(z_doboru(srednica, srednica_osi=os)).szerokosc, 0)

    def test_wybrana_os_ma_pierwszenstwo(self):
        self.assertEqual(z_doboru(50, srednica_osi="5 mm").srednica_sworznia, 5)
        self.assertEqual(z_doboru(50).srednica_sworznia, 4)

    def test_opis_mowi_jaka_os_kupic(self):
        opis = " ".join(dobor.dobierz("przyssawka", {"zakonczenie": ps.DZWIGNIA, "srednica_przyssawki": 50}).opis)
        self.assertIn("śruba M4 × 30 z nakrętką samohamowną", opis)
        w = z_doboru(50, rodzaj_osi=ps.PRET)
        self.assertIn("pręt lub gwóźdź 4 mm ucięty na 22,5 mm", ps.opis_osi(w))
        self.assertLessEqual(ps.dlugosc_preta(w), ps.mechanizm(w).szerokosc - ps.ODBOJ_PRETA)


@wymaga_freecad
class TestRaczki(unittest.TestCase):
    def test_kazda_raczka_jest_jedna_bryla_bez_podpor(self):
        for ksztalt, chwyt in itertools.product(ps.RACZKI, ps.CHWYTY):
            # Moletowanie krzyżowe liczy się kilka sekund, a na dużej rączce jest tylko więcej tych samych rowków.
            for srednica in (30,) if chwyt == ps.KRZYZOWE else (30, 100):
                w = z_doboru(srednica, ksztalt_raczki=ksztalt, chwyt_raczki=chwyt)
                b = bp.do_druku(bp.DZWIGNIA, w)
                with self.subTest(ksztalt=ksztalt, chwyt=chwyt, srednica=srednica):
                    self.assertTrue(b.isValid())
                    self.assertEqual(len(b.Solids), 1)
                    self.assertAlmostEqual(b.BoundBox.ZMin, 0, places=6)
                    self.assertEqual(zwisajace(b), [])

    def test_moletowanie_jest_po_obu_stronach_i_nie_przecina_raczki(self):
        w = z_doboru(50, ksztalt_raczki=ps.PROSTA, chwyt_raczki=ps.KRZYZOWE)
        gladka, z_moletem = bp.dzwignia(w, z_moletem=False), bp.dzwignia(w)
        roznica = gladka.cut(z_moletem)
        self.assertLess(z_moletem.cut(gladka).Volume, 1e-3)
        dol = ps.mechanizm(w).pod_raczka
        self.assertAlmostEqual(roznica.BoundBox.ZMin, dol, places=3)
        self.assertAlmostEqual(roznica.BoundBox.ZMax, dol + w.srednica_sworznia + 1, places=3)
        srodek = Part.makeBox(200, 200, w.srednica_sworznia + 1 - 2 * 0.15 * 5 - 0.02, App.Vector(-100, -100, dol + 0.76))
        self.assertLess(roznica.common(srodek).Volume, 1e-3)

    def test_ruch_bez_kolizji(self):
        """Rączka nie trze o obudowę ani nie opiera się o tarczę przed zamknięciem."""
        for ksztalt, srednica in itertools.product(ps.RACZKI, (30, 50, 100)):
            w = z_doboru(srednica, ksztalt_raczki=ksztalt)
            m, obudowa = ps.mechanizm(w), bp.obudowa(w)
            tarcza, raczka = specjalne.zbuduj(specjalne.RODZAJE["przyssawka"], w), bp.dzwignia(w, z_moletem=False)
            for kat in (0, 15, 45, 70, 85, 90):
                w_ruchu = bp.przesunieta(bp._obrocona(raczka, kat - 90), App.Vector(0, 0, m.szczyt_obudowy + m.odleglosc(kat)))
                with self.subTest(ksztalt=ksztalt, srednica=srednica, kat=kat):
                    self.assertLess(w_ruchu.common(obudowa).Volume, 1e-3)
                    brzeg = tarcza.cut(Part.makeCylinder(ps.promien_szyjki(w) + 0.5, 100))
                    self.assertLess(w_ruchu.common(brzeg).Volume, 1e-3)


@wymaga_freecad
class TestOs(unittest.TestCase):
    def test_pret_wchodzi_z_jednej_strony_i_nie_wypada_z_drugiej(self):
        for srednica in SREDNICE:
            w = z_doboru(srednica, rodzaj_osi=ps.PRET)
            raczka, pret, d = bp.dzwignia(w, z_moletem=False), bp.sworzen(w), w.srednica_sworznia
            with self.subTest(srednica=srednica):
                self.assertLess(raczka.common(pret).Volume, 1e-3)
                polowa = ps.mechanizm(w).szerokosc / 2
                self.assertGreaterEqual(pret.BoundBox.YMin, -polowa - 1e-6)
                # Dalej w głąb pręt trafia na dno otworu, a z powrotem droga jest wolna.
                self.assertGreater(raczka.common(bp.przesunieta(pret, App.Vector(0, 0.5, 0))).Volume, 0.25 * d * d)
                self.assertLess(raczka.common(bp.przesunieta(pret, App.Vector(0, -3, 0))).Volume, 1e-3)

    def test_sruba_przechodzi_na_wylot(self):
        w = z_doboru(50)
        os = Part.makeCylinder(w.srednica_sworznia / 2 + 0.1, 200, App.Vector(0, -100, 0), App.Vector(0, 1, 0))
        self.assertLess(bp.dzwignia(w, z_moletem=False).common(os).Volume, 1e-3)

    def test_stary_projekt_ma_stara_raczke(self):
        """Bez nowych ustawień bryła musi być taka jak w 3.1."""
        w = wartosci(ps.PARAMETRY, {**ps.proporcje(50), "srednica_przyssawki": 50, "zakonczenie": ps.DZWIGNIA})
        b = bp.dzwignia(w)
        self.assertEqual((w.ksztalt_raczki, w.chwyt_raczki, w.rodzaj_osi, w.mocowanie), (ps.PROSTA, ps.GLADKI, ps.SRUBA, "bez rowka"))
        self.assertAlmostEqual(b.Volume, 8659.468, places=2)


if __name__ == "__main__":
    unittest.main()
