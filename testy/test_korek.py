"""Korek z gwintem: wymiary, droga przewodu, zwoje i rysunek."""

import math
import unittest
import xml.etree.ElementTree as ET

from pomoc import JEST_FREECAD, wymaga_freecad, zwisajace
from uszczelki import gwinty, rysunek_korka
from uszczelki import korek_gwintowany as kg
from uszczelki import technologia as tech
from uszczelki.kontur import BladGeometrii, samoprzeciecie
from uszczelki.parametry import wartosci

if JEST_FREECAD:
    import FreeCAD as App
    import Part
    from uszczelki import eksport, specjalne
    V = App.Vector

# Gniazdo dławika PG7 w stacji BS wydrukowanej z Generatora Anten 7.2, mm.
BS = {"dno_zwojow": 6.45, "otwor": 5.76, "faza": 6.85, "glebokosc": 9.2, "do_masztu": 13.7}


def korek(**zmiany):
    w = wartosci(kg.PARAMETRY, zmiany)
    return w, kg.wymiary(w)


def odmiany():
    for gwint in kg.PARAMETRY[0].opcje:
        for wersja in (kg.ROZCIETY, kg.PELNY, kg.Z_OTWOREM):
            for wyjscie, leb in ((kg.W_BOK, kg.SZESCIOKAT), (kg.NA_WPROST, kg.MOLETOWANY)):
                yield {"gwint_korka": gwint, "wersja_korka": wersja, "wyjscie_przewodu": wyjscie, "ksztalt_lba": leb}


class TestGwinty(unittest.TestCase):
    def test_srednice_rdzenia_z_tablic(self):
        """ISO 965-1 i ISO 228-1; średnice PG są w kodzie wpisane wprost z DIN 40430."""
        for nazwa, rdzen in (("M12×1,5", 10.160), ("M16×1,5", 14.160), ("M20×1,5", 18.160), ("M25×1,5", 23.160), ("M32×1,5", 30.160),
                             ("G 3/8", 14.950), ("G 1/2", 18.631), ("G 3/4", 24.117)):
            with self.subTest(nazwa):
                self.assertAlmostEqual(gwinty.GWINTY[nazwa].rdzen, rdzen, delta=0.001)

    def test_zarys_zwoju(self):
        for g in gwinty.GWINTY.values():
            with self.subTest(g.nazwa):
                self.assertAlmostEqual(g.polowa_rowka((g.srednica + g.rdzen) / 4), g.skok / 4)
                # Na dnie i na grzbiecie zostaje płaski kawałek, inaczej boki zwojów by się przecięły.
                self.assertGreater(g.polowa_rowka(g.rdzen / 2), 0.03)
                self.assertLess(g.polowa_rowka(g.srednica / 2), g.skok / 2 - 0.03)
                r = g.rdzen / 2 + 0.3 * g.glebokosc
                self.assertAlmostEqual(g.promien(g.polowa_rowka(r, 0.2), 0.2), r)

    def test_wlasny_gwint(self):
        g = kg.wymiary(korek(gwint_korka=gwinty.INNY, srednica_gwintu=14, skok_gwintu=1.25)[0]).gwint
        self.assertEqual((g.nazwa, g.srednica, g.skok), ("M14×1,25", 14, 1.25))


