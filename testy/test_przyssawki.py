"""Przyssawki, dźwignia i kształty osiowe: geometria, ruch i druk bez podpór."""

import math
import unittest

from pomoc import JEST_FREECAD, generator, losowe, wymaga_freecad, zwisajace
from uszczelki import dobor, osiowe, pierscienie, widocznosc
from uszczelki import przyssawki as ps
from uszczelki import technologia as tech
from uszczelki.kontur import BladGeometrii, samoprzeciecie
from uszczelki.parametry import wartosci

if JEST_FREECAD:
    import FreeCAD as App
    import Part
    from uszczelki import bryly_przyssawek as bp
    from uszczelki import obiekty, specjalne, wydruk, zalezne


def przyssawka(czasza=ps.PLASKA, zakonczenie=ps.UCHO, srednica=50.0, **reszta):
    if zakonczenie == ps.BOCZNE:
        rurka = min(reszta.get("srednica_rurki", 4.75), ps.NAJGRUBSZA_Z_BOKU)
        reszta = {**reszta, "srednica_rurki": rurka, "dlugosc_uchwytu": ps.dlugosc_gniazda(srednica, rurka)}
    return wartosci(ps.PARAMETRY, {**ps.proporcje(srednica), "srednica_przyssawki": srednica, "ksztalt_czaszy": czasza,
                                   "zakonczenie": zakonczenie, **reszta})


def polaczenia():
    for czasza in ps.CZASZE:
        for zakonczenie in ps.ZAKONCZENIA:
            if czasza == ps.PLASKA or zakonczenie not in ps.TYLKO_PLASKA:
                yield czasza, zakonczenie


class TestPrzekroj(unittest.TestCase):
    def test_kazda_wielkosc_stoi_bez_podpor(self):
        for czasza, zakonczenie in polaczenia():
            for srednica in (30, 40, 60, 100, 160):
                if zakonczenie == ps.DZWIGNIA and srednica < 40:
                    continue
                with self.subTest(czasza=czasza, zakonczenie=zakonczenie, srednica=srednica):
                    p = ps.przekroj(przyssawka(czasza, zakonczenie, srednica))
                    self.assertIsNone(samoprzeciecie(p))
                    self.assertAlmostEqual(p.zakres()[1], srednica / 2)
                    self.assertEqual([n for n in tech.nawisy(p, tech.Druk()) if not n.mostek], [])

    def test_ukryte_zostawia_tylko_potrzebne(self):
        nazwy = {p.nazwa for p in ps.PARAMETRY}
        for czasza, zakonczenie in polaczenia():
            ukryte = ps.ukryte({"ksztalt_czaszy": czasza, "zakonczenie": zakonczenie})
            self.assertLess(ukryte, nazwy)
            self.assertNotIn("srednica_przyssawki", ukryte)
        self.assertIn("otwor_ucha", widocznosc.ukryte({"ksztalt_czaszy": ps.PLASKA, "zakonczenie": ps.DZWIGNIA}))
        self.assertFalse(widocznosc.ukryte({"kod": "przepust"}) & nazwy - {"grubosc_scianki"})

    def test_sila_z_definicji_cisnienia(self):
        w = przyssawka(srednica=52, podcisnienie=40)
        self.assertAlmostEqual(ps.sila_teoretyczna(w), 0.040 * math.pi * 25 ** 2)

    def test_naddatek_znika_po_szlifowaniu(self):
        """Po starciu naddatku zostaje dokładnie ta sama czasza, z tym samym brzegiem i rowkiem podciśnienia."""
        for czasza, zakonczenie in polaczenia():
            bez, z_naddatkiem = (ps.przekroj(przyssawka(czasza, zakonczenie, naddatek_szlifowania=n)) for n in (0, 0.2))
            with self.subTest(czasza=czasza, zakonczenie=zakonczenie):
                self.assertAlmostEqual(z_naddatkiem.zakres()[3] - bez.zakres()[3], 0.2)
                styk = tech.szerokosc_styku(bez, 0.02)
                self.assertAlmostEqual(z_naddatkiem.pole() - bez.pole(), 0.2 * styk, delta=0.02)
                self.assertIsNone(samoprzeciecie(z_naddatkiem))
                self.assertEqual([n for n in tech.nawisy(z_naddatkiem, tech.Druk()) if not n.mostek], [])

    def test_szyjka_rosnie_z_rurka(self):
        self.assertAlmostEqual(ps.promien_szyjki(przyssawka(zakonczenie=ps.PRZYLACZE, srednica_rurki=4.75)), 7)
        self.assertAlmostEqual(ps.promien_szyjki(przyssawka(zakonczenie=ps.PRZYLACZE, srednica_rurki=12)), 8.3)

    def test_zrozumiale_bledy(self):
        for dane, wzor in ((dict(czasza=ps.DZWONOWA, zakonczenie=ps.DZWIGNIA), "Zmień czaszę na płaską"),
                           (dict(czasza=ps.DZWONOWA, zakonczenie=ps.BOCZNE), "Zmień czaszę na płaską"),
                           (dict(zakonczenie=ps.BOCZNE, srednica=18.0), "co najmniej 2[0-9]"), (dict(zakonczenie=ps.DZWIGNIA, srednica=30.0), "cieńszą oś"),
                           (dict(srednica=16.0, srednica_szyjki=14.0), "co najmniej"), (dict(grubosc_srodka=0.8, grubosc_brzegu=2.0), "cieńsza od brzegu"),
                           (dict(czasza=ps.MIESZKOWA, srednica=16.0), "co najmniej")):
            with self.subTest(dane), self.assertRaisesRegex(BladGeometrii, wzor):
                ps.przekroj(przyssawka(**dane))


