"""Obiekty w dokumencie, dopasowanie do modelu, zapis i odczyt. Wymaga FreeCAD."""

import os
import tempfile
import unittest

from pomoc import JEST_FREECAD, KATALOG, wymaga_freecad

if JEST_FREECAD:
    import FreeCAD as App
    import Part
    from uszczelki import dopasowanie as dop
    from uszczelki import dokumentacja, kontury, obiekty, plaskie, specjalne, wlasne_profile, zalezne
    from uszczelki import obliczenia as obl
    from uszczelki.kontur import BladGeometrii
    from uszczelki.przekroje import PRZEKROJE
    from uszczelki.zastosowania import ZASTOSOWANIA
    V = App.Vector


def pokrywa(dokument, otwory=True):
    """Pokrywa 100 × 70 × 8 z czterema otworami 3,4 mm, 7 mm od krawędzi."""
    bryla = Part.makeBox(100, 70, 8)
    bryla = bryla.makeFillet(8, [k for k in bryla.Edges if abs(k.tangentAt(0).z) > 0.9])
    if otwory:
        for x, y in ((7, 7), (93, 7), (7, 63), (93, 63)):
            bryla = bryla.cut(Part.makeCylinder(1.7, 10, V(x, y, -1)))
    obj = dokument.addObject("Part::Feature", "Pokrywa")
    obj.Shape = bryla
    return obj


def sciana(ksztalt, warunek):
    return next(f"Face{i}" for i, s in enumerate(ksztalt.Faces, 1) if warunek(s))


