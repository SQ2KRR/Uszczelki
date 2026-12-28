"""Bryły Open CASCADE. Wymaga FreeCAD."""

import math
import unittest

from pomoc import JEST_FREECAD, generator, losowe, wymaga_freecad

if JEST_FREECAD:
    import FreeCAD as App
    import Part
    from uszczelki import bryly, kontury, plaskie, rowki, specjalne
    from uszczelki import obliczenia as obl
    from uszczelki import przekroje as P
    from uszczelki.kontur import BladGeometrii
    from uszczelki.obiekty import bryla_uszczelki
    from uszczelki.parametry import wartosci
    from uszczelki.projekt import DO_DRUKU, DO_WYWINIECIA, W_ZABUDOWIE, Projekt
    from uszczelki.uklad import DO_SRODKA, KIERUNKI, W_GORE, ustaw_przekroj
    V = App.Vector


@wymaga_freecad
class TestPierscienie(unittest.TestCase):
    def test_objetosc_zgodna_z_regula_pappusa(self):
        for r in P.PRZEKROJE:
            for kierunek in KIERUNKI:
                with self.subTest(r.kod, kierunek=kierunek):
                    u = ustaw_przekroj(r.buduj(), kierunek, 40)
                    bryla, m = bryly.pierscien(u), u.momenty()
                    self.assertTrue(bryla.isValid())
                    self.assertAlmostEqual(bryla.Volume / (2 * math.pi * m.su * m.pole), 1, places=7)

    def test_pole_sciany_zgodne_z_obliczonym(self):
        for r in P.PRZEKROJE:
            with self.subTest(r.kod):
                p = r.buduj()
                sciana = Part.Face([bryly.drut(k, lambda u, v: V(u, v, 0)) for k in p.kontury()], "Part::FaceMakerBullseye")
                self.assertAlmostEqual(sciana.Area, p.pole(), places=6)

    def test_male_i_duze_srednice(self):
        for srednica in (3, 8, 200, 1000, 2000):
            for kod in ("o_ring", "profil_d", "x_ring", "wargowy_3"):
                with self.subTest(kod, srednica=srednica):
                    p = Projekt(kod, {"srednica": srednica, "zabudowa": obl.OSIOWA})
                    b = bryla_uszczelki(p, DO_DRUKU)
                    promienie = [math.hypot(w.X, w.Y) for w in b.Vertexes]
                    self.assertGreaterEqual(min(promienie), srednica / 2 - 1e-6)
                    self.assertAlmostEqual(p.srednice()[0], srednica, places=6)

    def test_za_mala_srednica_daje_zrozumialy_blad(self):
        with self.assertRaisesRegex(BladGeometrii, "oś pierścienia"):
            bryly.pierscien(ustaw_przekroj(P.rodzaj("profil_d").buduj(), W_GORE, 1))

    def test_wymiar_nadrzedny(self):
        for wymiar, numer in (("średnica wewnętrzna", 0), ("średnica zewnętrzna", 1), ("średnica podziałowa", 2)):
            for zabudowa in (obl.OSIOWA, obl.SWOBODNA):
                for kierunek in KIERUNKI:
                    with self.subTest(wymiar, zabudowa=zabudowa, kierunek=kierunek):
                        p = Projekt("wargowy_1", {"srednica": 60, "wymiar_nadrzedny": wymiar, "zabudowa": zabudowa, "kierunek_swobodny": kierunek})
                        self.assertAlmostEqual(p.srednice()[numer], 60, places=6)

    def test_postac_do_wywiniecia_ma_ten_sam_przekroj(self):
        dane = {"zabudowa": obl.W_WALKU, "srednica_walka": 39.6, "srednica_otworu": 40, "naciag": 5}
        p = Projekt("profil_d", dane)
        b = bryla_uszczelki(p, DO_WYWINIECIA)
        self.assertAlmostEqual(b.Volume, 2 * math.pi * p.wywiniecie.promien_druku * p.przekroj.pole(), places=4)
        podstawa = [s for s in b.Faces if isinstance(s.Surface, Part.Plane) and abs(s.CenterOfMass.z) < 1e-6]
        self.assertAlmostEqual(sum(s.Area for s in podstawa), math.pi * ((p.wywiniecie.promien_druku + 2) ** 2 - (p.wywiniecie.promien_druku - 2) ** 2), places=3)

    def test_kompensacja_skurczu(self):
        b = bryla_uszczelki(Projekt("prostokatny", {"srednica": 40, "promien": 0, "skurcz_xy": 2, "skurcz_z": 5}), DO_DRUKU)
        self.assertAlmostEqual(b.optimalBoundingBox(False).XLength * 0.98, 50, places=3)
        self.assertAlmostEqual(b.BoundBox.ZLength * 0.95, 2.5, places=4)

    def test_odpowietrzenia_lacza_komore_ze_spodem(self):
        pelna = bryla_uszczelki(Projekt("komorowy", {"srednica": 60}), DO_DRUKU)
        self.assertEqual(len(pelna.Shells), 2)
        z_otworami = bryla_uszczelki(Projekt("komorowy", {"srednica": 60, "liczba_odpowietrzen": 6}), DO_DRUKU)
        self.assertEqual(len(z_otworami.Shells), 1)
        self.assertLess(z_otworami.Volume, pelna.Volume)

    def test_losowe_wymiary(self):
        los, udane = generator(7), 0
        for r in P.PRZEKROJE:
            for _ in range(8):
                dane = {**losowe(r.parametry, los), "srednica": los.uniform(20, 120)}
                with self.subTest(r.kod, dane=dane):
                    try:
                        b = bryla_uszczelki(Projekt(r.kod, dane), DO_DRUKU)
                    except BladGeometrii:
                        continue
                    udane += 1
                    self.assertTrue(b.isValid() and b.Volume > 0)
        self.assertGreater(udane, 8 * len(P.PRZEKROJE) * 0.6)