class TestBoczneGniazdo(unittest.TestCase):
    def test_niska_przyssawka_do_chwytaka(self):
        """Rurka 4 mm z boku: całość ma 6,8 mm, czyli rurkę, dno i 1,2 mm stropu."""
        d = dobor.dobierz("przyssawka", {"zakonczenie": ps.BOCZNE, "srednica_przyssawki": 30, "typowa_rurka": "wężyk 4 mm",
                                           "mocowanie": pierscienie.BEZ})
        w = wartosci(ps.PARAMETRY, d.parametry)
        g = ps.gniazdo_boczne(w)
        self.assertAlmostEqual(2 * g.promien, 3.8)
        self.assertAlmostEqual(g.szczyt, 0.2 + w.grubosc_srodka + 3.8 + ps.NAD_RURKA)
        self.assertAlmostEqual(ps.przekroj(w).zakres()[3], g.szczyt)
        self.assertLessEqual(g.koniec, 15 - ps.WOLNY_BRZEG)
        self.assertIn("6,8 mm", d.opis[1])
        self.assertLess(ps.promien_otworu(w) + 0.5, g.promien)     # próg zatrzymuje rurkę
        self.assertIn("jezyczek", ps.ukryte(d.parametry))

    def test_gruba_rurka_ma_isc_od_gory(self):
        w = wartosci(ps.PARAMETRY, {"zakonczenie": ps.BOCZNE, "srednica_przyssawki": 80, "srednica_rurki": 8})
        with self.assertRaisesRegex(BladGeometrii, "od góry"):
            ps.przekroj(w)