@wymaga_freecad
class TestDokument(unittest.TestCase):
    def setUp(self):
        self.dok = App.newDocument("Proba", hidden=True)

    def tearDown(self):
        App.closeDocument(self.dok.Name)

    def _bez_bledow(self):
        self.dok.recompute()
        bledne = [(o.Label, o.getStatusString()) for o in self.dok.Objects if not o.isValid()]
        self.assertEqual(bledne, [])

    def test_kazdy_rodzaj_tworzy_poprawny_obiekt(self):
        for r in PRZEKROJE:
            obiekty.utworz_profilowa(self.dok, r.kod, {"srednica": 60})
        for kod, (_, _, dane) in plaskie.RODZAJE.items():
            if dane["ksztalt_obrysu"] != kontury.Z_MODELU:
                obiekty.utworz_plaska(self.dok, kod)
        for kod in specjalne.RODZAJE:
            obiekty.utworz_specjalna(self.dok, kod)
        self._bez_bledow()

    def test_gotowe_zastosowania_nie_maja_bledow(self):
        for z in ZASTOSOWANIA:
            with self.subTest(z.nazwa):
                tworz = (obiekty.utworz_plaska if z.rodzaj in plaskie.RODZAJE else
                         obiekty.utworz_specjalna if z.rodzaj in specjalne.RODZAJE else obiekty.utworz_profilowa)
                obj = tworz(self.dok, z.rodzaj, z.parametry)
                if z.postac:
                    obj.Postac = z.postac
                self._bez_bledow()
                self.assertFalse([u for u in obj.Uwagi if u.startswith("■")])

    def test_zmiana_wymiaru_zmienia_bryle(self):
        obj = obiekty.utworz_profilowa(self.dok, "profil_d", {"srednica": 40})
        self.dok.recompute()
        przed = obj.Shape.Volume
        obj.Szerokosc = 6
        self.dok.recompute()
        self.assertGreater(obj.Shape.Volume, przed * 1.3)

    def test_zmiana_rodzaju_zachowuje_wspolne_wymiary(self):
        obj = obiekty.utworz_profilowa(self.dok, "profil_d", {"srednica": 47, "wysokosc": 3.3})
        obj.Rodzaj = "X-ring (czterowargowy)"
        self._bez_bledow()
        self.assertEqual((obj.Srednica.Value, obj.Wysokosc.Value), (47, 3.3))
        self.assertIn("X-ring", obj.Label)

    def test_bledny_wymiar_oznacza_obiekt_a_nie_wywraca_dokumentu(self):
        obj = obiekty.utworz_profilowa(self.dok, "wargowy_3", {"srednica": 40})
        self.dok.recompute()
        obj.GruboscWargi = 5
        self.dok.recompute()
        self.assertFalse(obj.isValid())
        self.assertIn("Wargi", obj.getStatusString())
        obj.GruboscWargi = 1.2
        self._bez_bledow()

    def test_stary_dokument_dostaje_nowe_opcje(self):
        """Lista wyboru jest zapisana w pliku, więc trzeba ją uzupełnić po otwarciu."""
        katalog = os.path.join(KATALOG, "przyklady")
        nazwa = next(n for n in os.listdir(katalog) if n.startswith("04_"))
        dok = App.openDocument(os.path.join(katalog, nazwa), True)
        try:
            u = next(o for o in dok.Objects if obiekty.rodzina(o) == "profilowa")
            self.assertEqual(u.Rodzaj, "Dwuwargowy")
            u.KsztaltDrogi = "odcinek prosty"
            u.Rodzaj = "Nakładka na krawędź"
            u.DodatekNakladki = "garb z boku"
            dok.recompute()
            self.assertTrue(u.isValid(), u.getStatusString())
        finally:
            App.closeDocument(dok.Name)

    def test_tasma_z_rowkiem_i_zlozeniem(self):
        u = obiekty.utworz_profilowa(self.dok, "profil_d", {"ksztalt_drogi": "odcinek prosty", "dlugosc_konturu": 90, "zabudowa": obl.OSIOWA})
        zalezne.utworz_zlozenie(u, zalezne.utworz_rowek(u))
        self._bez_bledow()
        dolna = next(o for o in self.dok.Objects if obiekty.rodzina(o) == "pokaz")
        dolna.OdslonWnetrze = False
        self.dok.recompute()
        self.assertLess(u.Shape.common(dolna.Shape).Volume, 1e-3 * u.Shape.Volume)

    def test_zapis_i_odczyt(self):
        p = pokrywa(self.dok)
        gora = sciana(p.Shape, lambda s: abs(s.CenterOfMass.z - 8) < 1e-6 and isinstance(s.Surface, Part.Plane))
        u = obiekty.utworz_profilowa(self.dok, "wargowy_2", {"ksztalt_drogi": kontury.Z_MODELU, "odsuniecie_konturu": -15, "szerokosc": 5})
        u.Zrodlo = (p, [gora])
        zalezne.wytnij(p, zalezne.utworz_rowek(u))
        obiekty.utworz_plaska(self.dok, "plaska_kolnierzowa")
        obiekty.utworz_specjalna(self.dok, "mieszek")
        self._bez_bledow()
        objetosci = {o.Name: o.Shape.Volume for o in self.dok.Objects}
        sciezka = os.path.join(tempfile.mkdtemp(), "proba.FCStd")
        self.dok.saveAs(sciezka)
        App.closeDocument(self.dok.Name)
        self.dok = App.openDocument(sciezka, True)
        self.assertEqual({o.Name for o in self.dok.Objects}, set(objetosci))
        for nazwa, objetosc in objetosci.items():
            self.assertAlmostEqual(self.dok.getObject(nazwa).Shape.Volume, objetosc, places=4)
        u = next(o for o in self.dok.Objects if o.Name.startswith("Uszczelka") and hasattr(o, "Rodzaj"))
        u.Wysokosc = 6
        self._bez_bledow()
        self.assertNotAlmostEqual(u.Shape.Volume, objetosci[u.Name], places=1)

    def test_wyrazenia_i_wlasciwosci(self):
        arkusz = self.dok.addObject("Spreadsheet::Sheet", "Arkusz")
        arkusz.set("A1", "55 mm")
        self.dok.recompute()
        obj = obiekty.utworz_profilowa(self.dok, "o_ring")
        obj.setExpression("Srednica", "Arkusz.A1")
        self._bez_bledow()
        self.assertAlmostEqual(obj.Srednica.Value, 55)