@wymaga_freecad
class TestSciezki(unittest.TestCase):
    def test_kazdy_przekroj_po_zaokraglonym_prostokacie(self):
        droga = kontury.kontur(kontury.PROSTOKAT, 120, 90, 18)
        for r in P.PRZEKROJE:
            with self.subTest(r.kod):
                p = r.buduj()
                m = p.momenty()
                b = bryly.wzdluz_sciezki(p, droga)
                # Przesunięcie środka ciężkości wydłuża albo skraca drogę o 2π·s_u.
                self.assertAlmostEqual(b.Volume / (m.pole * (droga.Length + 2 * math.pi * m.su)), 1, places=6)

    def test_owal_elipsa_i_wielokat(self):
        p = P.rodzaj("profil_d").buduj()
        for droga in (kontury.kontur(kontury.OWAL, 90, 40), kontury.kontur(kontury.ELIPSA, 90, 50), kontury.kontur(kontury.WIELOKAT, 90, 0, 8, 5)):
            self.assertTrue(bryly.wzdluz_sciezki(p, droga).isValid())

    def test_ciasne_naroze_jest_odrzucane(self):
        with self.assertRaisesRegex(BladGeometrii, "Naroże ma promień"):
            bryly.wzdluz_sciezki(P.rodzaj("prostokatny").buduj({"szerokosc": 12}), kontury.kontur(kontury.PROSTOKAT, 80, 60, 4))

    def test_zaokraglanie_konturu_wkleslego(self):
        punkty = [(0, 0), (90, 0), (90, 30), (60, 30), (60, 70), (0, 70), (0, 0)]
        droga = kontury.zaokraglij_naroza(Part.makePolygon([V(*p) for p in punkty]), 6)
        self.assertFalse(kontury.ma_ostre_naroza(droga))
        self.assertAlmostEqual(min(k.Curve.Radius for k in droga.Edges if isinstance(k.Curve, Part.Circle)), 6, places=5)
        self.assertTrue(bryly.wzdluz_sciezki(P.rodzaj("o_ring").buduj(), droga).isValid())


