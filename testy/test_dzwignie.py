"""Rączki dźwigni: kształty, moletowanie, osie i skala ze średnicą przyssawki."""

import itertools
import math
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
    from uszczelki import bryly_regulacji as br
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
        self.assertIn("śruba M4 × 35 z nakrętką samohamowną", opis)
        w = z_doboru(50, rodzaj_osi=ps.PRET)
        self.assertIn("pręt lub gwóźdź 4 mm ucięty na 24,5 mm", ps.opis_osi(w))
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
        """Rączka nie trze o obudowę ani o cięgno, w żadnej nastawie."""
        for ksztalt, srednica in (*itertools.product(ps.RACZKI, (30, 50, 100)), (ps.PROSTA, 35), (ps.PROSTA, 200)):
            # Stały skok nie zależy od rączki inaczej niż regulowany, więc wystarczą dwie średnice.
            for regulacja in (ps.REGULACJE if srednica == 50 else (ps.POKRETLO,)):
                w = z_doboru(srednica, ksztalt_raczki=ksztalt, regulacja=regulacja)
                raczka, ciegno = bp.dzwignia(w, z_moletem=False), bp.ciegno(w) if ps.ma_ciegno(w) else None
                for nastawa, opora, nizej in podparcia(w):
                    for kat in (0, 15, 45, 75, 90):
                        with self.subTest(ksztalt=ksztalt, srednica=srednica, regulacja=regulacja, nastawa=nastawa, kat=kat):
                            self._sprawdz_polozenie(w, raczka, ciegno, opora, nizej, kat)

    def _sprawdz_polozenie(self, w, raczka, ciegno, opora, nizej, kat):
        m = ps.mechanizm(w)
        os = m.szczyt_obudowy - nizej + m.odleglosc(kat)
        w_ruchu = bp.przesunieta(bp._obrocona(raczka, kat - 90), App.Vector(0, 0, os))
        self.assertLess(w_ruchu.common(opora).Volume, 1e-3)
        self.assertLess(w_ruchu.distToShape(opora)[0], 0.01)
        if ciegno:
            # Cięgno stoi na tarczy, dopóki oś nie dojdzie do końca podłużnego otworu.
            ciegno = bp.przesunieta(ciegno, App.Vector(0, 0, max(os, m.os_sworznia)))
            self.assertLess(w_ruchu.common(ciegno).Volume, 1e-3)
            self.assertLess(ciegno.common(opora).Volume, 1e-3)


def podparcia(w):
    """[(nastawa, część pod krzywką, o ile stoi niżej niż w najwyższej nastawie)]"""
    if not ps.ma_regulacje(w):
        return [(0, bp.obudowa(w), 0.0)]
    pokretlo, s = bp.czesc_dzwigni(bp.POKRETLO, w), ps.schodki(w)
    return [(i, br.w_nastawie(pokretlo, w, i), (s.ile - 1 - i) * s.zab) for i in (0, s.ile - 1)]


class TestTrzpien(unittest.TestCase):
    """Trzpień z TPU rozciągał się przy napinaniu, więc domyślnie za tarczę ciągnie sztywna część."""

    def test_najmniejsza_bez_pokretla_zostaje_przy_tpu(self):
        for srednica, trzpien, regulacja in ((30, ps.CIEGNO, ps.POKRETLO), (35, ps.CIEGNO, ps.POKRETLO), (200, ps.CIEGNO, ps.POKRETLO)):
            w = z_doboru(srednica)
            self.assertEqual((w.trzpien, w.regulacja), (trzpien, regulacja), srednica)
        self.assertEqual(z_doboru(30, regulacja=ps.STALY).trzpien, ps.Z_TARCZA)
        opis = dobor.dobierz("przyssawka", {"zakonczenie": ps.DZWIGNIA, "srednica_przyssawki": 30, "regulacja": ps.STALY}).opis
        self.assertIn("cięgno się tu nie mieści", " ".join(opis))

    def test_naprezenie_szyjki(self):
        """Przy zakładanych 30 kPa szyjka z TPU ma pracować przy około 1 MPa, a główka mieć jeszcze większe oparcie."""
        for srednica in (30, 35, 50, 80, 120, 200):
            w = z_doboru(srednica)
            r, g = w.srednica_szyjki / 2, ps.glowka(w)
            with self.subTest(srednica=srednica):
                self.assertLess(ps.sila_teoretyczna(w) / (math.pi * r * r), 1.2)
                self.assertGreater(g.promien ** 2 - r ** 2, 0.8 * r * r)

    def test_duza_przyssawka_z_miekkim_trzpieniem_ostrzega(self):
        for srednica, trzpien, ma in ((100, ps.Z_TARCZA, True), (100, ps.CIEGNO, False), (50, ps.Z_TARCZA, False)):
            tekst = " ".join(str(u) for u in ps.uwagi(z_doboru(srednica, trzpien=trzpien)))
            self.assertEqual("rozciągnie się" in tekst, ma)

    def test_za_gruba_szyjka_dostaje_wyjasnienie(self):
        w = wartosci(ps.PARAMETRY, {**vars(z_doboru(100)), "srednica_szyjki": 48.0, "skok": 1.0, "srednica_sworznia": 2.5})
        with self.assertRaisesRegex(BladGeometrii, "za mało materiału"):
            ps.przekroj(w)