@wymaga_freecad
class TestDopasowanie(unittest.TestCase):
    def setUp(self):
        self.dok = App.newDocument("Dopasowanie", hidden=True)
        self.p = pokrywa(self.dok)
        self.gora = sciana(self.p.Shape, lambda s: isinstance(s.Surface, Part.Plane) and abs(s.CenterOfMass.z - 8) < 1e-6)

    def tearDown(self):
        App.closeDocument(self.dok.Name)

    def test_odczyt_sciany_i_otworow(self):
        o = dop.rozpoznaj(self.p.Shape, [self.gora])
        self.assertEqual([round(d, 3) for *_, d in o.otwory], [3.4] * 4)
        self.assertAlmostEqual(o.umiejscowienie.Base.z, 8)
        self.assertAlmostEqual(o.umiejscowienie.Rotation.multVec(V(0, 0, 1)).z, 1)

    def test_normalna_zawsze_wychodzi_z_materialu(self):
        self.p.Placement = App.Placement(V(5, 6, 7), App.Rotation(V(1, 2, 3), 40))
        for i, s in enumerate(self.p.Shape.Faces, 1):
            if isinstance(s.Surface, Part.Plane):
                u = dop.rozpoznaj(self.p.Shape, [f"Face{i}"]).umiejscowienie
                n = u.Rotation.multVec(V(0, 0, 1))
                self.assertFalse(self.p.Shape.isInside(u.Base + n * 0.05, 1e-6, True))
                self.assertTrue(self.p.Shape.isInside(u.Base - n * 0.05, 1e-6, True))

    def test_propozycja_omija_sruby(self):
        o = dop.rozpoznaj(self.p.Shape, [self.gora])
        d = dop.zaproponuj_odsuniecie(o, 3.6)
        self.assertEqual(dop.kolizje_z_otworami(kontury.odsun(o.zewnetrzny, d), o.otwory, 1.8), [])
        self.assertLess(d, -7)

    def test_uszczelka_idzie_za_modelem(self):
        u = obiekty.utworz_profilowa(self.dok, "o_ring", {"ksztalt_drogi": kontury.Z_MODELU, "odsuniecie_konturu": -14})
        u.Zrodlo = (self.p, [self.gora])
        self.dok.recompute()
        przed = u.Shape.Volume
        m = App.Matrix()
        m.scale(1.2, 1.2, 1.0)
        self.p.Shape = self.p.Shape.transformGeometry(m)
        self.p.Placement.Base = V(0, 0, 30)
        self.dok.recompute()
        self.assertTrue(u.isValid(), u.getStatusString())
        self.assertGreater(u.Shape.Volume, przed * 1.15)
        self.assertAlmostEqual(u.Placement.Base.z, 38, places=4)

    def test_zmiana_parametrow_nie_gubi_zrodla(self):
        u = obiekty.utworz_profilowa(self.dok, "o_ring", {"ksztalt_drogi": kontury.Z_MODELU, "odsuniecie_konturu": -14})
        u.Zrodlo = (self.p, [self.gora])
        self.dok.recompute()
        for zmiana in (("Rodzaj", "Profil D"), ("Wysokosc", 3), ("Zgniot", 15), ("Struktura", "hybrydowa"), ("Postac", "do druku")):
            setattr(u, *zmiana)
            self.dok.recompute()
            self.assertTrue(u.isValid(), u.getStatusString())
            self.assertEqual((u.Zrodlo[0].Name, tuple(u.Zrodlo[1])), (self.p.Name, (self.gora,)))

    def test_pomijanie_otworow(self):
        u = obiekty.utworz_plaska(self.dok, "plaska_z_konturu", {"szerokosc_pasa": 14})
        u.Zrodlo = (self.p, [self.gora])
        self.dok.recompute()
        self.assertEqual(self._otwory(u), 4)
        u.PominieteOtwory = "1; 3"
        self.dok.recompute()
        self.assertEqual(self._otwory(u), 2)

    @staticmethod
    def _otwory(u):
        return len({(round(s.Surface.Center.x, 2), round(s.Surface.Center.y, 2)) for s in u.Shape.Faces
                    if isinstance(s.Surface, Part.Cylinder) and abs(s.Surface.Radius - 1.7) < 1e-6})

    def test_rysunek_uszczelki_na_skosnej_scianie(self):
        self.p.Placement = App.Placement(V(5, 6, 7), App.Rotation(V(1, 2, 3), 40))
        u = obiekty.utworz_plaska(self.dok, "plaska_z_konturu", {"szerokosc_pasa": 14})
        u.Zrodlo = (self.p, [self.gora])
        self.dok.recompute()
        svg = dokumentacja.obrys_z_gory(u.Shape, otwory=obiekty.otwory_zrodla(u))
        self.assertGreater(svg.count("<line"), 200)
        for nr in range(1, 5):
            self.assertIn(f">{nr}</text>", svg)
        self.assertIn("Gabaryt 100 × 70", svg)

    def test_wyciecie_nie_niszczy_oryginalu(self):
        przed = self.p.Shape.Volume
        u = obiekty.utworz_profilowa(self.dok, "profil_d", {"ksztalt_drogi": kontury.Z_MODELU, "odsuniecie_konturu": -14, "szerokosc": 3, "wysokosc": 3})
        u.Zrodlo = (self.p, [self.gora])
        rowek = zalezne.utworz_rowek(u, {"promien_dna": 0.0})
        wynik = zalezne.wytnij(self.p, rowek)
        self.dok.recompute()
        self.assertTrue(wynik.Shape.isValid())
        self.assertLess(wynik.Shape.Volume, przed)
        self.assertAlmostEqual(self.p.Shape.Volume, przed)
        u.Postac = "w zabudowie"
        self.dok.recompute()
        self.assertLess(u.Shape.common(wynik.Shape).Volume, 1e-6)
        self.dok.removeObject(wynik.Name)
        self.dok.recompute()
        self.assertAlmostEqual(self.p.Shape.Volume, przed)

    def test_walek_i_otwor(self):
        w = self.dok.addObject("Part::Feature", "Tuleja")
        w.Shape = Part.makeCylinder(15, 40).cut(Part.makeCylinder(8, 50, V(0, 0, -1)))
        for promien, otwor in ((15, False), (8, True)):
            nazwa = sciana(w.Shape, lambda s: isinstance(s.Surface, Part.Cylinder) and abs(s.Surface.Radius - promien) < 1e-6)
            z = dop.rozpoznaj(w.Shape, [nazwa])
            self.assertEqual((round(z.srednica, 6), z.otwor, round(z.dlugosc, 6)), (2 * promien, otwor, 40))
        u = obiekty.utworz_profilowa(self.dok, "o_ring", {"zabudowa": obl.W_WALKU, "srednica_otworu": 30.4, "polozenie_na_osi": 5})
        u.Zrodlo = (w, [sciana(w.Shape, lambda s: isinstance(s.Surface, Part.Cylinder) and s.Surface.Radius > 14)])
        self.dok.recompute()
        self.assertTrue(u.isValid(), u.getStatusString())
        self.assertAlmostEqual(u.Placement.Base.z, 25)

    def test_pomiar_istniejacego_rowka(self):
        rowek = Part.Face([kontury.prostokat(80, 50, 6), kontury.prostokat(74, 44, 3)], "Part::FaceMakerBullseye").extrude(V(0, 0, 5))
        c = self.dok.addObject("Part::Feature", "ZRowkiem")
        c.Shape = Part.makeBox(100, 70, 8).cut(rowek.translated(V(50, 35, 5.5)))
        dno = sciana(c.Shape, lambda s: len(s.Wires) == 2 and abs(s.CenterOfMass.z - 5.5) < 1e-6)
        r = dop.zmierz_rowek(c.Shape, dno)
        self.assertAlmostEqual(r.glebokosc, 2.5, places=6)
        self.assertAlmostEqual(r.szerokosc, 3.0, places=6)
        u = obiekty.utworz_profilowa(self.dok, "o_ring", {"ksztalt_drogi": kontury.Z_MODELU, "promien_konturu": 0})
        u.Zrodlo, u.ZrodloJestRowkiem, u.Postac = (c, [dno]), True, "w zabudowie"
        self.dok.recompute()
        self.assertTrue(u.isValid(), u.getStatusString())
        self.assertIn("Zgniot: 16,667 %", list(u.Wyniki))
        self.assertLess(u.Shape.common(c.Shape).Volume, u.Shape.Volume * 0.01)

    def test_zle_zaznaczenia_maja_zrozumiale_bledy(self):
        kula = Part.makeSphere(5)
        for ksztalt, elementy in ((kula, ["Face1"]), (self.p.Shape, []), (self.p.Shape, [self.gora, "Face1"])):
            with self.assertRaises(BladGeometrii):
                dop.rozpoznaj(ksztalt, elementy)


