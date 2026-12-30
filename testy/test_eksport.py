"""3MF, profile druku, materiały i próbki."""

import json
import os
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter

from pomoc import JEST_FREECAD, wymaga_freecad
from uszczelki import bambu, materialy, plik_3mf
from uszczelki import przekroje as P
from uszczelki import technologia as T

if JEST_FREECAD:
    import FreeCAD as App
    from uszczelki import eksport, obiekty, probki, wydruk

NS = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}


def czworoscian(nazwa="Próbka", ustawienia=None):
    return plik_3mf.Czesc(nazwa, [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)], [(0, 2, 1), (0, 1, 3), (1, 2, 3), (0, 3, 2)], ustawienia or {})


def atrapa_profili():
    """Mały katalog w układzie Bambu Studio: dziedziczenie, dołączanie i listy."""
    katalog = tempfile.mkdtemp()

    def zapisz(rodzaj, nazwa, dane):
        os.makedirs(os.path.join(katalog, rodzaj), exist_ok=True)
        with open(os.path.join(katalog, rodzaj, nazwa + ".json"), "w", encoding="utf-8") as plik:
            json.dump({"name": nazwa, "type": rodzaj, **dane}, plik)
    zapisz("machine", "Bambu Lab X2D", {})
    zapisz("machine", "Bambu Lab X2D 0.4 nozzle", {"nozzle_diameter": ["0.4", "0.4"], "setting_id": "x"})
    zapisz("process", "baza", {"wall_loops": "2", "outer_wall_speed": ["200", "500"], "layer_height": "0.2"})
    zapisz("process", "szablon", {"sparse_infill_pattern": "grid"})
    zapisz("process", "0.20mm Standard @BBL X2D", {"inherits": "baza", "include": ["szablon"], "seam_position": "aligned"})
    zapisz("filament", "Bambu TPU 90A @BBL X2D 0.4 nozzle", {"compatible_printers": ["Bambu Lab X2D 0.4 nozzle"], "filament_id": "GFU03",
           "nozzle_temperature": ["225", "225"], "filament_extruder_variant": ["Direct Drive Standard", "Bowden Standard"]})
    zapisz("filament", "Bambu TPU 85A @BBL X2D", {"compatible_printers": ["Bambu Lab X2D 0.6 nozzle"]})
    return katalog


class TestPlik3mf(unittest.TestCase):
    def test_zwykly_plik_nie_udaje_projektu(self):
        sciezka = os.path.join(tempfile.mkdtemp(), "z.3mf")
        plik_3mf.zapisz(sciezka, [plik_3mf.ObiektDruku(czworoscian("Nazwa <&\" ąę"))])
        with zipfile.ZipFile(sciezka) as plik:
            self.assertEqual([n for n in plik.namelist() if n.startswith("Metadata")], [])
            model = ET.fromstring(plik.read("3D/3dmodel.model"))
        self.assertEqual(model.get("unit"), "millimeter")
        self.assertIn("Nazwa <&\" ąę", [o.get("name") for o in model.iterfind(".//m:object", NS)])
        self.assertNotIn("BambuStudio", ET.tostring(model, encoding="unicode"))

    def test_projekt_ma_obszary_i_ustawienia(self):
        sciezka = os.path.join(tempfile.mkdtemp(), "p.3mf")
        obiekt = plik_3mf.ObiektDruku(czworoscian(ustawienia={"wall_loops": "3"}), 10, 20, [czworoscian("Podstawa", {"sparse_infill_density": "100%"})])
        plik_3mf.zapisz(sciezka, [obiekt, plik_3mf.ObiektDruku(czworoscian("Druga"))], {"layer_height": "0.2"})
        with zipfile.ZipFile(sciezka) as plik:
            ustawienia = ET.fromstring(plik.read("Metadata/model_settings.config"))
            model = ET.fromstring(plik.read("3D/3dmodel.model"))
        self.assertEqual([p.get("subtype") for p in ustawienia.iter("part")], ["normal_part", "modifier_part", "normal_part"])
        numery = {o.get("id") for o in model.iterfind(".//m:object", NS)}
        self.assertTrue({p.get("id") for p in ustawienia.iter("part")} <= numery)
        self.assertEqual({o.get("id") for o in ustawienia.iter("object")}, {i.get("objectid") for i in model.iterfind(".//m:item", NS)})