class TestRegulacja(unittest.TestCase):
    """Fabryczne przyssawki mają jeden, zwykle mały skok. Tu nastawia się go pokrętłem."""

    def test_piec_nastaw_wiekszych_niz_staly_skok(self):
        for srednica in (30, 35, 50, 100, 200):
            w = z_doboru(srednica)
            n, staly = ps.nastawy(w), z_doboru(srednica, regulacja=ps.STALY).skok
            with self.subTest(srednica=srednica):
                self.assertEqual(len(n), 3 if srednica < 34 else 5)
                self.assertAlmostEqual(n[-1], w.skok)
                self.assertAlmostEqual(n[0], 0.4 * w.skok)
                self.assertLess(n[0], staly)
                self.assertGreater(n[-1], 1.5 * staly)
        self.assertEqual([round(x, 2) for x in ps.nastawy(z_doboru(50))], [2.0, 2.75, 3.5, 4.25, 5.0])
        self.assertIn("Skok od 2 do 5 mm, co 0,75 mm", " ".join(dobor.dobierz("przyssawka", {"zakonczenie": ps.DZWIGNIA}).opis))

    def test_uniesiona_tarcza_nie_dotyka_pokretla(self):
        for srednica in (30, 35, 50, 80, 100, 150, 200):
            w = z_doboru(srednica)
            s, n = ps.schodki(w), ps.promien_trzpienia(w)
            for i, skok in enumerate(ps.nastawy(w)):
                nizej = (s.ile - 1 - i) * s.zab
                with self.subTest(srednica=srednica, skok=skok):
                    self.assertGreaterEqual(s.spod_tulei - nizej, ps.wierzch_tarczy(w, n) + skok - 1e-6)
                    self.assertGreater(s.najnizszy + s.zakres - nizej, w.grubosc_srodka + w.naddatek_szlifowania + skok)

    def test_za_duzy_skok_podaje_najwiekszy(self):
        w = wartosci(ps.PARAMETRY, {**vars(z_doboru(80)), "skok": 9.0})
        with self.assertRaisesRegex(BladGeometrii, r"Zmniejsz skok do (\d,\d) mm") as zlapany:
            ps.przekroj(w)
        w.skok = float(str(zlapany.exception).split(" do ")[1].split(" mm")[0].replace(",", "."))
        self.assertTrue(ps.przekroj(w))

    def test_pole_regulacji_tylko_z_ciegnem(self):
        for trzpien, widac in ((ps.CIEGNO, True), (ps.Z_TARCZA, False)):
            ukryte = ps.ukryte({"ksztalt_czaszy": ps.PLASKA, "zakonczenie": ps.DZWIGNIA, "trzpien": trzpien})
            self.assertEqual("regulacja" not in ukryte, widac)