@wymaga_freecad
class TestObiektyZalezne(unittest.TestCase):
    def setUp(self):
        self.dok = App.newDocument("Zalezne", hidden=True)

    def tearDown(self):
        App.closeDocument(self.dok.Name)

    def _przelicz(self):
        self.dok.recompute()
        self.assertEqual([(o.Label, o.getStatusString()) for o in self.dok.Objects if not o.isValid()], [])

    def test_zlozenie_nie_ma_kolizji_i_idzie_za_uszczelka(self):
        for zabudowa in (obl.OSIOWA, obl.W_WALKU, obl.W_OTWORZE):
            with self.subTest(zabudowa):
                u = obiekty.utworz_profilowa(self.dok, "o_ring", {"zabudowa": zabudowa, "srednica": 60, "srednica_walka": 59.6, "srednica_otworu": 60})
                czesci = zalezne.utworz_zlozenie(u, zalezne.utworz_rowek(u, {"promien_dna": 0}))
                self._przelicz()
                self.assertLess(czesci[0].Shape.common(czesci[1].Shape).Volume, 1e-6)
                przed = czesci[0].Shape.Volume
                czesci[0].OdslonWnetrze = False
                self._przelicz()
                self.assertAlmostEqual(przed / czesci[0].Shape.Volume, 0.75, places=3)
                u.Placement.Base = V(5, 6, 7)
                self._przelicz()
                self.assertEqual(czesci[1].Placement.Base, V(5, 6, 7))

    def test_porownanie_przed_i_po_wywinieciu(self):
        u = obiekty.utworz_profilowa(self.dok, "profil_d", {"zabudowa": obl.W_WALKU, "srednica_walka": 39.6, "srednica_otworu": 40})
        self.dok.recompute()
        kopia = zalezne.utworz_porownanie(u)
        self._przelicz()
        self.assertEqual(kopia.Postac, "do wywinięcia")
        self.assertGreater(kopia.Shape.distToShape(u.Shape)[0], 1)
        przed = kopia.Shape.Volume
        u.Wysokosc = u.Wysokosc.Value + 1
        self._przelicz()
        self.assertGreater(kopia.Shape.Volume, przed)
        with self.assertRaisesRegex(BladGeometrii, "promieniowych"):
            zalezne.utworz_porownanie(obiekty.utworz_profilowa(self.dok, "o_ring"))

    def test_tuleje_mieszcza_sie_w_otworach(self):
        u = obiekty.utworz_plaska(self.dok, "plaska_kolnierzowa", {"naddatek_otworow": 2.4})
        t = zalezne.utworz_tuleje(u)
        self._przelicz()
        self.assertGreater(len(t.Shape.Solids), 3)
        self.assertLess(t.Shape.common(u.Shape).Volume, 1e-6)
        self.assertAlmostEqual(t.Shape.BoundBox.ZLength, u.Grubosc.Value * (1 - u.Zgniot / 100), places=6)

    def test_przepust_siada_w_otworze_i_w_konturze(self):
        s = self.dok.addObject("Part::Feature", "Scianka")
        s.Shape = Part.makeBox(60, 40, 3).cut(Part.makeCylinder(6, 5, V(30, 20, -1)))
        s.Placement = App.Placement(V(3, 4, 5), App.Rotation(V(1, 0, 0), 35))
        walec = sciana(s.Shape, lambda f: isinstance(f.Surface, Part.Cylinder))
        krawedz = next(f"Edge{i}" for i, k in enumerate(s.Shape.Edges, 1) if isinstance(k.Curve, Part.Circle))
        for element in (walec, krawedz):
            for odwrocona in (False, True):
                if element == krawedz and odwrocona:
                    continue
                with self.subTest(element, odwrocona=odwrocona):
                    u = obiekty.utworz_specjalna(self.dok, "przepust", {"grubosc_scianki": 3, "odwroc_strone": odwrocona})
                    u.Zrodlo = (s, [element])
                    self._przelicz()
                    self.assertAlmostEqual(obiekty.wartosci_specjalnej(u).srednica_otworu, 12, places=6)
                    # Zostaje tylko zaokrąglenie 0,2 mm przy kołnierzu i zaczepie: ostra krawędź
                    # otworu lekko je ugniata, a fazę dodaje dopiero narzędzie gniazda.
                    self.assertLess(u.Shape.common(s.Shape).Volume, 0.7)
                    # Szyjka dotyka ścianki otworu, więc odległość brył jest zerowa.
                    self.assertLess(u.Shape.distToShape(s.Shape)[0], 1e-6)
                    self.dok.removeObject(u.Name)

    def test_gniazdo_przepustu(self):
        s = self.dok.addObject("Part::Feature", "Scianka")
        s.Shape = Part.makeBox(60, 40, 2.5, V(-30, -20, 2))
        u = obiekty.utworz_specjalna(self.dok, "przepust")
        r = zalezne.utworz_rowek(u)
        w = zalezne.wytnij(s, r)
        for kod in ("przepust_stopniowany", "zaslepka", "przepust"):
            u = r.Uszczelka = obiekty.utworz_specjalna(self.dok, kod)
            self._przelicz()
            self.assertLess(u.Shape.common(w.Shape).Volume, 1e-6)
        self.assertTrue(any(isinstance(f.Surface, Part.Cylinder) and abs(f.Surface.Radius - 6) < 1e-6 for f in w.Shape.Faces))
        self.assertLess(u.Shape.common(w.Shape).Volume, 1e-6)
        r.Uszczelka = obiekty.utworz_specjalna(self.dok, "membrana")
        self.dok.recompute()
        self.assertIn("tylko dla przepustu", r.getStatusString())