class TestWymiary(unittest.TestCase):
    def test_pasuje_do_stacji_bs(self):
        """Dławik był od strony masztu, więc zwykły się nie mieścił."""
        for przewod, najwyzej in ((4, 5.7), (3, 4.5)):
            w, m = korek(srednica_przewodu=przewod)
            with self.subTest(przewod):
                self.assertLess(m.leb, najwyzej)
                self.assertEqual(kg.miejsce_na_przewod(w), m.leb)
                self.assertLess(m.leb, BS["do_masztu"] - 8)
                self.assertLess(m.rdzen, BS["otwor"])
                self.assertLess(m.grzbiet, BS["dno_zwojow"])
                self.assertGreater(m.stozek, BS["faza"])
                self.assertLessEqual(w.dlugosc_gwintu, BS["glebokosc"])
        self.assertGreater(kg.miejsce_na_przewod(korek(wyjscie_przewodu=kg.NA_WPROST)[0]), BS["do_masztu"])

    def test_zarys_jest_poprawny_i_stoi_bez_podpor(self):
        for zmiany in odmiany():
            for przewod in (1.5, 4, 5):
                with self.subTest(przewod=przewod, **zmiany):
                    p = kg.przekroj(korek(srednica_przewodu=przewod, **zmiany)[0])
                    self.assertIsNone(samoprzeciecie(p))
                    self.assertEqual(tech.nawisy(p, tech.Druk()), [])

    def test_korek_da_sie_rozchylic(self):
        """Naprzeciw rozcięcia zostaje zawias, który ugnie się w palcach."""
        for gwint in gwinty.GWINTY:
            with self.subTest(gwint):
                _, m = korek(gwint_korka=gwint)
                self.assertLessEqual(m.zawias_od - m.kanal, kg.ZAWIAS + 1e-9)
                self.assertEqual(m.naciety_gwint, m.rdzen - m.zawias_od > 0.3)
                self.assertGreater(m.naciecie_lba, 1)

    def test_zebra_mieszcza_sie_w_prostym_otworze(self):
        for zmiany in ({}, {"srednica_przewodu": 1.5, "zacisk": 0}, {"gwint_korka": "PG21", "srednica_przewodu": 12, "zacisk": 15, "dlugosc_gwintu": 20},
                       {"wyjscie_przewodu": kg.NA_WPROST, "dlugosc_gwintu": 30}):
            with self.subTest(**zmiany):
                _, m = korek(**zmiany)
                zebra = kg.zebra(m)
                self.assertTrue(1 <= len(zebra) <= kg.NAJWIECEJ_ZEBER)
                self.assertGreater(zebra[0], m.od_uszczelnienia)
                self.assertLess(zebra[-1] + m.wysokosc_zebra, m.koniec - kg.FAZA)

    def test_zagiecie_nie_przebija_zwojow(self):
        """Najcieniej jest za pierwszym zwojem, tam gdzie przewód już odchodzi na bok."""
        for gwint in gwinty.GWINTY:
            for przewod in (3, 5, 6, 8):
                for dlugosc in (8, 14):
                    try:
                        _, m = korek(gwint_korka=gwint, srednica_przewodu=przewod, dlugosc_gwintu=dlugosc)
                    except BladGeometrii:
                        continue
                    dach = m.kanal if m.od_zwojow > m.od_uszczelnienia else m.luk + m.dach - math.sqrt(m.luk ** 2 - (m.od_uszczelnienia - m.od_zwojow) ** 2)
                    with self.subTest(gwint, przewod=przewod, dlugosc=dlugosc):
                        self.assertGreater(m.rdzen - dach, kg.PRZY_ZAGIECIU - 1e-6)

    def test_dluzszy_gwint_lagodniej_zgina_przewod(self):
        luki = [korek(gwint_korka="PG16", srednica_przewodu=6, dlugosc_gwintu=x)[1].luk for x in (8, 10, 12)]
        self.assertEqual(luki, sorted(luki))
        self.assertIn("▲", " ".join(map(str, kg.uwagi(korek(srednica_przewodu=6)[0]))))
        self.assertNotIn("▲", " ".join(map(str, kg.uwagi(korek()[0]))))

    def test_bledy_mowia_co_zmienic(self):
        for zmiany, wzor in (({"srednica_przewodu": 9}, "przewód do 8 mm"), ({"srednica_przewodu": 7}, "przebiłby zwoje PG7"),
                             ({"srednica_przewodu": 6, "rozmiar_lba": 13.2, "stozek_lba": 0}, "Powiększ łeb do 14 mm"),
                             ({"dlugosc_gwintu": 4.5}, "co najmniej 4,6"), ({"dlugosc_gwintu": 4, "stozek_lba": 1.5, "wersja_korka": kg.PELNY}, "za krótki"),
                             ({"gwint_korka": "PG29", "srednica_przewodu": 30, "zacisk": 40, "wyjscie_przewodu": kg.NA_WPROST}, "Żebra się nie mieszczą"),
                             ({"rozmiar_lba": 13}, "co najmniej 14,8"), ({"gwint_korka": gwinty.INNY, "skok_gwintu": 3}, "Skok jest za duży")):
            with self.subTest(zmiany), self.assertRaisesRegex(BladGeometrii, wzor):
                korek(**zmiany)

    def test_pola_innych_rodzajow_zostaja_widoczne(self):
        """Panel po zmianie rodzaju pamięta „pełny, bez otworu”, a przepust potrzebuje średnicy przewodu."""
        self.assertEqual(kg.ukryte({"wersja_korka": kg.PELNY, "gwint_korka": "PG9", "srednica_przewodu": 5}), set())
        self.assertIn("srednica_przewodu", kg.ukryte(vars(korek(wersja_korka=kg.PELNY)[0])))

    def test_rysunek_kazdej_odmiany(self):
        for zmiany in odmiany():
            with self.subTest(**zmiany):
                ET.fromstring(rysunek_korka.rysunek(korek(**zmiany)[0]))


