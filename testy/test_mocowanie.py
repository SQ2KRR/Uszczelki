"""Szyjka przyssawki przechodząca przez płytkę i blokowana pierścieniem osadczym."""

import unittest

from pomoc import JEST_FREECAD, wymaga_freecad, zwisajace
from uszczelki import dobor, widocznosc
from uszczelki import pierscienie as pi
from uszczelki import przyssawki as ps
from uszczelki import technologia as tech
from uszczelki.kontur import BladGeometrii, samoprzeciecie
from uszczelki.parametry import wartosci

if JEST_FREECAD:
    import FreeCAD as App
    import Part
    from uszczelki import dokumentacja, specjalne

ROZMIARY = ((25, 4), (30, 4), (50, 4.75), (50, 6), (80, 10), (120, 15), (160, 20))


def z_doboru(zakonczenie, srednica, rurka, mocowanie=pi.PIERSCIEN_E, plytka=3.0):
    return wartosci(ps.PARAMETRY, dobor.dobierz("przyssawka", {
        "zakonczenie": zakonczenie, "srednica_przyssawki": srednica, "typowa_rurka": dobor.WLASNA, "srednica_rurki": rurka, "mocowanie": mocowanie,
        "grubosc_plytki": plytka}).parametry)


def warianty():
    for mocowanie in (pi.PIERSCIEN_E, pi.SEGER):
        for srednica, rurka in ROZMIARY:
            for zakonczenie in (ps.PRZYLACZE, ps.BOCZNE):
                if zakonczenie == ps.BOCZNE and (rurka > ps.NAJGRUBSZA_Z_BOKU or srednica < 30):
                    continue
                yield z_doboru(zakonczenie, srednica, rurka, mocowanie)


class TestPierscienie(unittest.TestCase):
    def test_szyjka_miesci_sie_w_zakresie_normy(self):
        """DIN 6799 podaje dla każdego pierścienia E zakres średnic wałka."""
        zakresy = {f"E {d:g} (DIN 6799)": (od, do) for d, od, do, *_ in pi._E}
        for szyjka in range(5, 30):
            p = pi.dobierz(pi.PIERSCIEN_E, szyjka)
            od, do = zakresy[p.nazwa]
            with self.subTest(szyjka=szyjka):
                self.assertTrue(od <= p.szyjka <= do)
                self.assertGreaterEqual((p.szyjka - p.rowek) / 2, pi.NAJPLYTSZY_E)
                self.assertLess(p.szyjka - szyjka, 1.01)

    def test_wymiary_z_norm(self):
        e, z = pi.dobierz(pi.PIERSCIEN_E, 7), pi.dobierz(pi.SEGER, 14)
        self.assertEqual((e.nazwa, e.szyjka, e.rowek, e.grubosc), ("E 5 (DIN 6799)", 7, 5, 0.7))
        self.assertEqual((z.nazwa, z.szyjka, z.rowek, z.grubosc), ("Z14 (DIN 471)", 14, 12.9, 1.0))

    def test_za_gruba_rurka_dostaje_wyjasnienie(self):
        with self.assertRaisesRegex(BladGeometrii, "bez rowka"):
            pi.dobierz(pi.PIERSCIEN_E, 40, 38)