@wymaga_freecad
class TestRowki(unittest.TestCase):
    """Uszczelka leżąca w rowku nie może przenikać części z rowkiem."""

    def _przenikanie(self, kod, dane, dane_rowka=None):
        p = Projekt(kod, dane)
        w = wartosci(rowki.PARAMETRY, {"promien_dna": 0.0, **(dane_rowka or {})})
        dolna, gorna = rowki.czesci_pokazowe(p, w)
        uszczelka = bryla_uszczelki(p, W_ZABUDOWIE)
        z_rowkiem, przeciwna = (gorna, dolna) if p.kierunek == DO_SRODKA else (dolna, gorna)
        return uszczelka.common(z_rowkiem).Volume, uszczelka.common(przeciwna).Volume, uszczelka.Volume

    def test_uszczelka_miesci_sie_w_rowku_i_jest_sciskana(self):
        promieniowe = {"srednica_walka": 59.6, "srednica_otworu": 60}
        for kod in ("o_ring", "profil_d", "x_ring", "kwadratowy", "wargowy_1", "wargowy_2", "wargowy_3", "komorowy", "trapezowy"):
            for zabudowa in (obl.OSIOWA, obl.W_WALKU, obl.W_OTWORZE):
                with self.subTest(kod, zabudowa=zabudowa):
                    w_rowku, scisk, calosc = self._przenikanie(kod, {"zabudowa": zabudowa, "srednica": 60, "naciag": 0 if zabudowa == obl.W_OTWORZE else 3, **promieniowe})
                    self.assertLess(w_rowku, calosc * 1e-3)
                    self.assertGreater(scisk, calosc * 5e-3)

    def test_wszystkie_ksztalty_rowka(self):
        for ksztalt in rowki.KSZTALTY:
            for zabudowa in (obl.OSIOWA, obl.W_WALKU, obl.W_OTWORZE):
                with self.subTest(ksztalt, zabudowa=zabudowa):
                    p = Projekt("o_ring", {"zabudowa": zabudowa, "srednica_walka": 59.6, "srednica_otworu": 60, "srednica": 60})
                    self.assertTrue(rowki.narzedzie(p, wartosci(rowki.PARAMETRY, {"ksztalt_rowka": ksztalt, "faza_montazowa": True})).isValid())

    def test_glebokosc_i_szerokosc_narzedzia(self):
        p = Projekt("o_ring", {"zabudowa": obl.OSIOWA, "srednica": 60})
        b = rowki.narzedzie(p, wartosci(rowki.PARAMETRY, {"promien_dna": 0, "faza_krawedzi": 0}))
        self.assertAlmostEqual(-b.BoundBox.ZMin, 2.4, places=6)
        dno = next(s for s in b.Faces if abs(s.CenterOfMass.z + 2.4) < 1e-6)
        r_zew, r_wew = 31.5 + p.zabudowa.szerokosc / 2, 31.5 - p.zabudowa.szerokosc / 2
        self.assertAlmostEqual(dno.Area, math.pi * (r_zew ** 2 - r_wew ** 2), places=4)

    def test_labirynt_zachowuje_luz(self):
        p = Projekt("labiryntowy", {"srednica": 50, "luz_labiryntu": 0.7})
        _, gorna = rowki.czesci_pokazowe(p, wartosci(rowki.PARAMETRY))
        self.assertAlmostEqual(bryla_uszczelki(p, W_ZABUDOWIE).distToShape(gorna)[0], 0.7, places=6)

    def test_bez_zabudowy_nie_ma_rowka(self):
        with self.assertRaisesRegex(BladGeometrii, "nie ma rowka"):
            rowki.narzedzie(Projekt("o_ring", {"zabudowa": obl.SWOBODNA}), wartosci(rowki.PARAMETRY))