class TestBambu(unittest.TestCase):
    def setUp(self):
        self.katalog, self.druk = atrapa_profili(), T.Druk()
        self.material = next(m for m in materialy.wbudowane() if m["nazwa"] == "Bambu TPU 90A")

    def test_dziedziczenie_i_nadpisania(self):
        u = bambu.ustawienia_projektu(self.druk, self.material, {"wall_loops": "6", "outer_wall_speed": "40", "layer_height": "0.2"},
                                      {"nozzle_temperature": "230"}, self.katalog)
        self.assertEqual((u["wall_loops"], u["outer_wall_speed"], u["sparse_infill_pattern"]), ("6", ["40", "40"], "grid"))
        self.assertEqual(u["nozzle_temperature"], ["230", "230"])
        self.assertEqual(u["different_settings_to_system"], ["outer_wall_speed;wall_loops", "nozzle_temperature", ""])
        self.assertEqual(u["filament_settings_id"], ["Bambu TPU 90A @BBL X2D 0.4 nozzle"])
        self.assertNotIn("setting_id", u)

    def test_elastyczny_filament_idzie_do_dyszy_glownej(self):
        u = bambu.ustawienia_projektu(self.druk, self.material, {}, {}, self.katalog)
        self.assertEqual((u["filament_map"], u["filament_map_mode"]), (["1"], "Manual"))

    def test_nie_obchodzi_ograniczenia_dyszy(self):
        tpu85 = next(m for m in materialy.wbudowane() if m["nazwa"] == "Bambu TPU 85A")
        with self.assertRaisesRegex(bambu.BrakProfili, "nie ma profilu"):
            bambu.ustawienia_projektu(self.druk, tpu85, {}, {}, self.katalog)
        uwagi = T.kontrola_druku(P.rodzaj("profil_d").buduj(), self.druk, tpu85)
        self.assertIn("Producent nie dopuszcza dyszy 0,4 mm", " ".join(u.tresc for u in uwagi))

    def test_brak_bambu_studio_to_zrozumialy_blad(self):
        with self.assertRaises(bambu.BrakProfili):
            bambu.ustawienia_projektu(self.druk, self.material, {}, {}, tempfile.mkdtemp())

    def test_profil_do_importu_dziedziczy_po_producencie(self):
        p = bambu.profil_procesu("Uszczelka", self.druk, {"wall_loops": "5", "outer_wall_speed": "40"})
        self.assertEqual((p["inherits"], p["from"], p["type"]), ("0.20mm Standard @BBL X2D", "User", "process"))
        self.assertEqual(p["outer_wall_speed"], ["40"] * 6)

    @unittest.skipUnless(os.environ.get("USZCZELKI_ZRODLA_BAMBU"), "wymaga kodu źródłowego Bambu Studio")
    def test_nazwy_ustawien_istnieja_w_bambu_studio(self):
        """Porównuje nasze klucze z definicjami w PrintConfig.cpp."""
        zrodlo = os.path.join(os.environ["USZCZELKI_ZRODLA_BAMBU"], "src", "libslic3r", "PrintConfig.cpp")
        with open(zrodlo, encoding="utf-8", errors="ignore") as plik:
            znane = set(re.findall(r'add(?:_nullable)?\("([a-z0-9_]+)"', plik.read()))
        for struktura in T.STRUKTURY:
            klucze = set(T.ustawienia_procesu(T.Druk(struktura=struktura), P.rodzaj("o_ring").buduj()))
            # Ta nazwa jest dla OrcaSlicera; Bambu Studio ma ją w swoich profilach, ale już jej nie czyta.
            self.assertEqual(klucze - znane - {"only_one_wall_top"}, set())
        self.assertEqual(set(T.ustawienia_filamentu(T.Druk(), self.material)) - znane, set())


class TestMaterialy(unittest.TestCase):
    def test_kazdy_profil_ma_zrodlo(self):
        for m in materialy.wbudowane():
            with self.subTest(m["nazwa"]):
                self.assertTrue(m["zrodlo"])

    def test_modul_nie_wynika_z_twardosci(self):
        """Trzy karty 95A, trzy różne moduły – dlatego brak danych zostaje brakiem."""
        moduly = {m["modul"] for m in materialy.wbudowane() if m["twardosc"] == "95A" and m["modul"]}
        self.assertGreater(max(moduly) / min(moduly), 3)
        self.assertIsNone(materialy.znajdz("Bambu TPU 90A")["modul"])

    def test_zapis_kopia_import_i_usuniecie(self):
        kopia = materialy.kopiuj(materialy.znajdz("Bambu TPU 90A"), "Mój TPU/90 „zielony”")
        kopia["skurcz_xy"] = 0.8
        materialy.zapisz(kopia)
        self.assertEqual(materialy.znajdz(kopia["nazwa"])["skurcz_xy"], 0.8)
        plik = os.path.join(tempfile.mkdtemp(), "e.json")
        materialy.eksportuj(kopia, plik)
        self.assertEqual(materialy.wczytaj(plik)["nazwa"], kopia["nazwa"])
        materialy.usun(kopia["nazwa"])
        self.assertIsNone(materialy.znajdz(kopia["nazwa"]))

    def test_uszkodzony_i_nowszy_plik(self):
        katalog = tempfile.mkdtemp()
        for nazwa, tresc in (("zly.json", "{"), ("obcy.json", "[]"), ("nowszy.json", '{"nazwa": "X", "format": 99}')):
            sciezka = os.path.join(katalog, nazwa)
            with open(sciezka, "w", encoding="utf-8") as plik:
                plik.write(tresc)
            with self.subTest(nazwa), self.assertRaises(materialy.BladProfilu):
                materialy.wczytaj(sciezka)

    def test_wynik_proby_nie_zmienia_profilu_wbudowanego(self):
        materialy.dodaj_wynik("Bambu TPU 95A", "C3", {"skurcz [%]": 0.4}, "po godzinie bez zmian")
        self.assertEqual(materialy.znajdz("Bambu TPU 95A")["wyniki_prob"][0]["probka"], "C3")
        self.assertEqual(next(m for m in materialy.wbudowane() if m["nazwa"] == "Bambu TPU 95A")["wyniki_prob"], [])
        materialy.usun("Bambu TPU 95A")