class TestSzyjka(unittest.TestCase):
    def test_kolejnosc_od_spodu(self):
        """Oparcie, płytka, rowek, daszek – a pod rowkiem zostaje ścianka wokół rurki."""
        for w in warianty():
            p, z = ps.pierscien(w), ps.oparcie_plytki(w)
            zarys = ps._mocowanie(w, z)
            with self.subTest(zakonczenie=w.zakonczenie, srednica=w.srednica_przyssawki, pierscien=p.nazwa):
                self.assertIsNone(samoprzeciecie(ps.przekroj(w)))
                self.assertAlmostEqual(zarys[1][1] - z, w.grubosc_plytki + ps.LUZ_PLYTKI)
                self.assertAlmostEqual(zarys[3][1] - zarys[2][1], p.grubosc + ps.LUZ_PIERSCIENIA)
                self.assertGreater(p.wolne, ps.otwor_w_plytce(w) + 2)
                self.assertGreater(p.oparcie, 0.89)
                if w.zakonczenie == ps.PRZYLACZE:
                    self.assertGreaterEqual(p.rowek / 2 - w.srednica_rurki / 2 - 0.1, pi.SCIANKA_POD_ROWKIEM - 1e-9)
                self.assertEqual([n for n in tech.nawisy(ps.przekroj(w), tech.Druk()) if not n.mostek], [])

    def test_niska_przyssawka_nie_rosnie_pod_plytka(self):
        bez, z = (z_doboru(ps.BOCZNE, 30, 4, m) for m in (pi.BEZ, pi.PIERSCIEN_E))
        self.assertAlmostEqual(ps.przekroj(bez).zakres()[3], ps.gniazdo_boczne(bez).szczyt)
        self.assertAlmostEqual(ps.gniazdo_boczne(z).szczyt, ps.gniazdo_boczne(bez).szczyt)
        self.assertAlmostEqual(ps.przekroj(z).zakres()[3], ps.gniazdo_boczne(z).szczyt + 3 + ps.nad_plytka(z))
        self.assertLess(ps.nad_plytka(z), 4.5)

    def test_za_mala_przyssawka_mowi_jaka_wystarczy(self):
        with self.assertRaisesRegex(BladGeometrii, "co najmniej 23 mm"):
            z_doboru(ps.PRZYLACZE, 20, 4)
        self.assertTrue(z_doboru(ps.PRZYLACZE, 20, 4, pi.BEZ))

    def test_grubosc_plytki_przesuwa_rowek(self):
        cienka, gruba = (z_doboru(ps.PRZYLACZE, 50, 6, plytka=t) for t in (2, 8))
        rowek = [ps._mocowanie(w, 0)[2][1] for w in (cienka, gruba)]
        self.assertAlmostEqual(rowek[1] - rowek[0], 6)

    def test_uwagi_podaja_otwor_i_pierscien(self):
        tekst = " ".join(str(u) for u in ps.uwagi(z_doboru(ps.BOCZNE, 30, 4)))
        self.assertIn("otwór 7,4 mm", tekst)
        self.assertIn("E 5 (DIN 6799)", tekst)
        self.assertIn("Przeciśnij", " ".join(str(u) for u in ps.uwagi(z_doboru(ps.PRZYLACZE, 50, 6, pi.SEGER))))

    def test_pola_widac_tylko_gdy_dzialaja(self):
        for zakonczenie in ps.ZAKONCZENIA:
            for mocowanie in pi.MOCOWANIA:
                ukryte = widocznosc.ukryte({"kod": "przyssawka", "ksztalt_czaszy": ps.PLASKA, "zakonczenie": zakonczenie, "mocowanie": mocowanie})
                w_plytce = zakonczenie in (ps.PRZYLACZE, ps.BOCZNE)
                with self.subTest(zakonczenie=zakonczenie, mocowanie=mocowanie):
                    self.assertEqual("mocowanie" not in ukryte, w_plytce)
                    self.assertEqual("grubosc_plytki" not in ukryte, zakonczenie == ps.GRZYBEK or w_plytce and mocowanie != pi.BEZ)


@wymaga_freecad
class TestMontaz(unittest.TestCase):
    def test_plytka_i_pierscien_wchodza_na_swoje_miejsca(self):
        for w in warianty():
            b, p, z = specjalne.zbuduj(specjalne.RODZAJE["przyssawka"], w), ps.pierscien(w), ps.oparcie_plytki(w)
            gora = z + w.grubosc_plytki
            plytka = Part.makeBox(300, 300, w.grubosc_plytki, App.Vector(-150, -150, z)).cut(Part.makeCylinder(ps.otwor_w_plytce(w) / 2, 300))
            pierscien = Part.makeCylinder(p.wolne / 2, p.grubosc, App.Vector(0, 0, gora + ps.LUZ_PLYTKI)).cut(Part.makeCylinder(p.rowek / 2, 300))
            with self.subTest(zakonczenie=w.zakonczenie, srednica=w.srednica_przyssawki, pierscien=p.nazwa):
                self.assertTrue(b.isValid())
                self.assertEqual(len(b.Solids), 1)
                self.assertEqual(zwisajace(b), [])
                self.assertLess(b.common(plytka).Volume, 1e-3)
                self.assertLess(b.common(pierscien).Volume, 1e-3)
                # Podciągnięty pierścień trafia na daszek, a opuszczona płytka na kołnierz.
                luz = ps.LUZ_PIERSCIENIA + 0.5
                pierscien.translate(App.Vector(0, 0, luz))
                self.assertGreater(b.common(pierscien).Volume, 0.5)
                plytka.translate(App.Vector(0, 0, -0.5))
                self.assertGreater(b.common(plytka).Volume, 1)

    def test_rysunek_pokazuje_plytke_i_pierscien(self):
        w = z_doboru(ps.PRZYLACZE, 50, 6)
        plytka, pierscien = dokumentacja._plytka_i_pierscien(w)
        self.assertAlmostEqual(max(z for _, z in plytka) + ps.LUZ_PLYTKI, min(z for _, z in pierscien))

    def test_rurka_siedzi_tak_samo_jak_bez_mocowania(self):
        """Rurkę ściskają tylko trzy zadziory; pierścień i daszek nie zwężają gniazda."""
        def zacisk(w):
            rurka = Part.makeCylinder(w.srednica_rurki / 2, 100, App.Vector(0, 0, ps.podstawa_zakonczenia(w) + 0.5))
            return specjalne.zbuduj(specjalne.RODZAJE["przyssawka"], w).common(rurka).Volume
        for srednica, rurka in ROZMIARY:
            bez, z = (zacisk(z_doboru(ps.PRZYLACZE, srednica, rurka, m)) for m in (pi.BEZ, pi.PIERSCIEN_E))
            with self.subTest(srednica=srednica, rurka=rurka):
                self.assertGreater(bez, 1)
                self.assertAlmostEqual(z, bez, places=3)


if __name__ == "__main__":
    unittest.main()