class TestKrzywka(unittest.TestCase):
    def test_skok_i_rygiel(self):
        """Odległość rośnie do najwyższego punktu, a potem cofa się o rygiel: dźwignia nie otworzy się sama."""
        for skok in (1, 2.5, 5):
            m = ps.mechanizm(przyssawka(zakonczenie=ps.DZWIGNIA, srednica=80, skok=skok))
            ruch = [m.odleglosc(k) for k in range(91)]
            szczyt = max(range(91), key=lambda k: ruch[k])
            with self.subTest(skok):
                self.assertAlmostEqual(ruch[90] - ruch[0], skok)
                self.assertAlmostEqual(max(ruch) - ruch[90], ps.RYGIEL, places=2)
                self.assertEqual(ruch[:szczyt + 1], sorted(ruch[:szczyt + 1]))
                self.assertGreater(szczyt, 45)

    def test_sruba_ma_miejsce_na_nakretke(self):
        for srednica in (40, 80, 120):
            w = przyssawka(zakonczenie=ps.DZWIGNIA, srednica=srednica)
            gwint, dlugosc = ps.sruba(w)
            self.assertEqual(gwint, "M4")
            self.assertGreaterEqual(dlugosc, ps.mechanizm(w).szerokosc + 5)


class TestOsiowe(unittest.TestCase):
    def test_wymiary(self):
        k = osiowe.kapturek(wartosci(osiowe.KAPTUREK, {"srednica_rurki": 4.75, "zacisk": 0, "dlugosc": 10}))
        self.assertAlmostEqual(k.zakres()[1], 4.75 / 2 + 1.3)
        z = osiowe.korek(wartosci(osiowe.KOREK, {"srednica_wewnetrzna": 20, "srednica_kolnierza": 24, "wcisk": 0.5}))
        self.assertAlmostEqual(max(u for u, v in z.obrys.lamana() if v > 2.5), 10.5)
        v = osiowe.v_ring(wartosci(osiowe.V_RING, {"srednica_walka": 20, "naciag_v": 5}))
        self.assertAlmostEqual(v.zakres()[0], 9.5)

    def test_losowe_wymiary_bez_podpor(self):
        los = generator(30)
        for parametry, funkcja in ((osiowe.KAPTUREK, osiowe.kapturek), (osiowe.KOREK, osiowe.korek), (osiowe.V_RING, osiowe.v_ring)):
            udane = 0
            for _ in range(120):
                dane = losowe(parametry, los, 0.4)
                with self.subTest(funkcja.__name__, dane=dane):
                    try:
                        p = funkcja(wartosci(parametry, dane))
                    except BladGeometrii:
                        continue
                    udane += 1
                    self.assertIsNone(samoprzeciecie(p))
                    self.assertEqual([n for n in tech.nawisy(p, tech.Druk()) if not n.mostek], [])
            self.assertGreater(udane, 40, funkcja.__name__)


class TestDoborPrzyssawki(unittest.TestCase):
    def test_przewod_hamulcowy_z_listy(self):
        for zakonczenie in (ps.UCHWYT, ps.PRZYLACZE, ps.BOCZNE):
            d = dobor.dobierz("przyssawka", {"zakonczenie": zakonczenie})
            self.assertEqual(d.parametry["srednica_rurki"], 4.75)
        d = dobor.dobierz("przyssawka", {"zakonczenie": ps.UCHWYT, "typowa_rurka": dobor.WLASNA, "srednica_rurki": 7.3})
        self.assertEqual(d.parametry["srednica_rurki"], 7.3)

    def test_wykonczenie_spodu(self):
        szlif, plyta = (dobor.dobierz("przyssawka", {"wykonczenie_spodu": x}).parametry for x in (dobor.SZLIFOWANY, dobor.Z_PLYTY))
        self.assertEqual((szlif["naddatek_szlifowania"], plyta["naddatek_szlifowania"]), (0.2, 0.0))
        self.assertEqual(szlif["grubosc_brzegu"], plyta["grubosc_brzegu"])
        self.assertIn("wyszlifuj", str(ps.uwagi(wartosci(ps.PARAMETRY, szlif))[0]))
        self.assertIn("gładka płyta", str(ps.uwagi(wartosci(ps.PARAMETRY, plyta))[0]))

    def test_powierzchnia_wybiera_czasze(self):
        self.assertEqual(dobor.dobierz("przyssawka", {"powierzchnia": dobor.WYPUKLA}).parametry["ksztalt_czaszy"], ps.DZWONOWA)
        d = dobor.dobierz("przyssawka", {"powierzchnia": dobor.WYPUKLA, "zakonczenie": ps.DZWIGNIA})
        self.assertEqual(d.parametry["ksztalt_czaszy"], ps.PLASKA)
        self.assertIn("płaską tarczą", " ".join(d.opis))

    def test_ukryte_pomiary_naprawde_nic_nie_zmieniaja(self):
        """Pole, którego nie widać, nie może wpływać na wynik."""
        for kod, przypadek in dobor.PRZYPADKI.items():
            wybory = [p for p in przypadek.parametry if p.opcje]
            for p in wybory:
                for opcja in p.opcje:
                    pomiary = {q.nazwa: q.domyslna for q in przypadek.parametry} | {p.nazwa: opcja}
                    for nazwa in dobor.ukryte_pomiary(kod, pomiary):
                        q = next(x for x in przypadek.parametry if x.nazwa == nazwa)
                        inna = q.opcje[-1] if q.opcje else q.domyslna * 1.2
                        with self.subTest(kod, wybor=opcja, ukryty=nazwa):
                            try:
                                self.assertEqual(dobor.dobierz(kod, pomiary).parametry, dobor.dobierz(kod, {**pomiary, nazwa: inna}).parametry)
                            except BladGeometrii:
                                self.assertNotEqual(kod, "przyssawka")