@wymaga_freecad
class TestEksportBryl(unittest.TestCase):
    def setUp(self):
        self.dok = App.newDocument("Eksport", hidden=True)
        self.katalog = tempfile.mkdtemp()

    def tearDown(self):
        App.closeDocument(self.dok.Name)

    def test_siatka_jest_zamknieta_i_ma_dobra_objetosc(self):
        for r in P.PRZEKROJE:
            with self.subTest(r.kod):
                obj = obiekty.utworz_profilowa(self.dok, r.kod, {"srednica": 40})
                self.dok.recompute()
                bryla = obiekty.do_druku(obj)[0]
                c = eksport.czesc("x", bryla)
                krawedzie = Counter((a, b) for t in c.trojkaty for a, b in zip(t, t[1:] + t[:1]))
                self.assertTrue(all(ile == 1 and krawedzie[(b, a)] == 1 for (a, b), ile in krawedzie.items()))
                self.assertAlmostEqual(_objetosc(c) / bryla.Volume, 1, delta=0.006)

    def test_wszystkie_formaty(self):
        obj = obiekty.utworz_profilowa(self.dok, "profil_d", {"srednica": 40})
        self.dok.recompute()
        for rozszerzenie in ("step", "stl", "3mf"):
            sciezka = os.path.join(self.katalog, f"uszczelka.{rozszerzenie}")
            wydruk.zapisz_ksztalt(obj, sciezka)
            self.assertGreater(os.path.getsize(sciezka), 1000)
        import Part
        self.assertAlmostEqual(Part.read(os.path.join(self.katalog, "uszczelka.step")).Volume, obj.Shape.Volume, places=3)
        self.assertEqual(len(wydruk.zapisz_profile(obj, self.katalog)), 3)

    def test_obszar_hybrydowy_obejmuje_podstawe(self):
        for dane in ({}, {"zabudowa": "na wałku", "srednica_walka": 59.6, "srednica_otworu": 60}, {"ksztalt_drogi": "prostokąt"}):
            with self.subTest(dane):
                obj = obiekty.utworz_profilowa(self.dok, "wargowy_2", {"srednica": 60, "struktura": T.HYBRYDOWA, **dane})
                self.dok.recompute()
                bryla, obszary, _ = obiekty.do_druku(obj)
                wspolna = bryla.common(obszary[0][1])
                self.assertAlmostEqual(wspolna.Volume / obszary[0][1].Volume, 0.955, delta=0.05)

    def test_probki_maja_rozne_identyfikatory_i_leza_na_stole(self):
        widziane = set()
        for nazwa, generator, _ in probki.ZESTAWY:
            with self.subTest(nazwa):
                for p in generator(T.Druk()):
                    self.assertNotIn(p.identyfikator, widziane)
                    widziane.add(p.identyfikator)
                    self.assertTrue(p.bryla.isValid())
                    self.assertAlmostEqual(p.bryla.optimalBoundingBox(False).ZMin, 0, places=4)

    def test_karta_probek(self):
        lista = probki.kalibracja(T.Druk())
        sciezka = probki.zapisz_karte(os.path.join(self.katalog, "k.csv"), lista, "Bambu TPU 90A", T.Druk())
        with open(sciezka, encoding="utf-8-sig") as plik:
            self.assertEqual(len(plik.readlines()), len(lista) + 1)

    def test_wyniki_pomiarow(self):
        self.assertAlmostEqual(probki.skurcz_z_pomiaru(60, 59.4), 1.0)
        self.assertAlmostEqual(probki.odksztalcenie_trwale(6.3, 4.725, 5.9), (6.3 - 5.9) / (6.3 - 4.725) * 100)
        with self.assertRaises(ValueError):
            probki.odksztalcenie_trwale(6, 6, 6)


def _objetosc(c):
    suma = 0.0
    for t in c.trojkaty:
        (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = (c.wierzcholki[i] for i in t)
        suma += (x1 * (y2 * z3 - y3 * z2) - y1 * (x2 * z3 - x3 * z2) + z1 * (x2 * y3 - x3 * y2)) / 6
    return suma


if __name__ == "__main__":
    unittest.main()