@wymaga_freecad
class TestPlaskieISpecjalne(unittest.TestCase):
    def test_rodzaje_plaskie(self):
        for kod, (_, _, dane) in plaskie.RODZAJE.items():
            if dane["ksztalt_obrysu"] == kontury.Z_MODELU:
                continue
            with self.subTest(kod):
                b, uwagi = plaskie.zbuduj(wartosci(plaskie.PARAMETRY, dane))
                self.assertTrue(b.isValid())
                self.assertEqual([u for u in uwagi if u.poziom == "błąd"], [])

    def test_otwory_maja_zadana_srednice_i_miejsce(self):
        w = wartosci(plaskie.PARAMETRY, {"ksztalt_obrysu": "prostokąt", "uklad_otworow": plaskie.WLASNE, "szerokosc_pasa": 12,
                                         "lista_otworow": "39; 29; 3,4 | -39; -29; 4,5"})
        b, _ = plaskie.zbuduj(w)
        walce = {(round(s.Surface.Center.x, 3), round(s.Surface.Center.y, 3)): round(2 * s.Surface.Radius, 3)
                 for s in b.Faces if isinstance(s.Surface, Part.Cylinder)}
        self.assertEqual((walce[(39.0, 29.0)], walce[(-39.0, -29.0)]), (3.4, 4.5))

    def test_otwor_poza_materialem_jest_zglaszany(self):
        w = wartosci(plaskie.PARAMETRY, {"ksztalt_obrysu": "prostokąt", "uklad_otworow": plaskie.W_NAROZACH, "rozstaw_x": 60, "rozstaw_y": 40})
        self.assertIn("wychodzi poza materiał", str(plaskie.zbuduj(w)[1][0]))

    def test_dodatki(self):
        w = wartosci(plaskie.PARAMETRY, {"ksztalt_obrysu": "prostokąt", "szerokosc_pasa": 12, "uklad_otworow": plaskie.W_NAROZACH, "liczba_linii": 1,
                                         "polozenie_linii": 1.6, "linie_wokol_otworow": True, "liczba_kolkow": 4, "szerokosc_strefy": 0})
        b, _ = plaskie.zbuduj(w)
        self.assertAlmostEqual(b.optimalBoundingBox(False).ZMax, 4.0, places=4)

    def test_bledna_lista_otworow(self):
        with self.assertRaisesRegex(BladGeometrii, "Nie rozumiem otworu"):
            plaskie.czytaj_liste("10; 20")

    def test_tuleje_maja_wysokosc_po_zgniocie(self):
        w = wartosci(plaskie.PARAMETRY, {"grubosc": 2, "naddatek_otworow": 3})
        self.assertAlmostEqual(plaskie.tuleje(w, [(0, 0, 3.4)], 25)[0].BoundBox.ZLength, 1.5, places=6)

    def test_uszczelnienia_specjalne(self):
        for kod, r in specjalne.RODZAJE.items():
            with self.subTest(kod):
                self.assertTrue(specjalne.zbuduj(r, wartosci(r.parametry)).isValid())

    def test_przepust_na_kilka_przewodow(self):
        r = specjalne.RODZAJE["przepust"]
        for n in range(1, 8):
            with self.subTest(n):
                w = wartosci(r.parametry, {"liczba_przewodow": n, "srednica_otworu": 26, "srednica_kolnierza": 34})
                b = specjalne.zbuduj(r, w)
                kanaly = {(round(s.Surface.Center.x, 2), round(s.Surface.Center.y, 2)) for s in b.Faces
                          if isinstance(s.Surface, Part.Cylinder) and abs(s.Surface.Radius - 2.25) < 1e-6}
                self.assertEqual(len(kanaly), n)

    def test_losowe_specjalne(self):
        los = generator(11)
        for kod, r in specjalne.RODZAJE.items():
            for _ in range(25):
                dane = losowe(r.parametry, los, 0.4)
                with self.subTest(kod, dane=dane):
                    try:
                        self.assertTrue(specjalne.zbuduj(r, wartosci(r.parametry, dane)).isValid())
                    except BladGeometrii:
                        pass


if __name__ == "__main__":
    unittest.main()