@wymaga_freecad
class TestBryly(unittest.TestCase):
    def test_gotowa_bryla_stoi_bez_podpor(self):
        """Liczone na siatce, więc obejmuje też ucho, uchwyt i języczek."""
        for czasza, zakonczenie in polaczenia():
            for srednica, rurka, naddatek in ((40, 4.75, 0.2), (90, 12, 0)):
                w = przyssawka(czasza, zakonczenie, srednica, srednica_rurki=rurka, naddatek_szlifowania=naddatek)
                with self.subTest(czasza=czasza, zakonczenie=zakonczenie, srednica=srednica):
                    b = specjalne.zbuduj(specjalne.RODZAJE["przyssawka"], w)
                    self.assertEqual(zwisajace(b), [])
                    self.assertAlmostEqual(b.BoundBox.ZMin, 0, places=6)

    def test_rurka_z_boku(self):
        """Rurka wchodzi ciasno do progu, a powietrze ma drogę od niej aż pod tarczę."""
        for srednica, rurka in ((22, 4), (30, 4), (30, 4.75), (60, 6)):
            w = przyssawka(zakonczenie=ps.BOCZNE, srednica=srednica, srednica_rurki=rurka, naddatek_szlifowania=0.2)
            b, g = specjalne.zbuduj(specjalne.RODZAJE["przyssawka"], w), ps.gniazdo_boczne(w)
            x = App.Vector(1, 0, 0)

            def walec(promien, dlugosc, od):
                return Part.makeCylinder(promien, dlugosc, App.Vector(od, 0, g.os), x)
            with self.subTest(srednica=srednica, rurka=rurka):
                self.assertLess(b.common(walec(g.promien - 0.01, 60, g.poczatek + 0.01)).Volume, 1e-3)
                self.assertGreater(b.common(walec(rurka / 2, 60, g.poczatek)).Volume, 3)
                self.assertGreater(b.common(walec(rurka / 2, 0.9, g.poczatek - 0.95)).Volume, 0.5)
                # Kanał poziomy spotyka się z pionem, a pion wychodzi pod tarczą.
                otwor = ps.promien_otworu(w) - 0.05
                self.assertLess(b.common(walec(otwor, 60, 0)).Volume, 1e-3)
                self.assertLess(b.common(Part.makeCylinder(otwor, g.os, App.Vector(0, 0, -1))).Volume, 1e-3)
                self.assertAlmostEqual(b.BoundBox.XMax, srednica / 2, places=3)

    def test_losowe_wymiary_daja_bryle_albo_opisany_blad(self):
        los, udane = generator(31), 0
        for _ in range(60):
            dane = losowe(ps.PARAMETRY, los, 0.4)
            with self.subTest(dane):
                try:
                    self.assertTrue(specjalne.zbuduj(specjalne.RODZAJE["przyssawka"], wartosci(ps.PARAMETRY, dane)).isValid())
                    udane += 1
                except BladGeometrii as blad:
                    self.assertNotRegex(str(blad), "niepoprawna|więcej niż jedna|Open CASCADE")
        self.assertGreater(udane, 25)

    def test_uchwyt_trzyma_rurke(self):
        """Rurka mieści się w uchwycie bez kolizji, ale nie wypadnie przez węższy wlot."""
        for srednica in (4.75, 8, 15):
            w = przyssawka(zakonczenie=ps.UCHWYT, srednica=80, srednica_rurki=srednica)
            b, os = specjalne.zbuduj(specjalne.RODZAJE["przyssawka"], w), bp.oko_uchwytu(w).os

            def rurka(z):
                return Part.makeCylinder(srednica / 2 - 0.01, 60, App.Vector(0, -30, z), App.Vector(0, 1, 0))
            with self.subTest(srednica):
                self.assertLess(b.common(rurka(os)).Volume, 1e-3)
                self.assertGreater(b.common(rurka(os + srednica * 0.45)).Volume, 1)

    def test_powietrze_dochodzi_pod_czasze(self):
        for czasza in ps.CZASZE:
            w = przyssawka(czasza, ps.PRZYLACZE, naddatek_szlifowania=0.2)
            b = specjalne.zbuduj(specjalne.RODZAJE["przyssawka"], w)
            kanal = Part.makeCylinder(ps.promien_otworu(w) - 0.05, b.BoundBox.ZMax + 2, App.Vector(0, 0, -1))
            wezyk = Part.makeCylinder(w.srednica_rurki / 2, w.dlugosc_uchwytu, App.Vector(0, 0, ps.podstawa_zakonczenia(w) + 0.01))
            with self.subTest(czasza):
                self.assertLess(b.common(kanal).Volume, 1e-6)
                # Zadziory wchodzą w wężyk, ale dopiero przy ściance.
                self.assertGreater(b.common(wezyk).Volume, 1)
                self.assertLess(b.common(wezyk).Volume, 0.2 * wezyk.Volume)

    def test_grzybek_wchodzi_w_plytke(self):
        w = przyssawka(zakonczenie=ps.GRZYBEK, otwor_grzybka=8, grubosc_plytki=3)
        b, z = specjalne.zbuduj(specjalne.RODZAJE["przyssawka"], w), ps.podstawa_zakonczenia(w)
        plytka = Part.makeBox(40, 40, 3, App.Vector(-20, -20, z)).cut(Part.makeCylinder(4, 10, App.Vector(0, 0, z - 3)))
        self.assertLess(b.common(plytka).Volume, 1e-3)
        self.assertGreater(b.common(Part.makeCylinder(20, 5, App.Vector(0, 0, z + 3.1))).BoundBox.XLength, 8.5)