@wymaga_freecad
class TestBryla(unittest.TestCase):
    def _bryla(self, **zmiany):
        w, m = korek(**zmiany)
        return specjalne.zbuduj(specjalne.RODZAJE["korek_gwintowany"], w), w, m

    def test_kazdy_gwint(self):
        for gwint in kg.PARAMETRY[0].opcje:
            with self.subTest(gwint):
                b, _, m = self._bryla(gwint_korka=gwint, wersja_korka=kg.PELNY)
                self.assertTrue(b.isValid())
                self.assertEqual(len(b.Solids), 1)
                self.assertTrue(eksport.siatka(b).isSolid())
                # Pion przy ściance walca trafia na przemian w zwoje i rowki.
                srodek = Part.makeLine(V(0, (m.grzbiet + m.rdzen) / 2, m.od_zwojow), V(0, (m.grzbiet + m.rdzen) / 2, m.koniec - m.scieta))
                self.assertAlmostEqual(b.common(srodek).Length / srodek.Length, 0.5, delta=0.13)
                self.assertEqual(zwisajace(b, kat=51 if gwint.startswith("PG") else 63), [])

    def test_trudne_wymiary(self):
        """Przy tych wymiarach siatka miała szpary albo znikało całe cięcie rowka."""
        for zmiany in ({"wersja_korka": kg.PELNY, "dlugosc_gwintu": 9.3, "luz_gwintu": 0.74},
                       {"wersja_korka": kg.PELNY, "gwint_korka": "M32×1,5", "dlugosc_gwintu": 21.7, "luz_gwintu": 0.73},
                       {"wersja_korka": kg.Z_OTWOREM, "gwint_korka": "M25×1,5", "srednica_przewodu": 9, "dlugosc_gwintu": 12.7},
                       {"wersja_korka": kg.Z_OTWOREM, "gwint_korka": "G 1/2", "srednica_przewodu": 9, "dlugosc_gwintu": 13, "ksztalt_lba": kg.MOLETOWANY},
                       {"gwint_korka": "M32×1,5", "srednica_przewodu": 10, "dlugosc_gwintu": 20, "ksztalt_lba": kg.MOLETOWANY}):
            with self.subTest(**zmiany):
                b = self._bryla(**zmiany)[0]
                s = eksport.siatka(b)
                self.assertTrue(s.isSolid())
                self.assertFalse(s.hasSelfIntersections())
                self.assertAlmostEqual(s.Volume / b.Volume, 1, delta=1e-3)

    def test_wkreca_sie_w_prawo_i_trzyma(self):
        b, _, m = self._bryla(wersja_korka=kg.PELNY, luz_gwintu=0.1)
        wzorzec = self._bryla(wersja_korka=kg.PELNY)[0]
        nakretka = Part.makeCylinder(m.grzbiet + 2, 5, V(0, 0, m.od_zwojow + 0.5)).cut(wzorzec)

        def przenikanie(obrot, przesuniecie):
            kopia = b.copy()
            kopia.rotate(V(), V(0, 0, 1), obrot)
            kopia.translate(V(0, 0, przesuniecie))
            return kopia.common(nakretka).Volume
        cwierc = m.gwint.skok / 4
        self.assertLess(przenikanie(0, 0), 1e-3)
        self.assertLess(przenikanie(90, cwierc), 1e-3)
        self.assertGreater(przenikanie(90, -cwierc), 10)
        self.assertGreater(przenikanie(0, -2 * cwierc), 10)
        # Korek z obrotem rowka o 90° siada w tej samej nakrętce rowkiem przestawionym o 90° w prawo.
        b = self._bryla(wersja_korka=kg.PELNY, luz_gwintu=0.1, obrot_rowka=90)[0]
        self.assertLess(przenikanie(90, 0), 1e-3)
        self.assertGreater(przenikanie(-90, 0), 10)

    def test_przewod_wchodzi_z_boku_i_dotykaja_go_tylko_zebra(self):
        for zmiany in ({}, {"wyjscie_przewodu": kg.NA_WPROST}, {"gwint_korka": "PG9", "srednica_przewodu": 3}):
            b, w, m = self._bryla(**zmiany)
            with self.subTest(**zmiany):
                self.assertEqual(len(b.Solids), 1)
                szczelina = Part.makeBox(m.naroze, 0.9 * w.szerokosc_rozciecia, m.koniec, V(0, -0.45 * w.szerokosc_rozciecia, 0))
                self.assertLess(b.common(szczelina).Volume, 1e-6)
                # Po drugiej stronie przewodu, na całej długości żeber, materiał jest lity. Szpara byłaby tam drogą dla wody.
                lite = Part.makeBox(m.zawias_od - m.kanal - 0.2, 0.3, m.koniec - m.od_uszczelnienia - 1, V(0.1 - m.zawias_od, -0.15, m.od_uszczelnienia + 0.2))
                self.assertAlmostEqual(b.common(lite).Volume, lite.Volume, places=3)
                scisk = b.common(self._przewod(w, m))
                self.assertGreater(scisk.Volume, 1)
                self.assertGreater(scisk.BoundBox.ZMin, m.od_uszczelnienia)

    @staticmethod
    def _przewod(w, m):
        r = w.srednica_przewodu / 2
        if not m.luk:
            return Part.makeCylinder(r, m.koniec + 10, V(0, 0, -5))
        os = m.luk + m.dach
        kolanko = Part.Face(Part.Wire(Part.makeCircle(r, V(0, 0, m.od_uszczelnienia)))).revolve(V(os, 0, m.od_uszczelnienia), V(0, -1, 0), 90)
        return kolanko.fuse([Part.makeCylinder(r, 20, V(0, 0, m.od_uszczelnienia)), Part.makeCylinder(r, 20, V(os, 0, m.kanal), V(1, 0, 0))])

    def test_rozciete_stoja_bez_podpor(self):
        for zmiany in ({}, {"srednica_przewodu": 6, "ksztalt_lba": kg.MOLETOWANY}, {"wyjscie_przewodu": kg.NA_WPROST}, {"wersja_korka": kg.Z_OTWOREM}):
            with self.subTest(**zmiany):
                b, _, _ = self._bryla(**zmiany)
                self.assertEqual(zwisajace(b), [])
                self.assertAlmostEqual(b.BoundBox.ZMin, 0, places=6)

    def test_rysunek_zgadza_sie_z_bryla(self):
        """Podgląd liczymy osobno, żeby nadążał za wpisywaniem, więc mógłby pokazywać coś innego."""
        for zmiany in ({"wersja_korka": kg.PELNY}, {"wersja_korka": kg.Z_OTWOREM, "obrot_rowka": 70},
                       {"wersja_korka": kg.Z_OTWOREM, "wyjscie_przewodu": kg.NA_WPROST, "gwint_korka": "M20×1,5", "luz_gwintu": -0.2}):
            with self.subTest(**zmiany):
                b, w, m = self._bryla(**zmiany)
                ciecie = Part.Face(b.slice(V(0, 1, 0), 0), "Part::FaceMakerBullseye")
                polowy = [Part.Face(Part.makePolygon([V(-wys, 0, z) for z, wys in [*k, k[0]]])) for k in rysunek_korka.przekroj(w, m)]
                narysowane = polowy[0].fuse(polowy[1:]) if polowy[1:] else polowy[0]
                self.assertLess(ciecie.cut(narysowane).Area + narysowane.cut(ciecie).Area, 0.1)


if __name__ == "__main__":
    unittest.main()