@wymaga_freecad
class TestMontaz(unittest.TestCase):
    """Montaż na sucho, w kolejności z instrukcji: tarcza, cięgno, obudowa albo pierścień i pokrętło, dźwignia, oś."""

    @classmethod
    def setUpClass(cls):
        cls.zestawy = []
        for srednica, regulacja in ((30, ps.POKRETLO), (35, ps.POKRETLO), (50, ps.POKRETLO), (50, ps.STALY), (100, ps.POKRETLO), (200, ps.POKRETLO), (200, ps.STALY)):
            w = z_doboru(srednica, chwyt_raczki=ps.GLADKI, regulacja=regulacja)
            tarcza = specjalne.zbuduj(specjalne.RODZAJE["przyssawka"], w)
            cls.zestawy.append((w, tarcza, {n: bp.czesc_dzwigni(n, w) for n in bp.potrzebne_czesci(w)}))

    def test_sklad_zestawu(self):
        for w, _, c in self.zestawy:
            obudowa = (bp.PIERSCIEN, bp.POKRETLO) if ps.ma_regulacje(w) else (bp.OBUDOWA,)
            self.assertEqual(tuple(c), (bp.CIEGNO, *obudowa, bp.DZWIGNIA, bp.SWORZEN))

    def test_kazda_czesc_ma_wolna_droge(self):
        """Kolejne części wchodzą na miejsce, nie trafiając w to, co już założone."""
        for w, tarcza, c in self.zestawy:
            zalozone = [tarcza]
            for nazwa, czesc in c.items():
                w_bok = nazwa in (bp.CIEGNO, bp.SWORZEN)
                for krok in (0.0, 0.5, 2.0, 5.0, 12.0, 25.0, 50.0):
                    droga = App.Vector(0, -krok, 0) if w_bok else App.Vector(0, 0, krok)
                    with self.subTest(srednica=w.srednica_przyssawki, regulacja=w.regulacja, czesc=nazwa, krok=krok):
                        self.assertLess(sum(bp.przesunieta(czesc, droga).common(z).Volume for z in zalozone), 1e-3)
                zalozone.append(czesc)

    def test_ciegno_trzyma_glowke(self):
        for w, tarcza, c in self.zestawy:
            prowadzenie = c[bp.POKRETLO if ps.ma_regulacje(w) else bp.OBUDOWA]
            g = ps.glowka(w)
            for zamknieta in (False, True):
                ciegno = bp.czesc_dzwigni(bp.CIEGNO, w, zamknieta)
                uniesiona = bp.przesunieta(tarcza, App.Vector(0, 0, w.skok - ps.LUZ_GLOWKI if zamknieta else 0))
                with self.subTest(srednica=w.srednica_przyssawki, regulacja=w.regulacja, zamknieta=zamknieta):
                    # Do góry główka trafia na wargę cięgna.
                    self.assertGreater(bp.przesunieta(ciegno, App.Vector(0, 0, 0.6)).common(uniesiona).Volume, 3)
                    # Bokiem główka nie wyjdzie: zatrzyma ją otwór, przez który przechodzi cięgno.
                    if not zamknieta or ps.ma_regulacje(w):
                        droga = ps.promien_trzpienia(w) + ps.LUZ_TRZPIENIA - g.promien + 0.3
                        glowka = Part.makeCylinder(g.promien, g.szczyt - g.bok - 0.5, App.Vector(0, droga, g.bok))
                        if zamknieta:
                            glowka.translate(App.Vector(0, 0, w.skok))
                        self.assertGreater(glowka.common(prowadzenie).Volume, 0.01)
                        self.assertLess(droga, g.promien)

    def test_nacisk_dzwigni_trafia_na_brzeg_tarczy(self):
        for w, tarcza, c in self.zestawy:
            stoi = c[bp.PIERSCIEN if ps.ma_regulacje(w) else bp.OBUDOWA]
            podpiera = c[bp.POKRETLO if ps.ma_regulacje(w) else bp.OBUDOWA]
            with self.subTest(srednica=w.srednica_przyssawki, regulacja=w.regulacja):
                self.assertLess(c[bp.DZWIGNIA].distToShape(podpiera)[0], 0.01)
                self.assertLess(stoi.distToShape(tarcza)[0], 1e-6)
                self.assertGreaterEqual(podpiera.BoundBox.YMax, ps.mechanizm(w).szerokosc / 2)

    def test_pokretlo_stoi_na_trzech_schodkach_w_kazdej_nastawie(self):
        for w, _, c in self.zestawy:
            if not ps.ma_regulacje(w):
                continue
            s, m = ps.schodki(w), ps.mechanizm(w)
            for i in range(s.ile):
                pokretlo = br.w_nastawie(c[bp.POKRETLO], w, i)
                with self.subTest(srednica=w.srednica_przyssawki, nastawa=i):
                    self.assertLess(pokretlo.common(c[bp.PIERSCIEN]).Volume, 1e-3)
                    nizej = bp.przesunieta(pokretlo, App.Vector(0, 0, -0.1)).common(c[bp.PIERSCIEN])
                    self.assertEqual(len(nizej.Solids), ps.GRUPY_SCHODKOW)
                    self.assertAlmostEqual(pokretlo.BoundBox.ZMax, m.szczyt_obudowy - (s.ile - 1 - i) * s.zab, places=6)
                    # Obrót bez uniesienia blokują grzbiety, a po uniesieniu droga jest wolna.
                    for kat in (s.kat / 2, -s.kat / 2):
                        obrocone = pokretlo.copy()
                        obrocone.rotate(App.Vector(), App.Vector(0, 0, 1), kat)
                        self.assertGreater(obrocone.common(c[bp.PIERSCIEN]).Volume, 0.05)
                        obrocone.translate(App.Vector(0, 0, s.zakres + ps.GRZBIET + 0.05))
                        self.assertLess(obrocone.common(c[bp.PIERSCIEN]).Volume, 1e-3)

    def test_os_ma_w_ciegnie_miejsce_na_najnizsza_nastawe(self):
        for w, _, c in self.zestawy:
            if ps.ma_regulacje(w):
                for nizej in (0.0, 0.5, 1.0):
                    os = bp.przesunieta(c[bp.SWORZEN], App.Vector(0, 0, -nizej * ps.schodki(w).zakres))
                    self.assertLess(os.common(c[bp.CIEGNO]).Volume, 1e-3)

    def test_czesci_drukuja_sie_bez_podpor(self):
        for w, tarcza, c in self.zestawy:
            with self.subTest(srednica=w.srednica_przyssawki, regulacja=w.regulacja):
                self.assertEqual(zwisajace(tarcza), [])
                for nazwa in set(c) - {bp.SWORZEN, bp.DZWIGNIA}:
                    b = bp.do_druku(nazwa, w)
                    self.assertTrue(b.isValid())
                    self.assertAlmostEqual(b.BoundBox.ZMin, 0, places=6)
                    self.assertEqual((len(b.Solids), zwisajace(b)), (1, []), nazwa)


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
        self.assertEqual((w.trzpien, w.regulacja), (ps.Z_TARCZA, ps.STALY))
        self.assertAlmostEqual(b.Volume, 8659.468, places=2)


if __name__ == "__main__":
    unittest.main()