@wymaga_freecad
class TestDzwignia(unittest.TestCase):
    """Montaż na sucho: konstytucja projektów każe sprawdzić użycie, a nie samą bryłę."""

    def _zestaw(self, srednica=50, **reszta):
        w = przyssawka(zakonczenie=ps.DZWIGNIA, srednica=srednica, **reszta)
        return w, specjalne.zbuduj(specjalne.RODZAJE["przyssawka"], w)

    def test_obrot_bez_kolizji(self):
        for srednica, skok, naddatek in ((40, 2.5, 0), (60, 4, 0.2), (100, 2.5, 0)):
            w, b = self._zestaw(srednica, skok=skok, naddatek_szlifowania=naddatek)
            m, obudowa = ps.mechanizm(w), bp.obudowa(w)
            # Brzeg tarczy zostaje na miejscu; unosi się tylko to, co przechodzi przez obudowę.
            trzpien = b.common(Part.makeCylinder(ps.promien_szyjki(w) + 0.01, 80, App.Vector(0, 0, w.naddatek_szlifowania + w.grubosc_srodka)))
            for kat in range(0, 91, 10):
                os = m.szczyt_obudowy + m.odleglosc(kat)
                raczka = bp.przesunieta(bp._obrocona(bp.dzwignia(w), kat - 90), App.Vector(0, 0, os))
                uniesiony = bp.przesunieta(trzpien, App.Vector(0, 0, os - m.os_sworznia))
                with self.subTest(srednica=srednica, kat=kat):
                    self.assertLess(raczka.common(obudowa).Volume, 1e-3)
                    self.assertLess(raczka.distToShape(obudowa)[0], 0.01)
                    self.assertLess(raczka.common(uniesiony).Volume, 1e-3)
                    self.assertLess(uniesiony.common(obudowa).Volume, 1e-3)

    def test_obudowa_lezy_na_brzegu_tarczy(self):
        w, b = self._zestaw(naddatek_szlifowania=0.2)
        obudowa = bp.obudowa(w)
        self.assertLess(b.common(obudowa).Volume, 1e-3)
        self.assertLess(b.distToShape(obudowa)[0], 1e-6)
        self.assertLess(obudowa.BoundBox.YMax, w.srednica_przyssawki / 2 - 2)

    def test_sworzen_przechodzi_przez_trzpien_i_raczke(self):
        w, b = self._zestaw()
        os = App.Vector(0, 0, ps.mechanizm(w).os_sworznia)
        sworzen = bp.czesc_dzwigni(bp.SWORZEN, w)
        self.assertAlmostEqual(sworzen.CenterOfMass.z, os.z)
        for nazwa, czesc in (("przyssawka", b), ("dźwignia", bp.czesc_dzwigni(bp.DZWIGNIA, w))):
            self.assertLess(czesc.common(sworzen).Volume, 1e-3, nazwa)

    def test_sztywne_czesci_bez_podpor(self):
        for srednica in (40, 80, 120):
            w, _ = self._zestaw(srednica)
            for nazwa in (bp.OBUDOWA, bp.DZWIGNIA):
                b = bp.do_druku(nazwa, w)
                with self.subTest(nazwa, srednica=srednica):
                    self.assertEqual(zwisajace(b), [])
                    self.assertAlmostEqual(b.BoundBox.ZMin, 0, places=6)

    def test_obiekty_ida_za_przyssawka(self):
        dok = App.newDocument("Dzwignia", hidden=True)
        try:
            u = obiekty.utworz_specjalna(dok, "przyssawka", {"zakonczenie": ps.DZWIGNIA})
            dok.recompute()
            czesci = zalezne.utworz_dzwignie(u)
            dok.recompute()
            self.assertEqual([o.Czesc for o in czesci], [bp.OBUDOWA, bp.DZWIGNIA, bp.SWORZEN])
            self.assertEqual(zalezne.utworz_dzwignie(u), czesci)
            przed = czesci[0].Shape.BoundBox.YLength
            u.SrednicaPrzyssawki = 70
            zalezne.zamknij_dzwignie(u, True)
            dok.recompute()
            self.assertAlmostEqual(czesci[0].Shape.BoundBox.YLength - przed, 20, places=1)
            self.assertLess(czesci[1].Shape.BoundBox.ZMax, 60)
            self.assertTrue(all(o.isValid() for o in dok.Objects))
            self.assertRegex(" ".join(czesci[1].Wyniki), "M4 × ")
            # Przejście na sztywne cięgno dokłada jedną część, a powrót ją usuwa.
            u.Trzpien, u.SrednicaSzyjki = ps.CIEGNO, 11
            dok.recompute()
            self.assertTrue(zalezne.mechanizm_niepelny(u))
            pelny = zalezne.utworz_dzwignie(u)
            dok.recompute()
            self.assertEqual([o.Czesc for o in pelny], [bp.CIEGNO, bp.OBUDOWA, bp.DZWIGNIA, bp.SWORZEN])
            u.Regulacja = ps.POKRETLO
            dok.recompute()
            pelny = zalezne.utworz_dzwignie(u)
            dok.recompute()
            self.assertEqual([o.Czesc for o in pelny], [bp.CIEGNO, bp.PIERSCIEN, bp.POKRETLO, bp.DZWIGNIA, bp.SWORZEN])
            self.assertTrue(all(o.Zamknieta and o.isValid() for o in pelny))
            self.assertFalse(zalezne.mechanizm_niepelny(u))
            u.Trzpien, u.Regulacja = ps.Z_TARCZA, ps.STALY
            dok.recompute()
            czesci = zalezne.utworz_dzwignie(u)
            dok.recompute()
            self.assertEqual([o.Czesc for o in czesci], [bp.OBUDOWA, bp.DZWIGNIA, bp.SWORZEN])
            u.Zakonczenie = ps.UCHO
            dok.recompute()
            self.assertIn("trzpienia pod dźwignię", czesci[1].getStatusString())
        finally:
            App.closeDocument(dok.Name)

    def test_zapis_osobno_tpu_i_sztywne(self):
        import os
        import tempfile
        dok = App.newDocument("Zapis", hidden=True)
        try:
            u = obiekty.utworz_specjalna(dok, "przyssawka", {"zakonczenie": ps.DZWIGNIA})
            dok.recompute()
            zalezne.utworz_dzwignie(u)
            dok.recompute()
            pliki, _ = wydruk.zapisz_do_druku(u, os.path.join(tempfile.mkdtemp(), "p.3mf"))
            self.assertEqual([os.path.basename(p) for p in pliki], ["p.3mf", "p - czesci sztywne.3mf"])
            self.assertTrue(all(os.path.getsize(p) > 5000 for p in pliki))
        finally:
            App.closeDocument(dok.Name)