@wymaga_freecad
class TestWlasnePrzekroje(unittest.TestCase):
    def setUp(self):
        self.dok = App.newDocument("Wlasne", hidden=True)

    def tearDown(self):
        App.closeDocument(self.dok.Name)

    def _szkic(self):
        s = self.dok.addObject("Sketcher::SketchObject", "Szkic")
        s.addGeometry(Part.LineSegment(V(10, 5, 0), V(16, 5, 0)))
        s.addGeometry(Part.ArcOfCircle(Part.Circle(V(13, 5, 0), V(0, 0, 1), 3), 0, 3.141592653589793))
        self.dok.recompute()
        return s

    def test_szkic_jest_przenoszony_na_podstawe(self):
        p = wlasne_profile.z_ksztaltu(self._szkic().Shape)
        self.assertEqual([round(x, 6) for x in p.zakres()], [-3, 3, 0, 3])

    def test_uszczelka_idzie_za_szkicem(self):
        s = self._szkic()
        u = obiekty.utworz_profilowa(self.dok, obiekty.KOD_WLASNEGO, {"srednica": 40})
        u.SzkicPrzekroju = s
        self.dok.recompute()
        self.assertTrue(u.isValid(), u.getStatusString())
        self.assertAlmostEqual(u.Shape.Volume, 2 * 3.141592653589793 * 23 * 14.137166941154, places=3)

    def test_otwarty_szkic(self):
        s = self.dok.addObject("Sketcher::SketchObject", "Otwarty")
        s.addGeometry(Part.LineSegment(V(0, 0, 0), V(5, 0, 0)))
        self.dok.recompute()
        with self.assertRaisesRegex(BladGeometrii, "zamknięty"):
            wlasne_profile.z_ksztaltu(s.Shape)

    def test_biblioteka_przekrojow(self):
        p = wlasne_profile.z_ksztaltu(self._szkic().Shape)
        wlasne_profile.zapisz("Półkole próbne ąęł", p)
        self.assertIn("Półkole próbne ąęł", wlasne_profile.lista())
        self.assertAlmostEqual(wlasne_profile.wczytaj("Półkole próbne ąęł").pole(), p.pole(), places=9)
        wlasne_profile.usun("Półkole próbne ąęł")
        self.assertNotIn("Półkole próbne ąęł", wlasne_profile.lista())

    def test_import_svg_i_dxf(self):
        katalog = tempfile.mkdtemp()
        svg = os.path.join(katalog, "p.svg")
        with open(svg, "w", encoding="utf-8") as plik:
            plik.write('<svg xmlns="http://www.w3.org/2000/svg" width="20mm" height="20mm" viewBox="0 0 20 20">'
                       '<path d="M2,10 L8,10 L8,7 L2,7 Z" fill="none" stroke="#000"/></svg>')
        dxf = os.path.join(katalog, "p.dxf")
        with open(dxf, "w", encoding="utf-8") as plik:
            punkty = [(2, 0), (8, 0), (8, 3), (2, 3)]
            plik.write("0\nSECTION\n2\nENTITIES\n")
            for (x1, y1), (x2, y2) in zip(punkty, punkty[1:] + punkty[:1]):
                plik.write(f"0\nLINE\n8\n0\n10\n{x1}\n20\n{y1}\n30\n0\n11\n{x2}\n21\n{y2}\n31\n0\n")
            plik.write("0\nENDSEC\n0\nEOF\n")
        for sciezka in (svg, dxf):
            with self.subTest(sciezka):
                p = wlasne_profile.z_pliku(sciezka)
                self.assertAlmostEqual(p.szerokosc(), 6, places=3)
                self.assertAlmostEqual(p.wysokosc(), 3, places=3)
        self.assertNotIn("UszczelkiImport", App.listDocuments())


if __name__ == "__main__":
    unittest.main()