@wymaga_freecad
class TestUstawieniaDruku(unittest.TestCase):
    def test_szew_i_obrzeze(self):
        dok = App.newDocument("Druk", hidden=True)
        try:
            p, k = (obiekty.utworz_specjalna(dok, kod) for kod in ("przyssawka", "kapturek"))
            dok.recompute()
            przyssawka_, kapturek = (wydruk.ustawienia(o)[2] for o in (p, k))
            self.assertEqual((przyssawka_["seam_position"], przyssawka_.get("brim_type")), ("random", None))
            self.assertEqual((kapturek["seam_position"], kapturek["brim_type"]), ("aligned", "outer_and_inner"))
            self.assertEqual(tech.ustawienia_prusa(kapturek)["first_layer_height"], "0.2")
        finally:
            App.closeDocument(dok.Name)


@wymaga_freecad
class TestBezPodpor(unittest.TestCase):
    def test_wszystkie_specjalne(self):
        for kod, r in specjalne.RODZAJE.items():
            with self.subTest(kod):
                self.assertEqual(zwisajace(specjalne.zbuduj(r, wartosci(r.parametry))), [])

    def test_dawna_membrana_zostaje_w_srodku(self):
        dok = App.newDocument("Membrana", hidden=True)
        try:
            u = obiekty.utworz_specjalna(dok, "membrana", {"polozenie_membrany": specjalne.W_SRODKU})
            dok.recompute()
            objetosc = u.Shape.Volume
            u.removeProperty("PolozenieMembrany")
            u.Proxy.onDocumentRestored(u)
            u.touch()
            dok.recompute()
            self.assertEqual(u.PolozenieMembrany, specjalne.W_SRODKU)
            self.assertAlmostEqual(u.Shape.Volume, objetosc)
        finally:
            App.closeDocument(dok.Name)


if __name__ == "__main__":
    unittest.main()
