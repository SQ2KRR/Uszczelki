"""Panel w uruchomionym FreeCAD. Wymaga interfejsu graficznego."""

import os
import tempfile
import unittest

from pomoc import JEST_FREECAD

if JEST_FREECAD:
    import FreeCAD as App
JEST_OKNO = JEST_FREECAD and bool(App.GuiUp)
if JEST_OKNO:
    import FreeCADGui as Gui
    import Part
    from PySide import QtCore, QtGui, QtWidgets
    from uszczelki import dobor, korek_gwintowany, materialy, obiekty, przyssawki, wlasne_profile
    from uszczelki import obliczenia as obl
    from uszczelki.gui import panel as modul_panelu
    from uszczelki.gui.okno_materialow import OknoMaterialow
    from uszczelki.gui.okno_pomocy import DZIALY, OknoPomocy
    from uszczelki.gui.okno_probek import OknoProbek
    from uszczelki.przekroje import PRZEKROJE
    from uszczelki.zastosowania import ZASTOSOWANIA


def zdarzenia():
    for _ in range(5):
        QtWidgets.QApplication.processEvents()


@unittest.skipUnless(JEST_OKNO, "wymaga uruchomionego FreeCAD z oknem")
class TestPanel(unittest.TestCase):
    def setUp(self):
        Gui.activateWorkbench("UszczelkiWorkbench")
        self.dok = App.newDocument("Panel")
        self.p = modul_panelu.pokaz_panel()
        self.p.ustaw_tryb(True)
        self.p.zegar_doboru.stop()
        self.p.stan.__init__()
        self.p.odswiez_wszystko()

    def tearDown(self):
        self.p.zegar.stop()
        self.p.zegar_doboru.stop()
        self.p._nowa()
        Gui.Selection.clearSelection()
        App.closeDocument(self.dok.Name)
        zdarzenia()

    def _wpisz(self, nazwa, wartosc):
        """Zmiana pola jak z klawiatury i od razu przeliczenie."""
        kontrolka = self.p.pola[nazwa].kontrolka
        if isinstance(kontrolka, QtWidgets.QComboBox):
            kontrolka.setCurrentText(wartosc)
        else:
            kontrolka.setValue(wartosc)
        self.p.zegar.stop()
        self.p._zastosuj()

    def _pokrywa(self):
        b = self.dok.addObject("Part::Box", "Pokrywa")
        b.Length, b.Width, b.Height = 120, 80, 8
        self.dok.recompute()
        return b

    def _zaznacz(self, obj, *elementy):
        Gui.Selection.clearSelection()
        for e in elementy or ("",):
            Gui.Selection.addSelection(self.dok.Name, obj.Name, e)

    def test_kolko_nie_zmienia_wartosci(self):
        for nazwa, pole in self.p.pola.items():
            k = pole.kontrolka
            if not isinstance(k, (QtWidgets.QAbstractSpinBox, QtWidgets.QComboBox)):
                continue
            odczyt = k.currentText if isinstance(k, QtWidgets.QComboBox) else k.value
            przed = odczyt()
            for fokus in (False, True):
                if fokus:
                    k.setFocus()
                kolko = QtGui.QWheelEvent(QtCore.QPointF(5, 5), k.mapToGlobal(QtCore.QPointF(5, 5)), QtCore.QPoint(0, 0), QtCore.QPoint(0, 120),
                                          QtCore.Qt.MouseButton.NoButton, QtCore.Qt.KeyboardModifier.NoModifier, QtCore.Qt.ScrollPhase.NoScrollPhase, False)
                QtWidgets.QApplication.sendEvent(k, kolko)
                self.assertEqual(odczyt(), przed, nazwa)

    def _dobierz(self, kod, **pomiary):
        self.p.lista_doboru.setCurrentIndex(self.p.lista_doboru.findData(kod))
        for pole in self.p.pola_doboru[kod]:
            if pole.parametr.nazwa in pomiary:
                wartosc = pomiary[pole.parametr.nazwa]
                (pole.kontrolka.setCurrentText if isinstance(wartosc, str) else pole.kontrolka.setValue)(wartosc)
        self.p._dobierz()

    def test_dobor_kazdego_przypadku_daje_bryle(self):
        for kod in dobor.PRZYPADKI:
            with self.subTest(kod):
                self.p._nowa()
                self._dobierz(kod)
                self.assertTrue(self.p.wynik_doboru.text())
                self.p._utworz()
                self.assertTrue(self.p.stan.obiekt.isValid(), self.p.komunikat.text())
                self.assertNotIn("■", self.p.komunikat.text())

    def test_dobor_zmienia_biezaca_uszczelke(self):
        self._wpisz("skurcz_xy", 1.5)
        self._dobierz("czapka", srednica_czapki=62.0)
        self.p._utworz()
        obj, przed = self.p.stan.obiekt, self.p.stan.obiekt.Shape.Volume
        self._dobierz("czapka", srednica_czapki=62.4)
        self.p.zegar.stop()
        self.p._zastosuj()
        self.assertEqual(self.p.stan.obiekt.Name, obj.Name)
        self.assertNotAlmostEqual(obj.Shape.Volume, przed, places=1)
        self.assertAlmostEqual(obj.SkurczXy, 1.5)

    def test_nieudany_dobor_nic_nie_zmienia(self):
        przed = (self.p.stan.kod, dict(self.p.stan.dane))
        self._dobierz("czapka", srednica_czapki=61.0)
        self.assertIn("muszą rosnąć", self.p.komunikat.text())
        self.assertEqual((self.p.stan.kod, self.p.stan.dane), przed)
        self._dobierz("czapka", srednica_czapki=62.0)

    def test_pomiary_nie_gina_przy_zmianie_przypadku(self):
        self._dobierz("blacha", grubosc_blachy=1.2)
        self._dobierz("przewod")
        self._dobierz("blacha")
        self.assertAlmostEqual(self.p.stan.dane["grubosc_krawedzi_panelu"], 1.3)

    # --- Wspólny standard paneli ---

    def _prosty(self):
        self.p.ustaw_tryb(False)
        self.p._nowa()

    def _przelicz_dobor(self):
        """Zamiast czekać na zegar, tak samo jak przy zmianie z klawiatury."""
        self.assertTrue(self.p.zegar_doboru.isActive())
        self.p._dobierz()

    def test_tryb_prosty_pokazuje_dwa_kroki(self):
        self._prosty()
        widoczne = [k for k, s in self.p.sekcje.items() if not s.isHidden()]
        self.assertEqual(widoczne, ["dobor", "material"])
        # Nagłówek kroku jest wspólny dla dodatków: numer w kółku, strzałka i tytuł.
        self.assertEqual(self.p.sekcje["material"].naglowek._krok[:2], ("Materiał i dysza", 2))
        self.assertEqual(self.p.sekcje["material"].naglowek.text(), "▾  Materiał i dysza")
        self.assertFalse(self.p.sekcje["material"].naglowek.icon().isNull())
        self.p.ustaw_tryb(True)
        self.assertGreater(len([s for s in self.p.sekcje.values() if not s.isHidden()]), 8)
        self.assertEqual(self.p.sekcje["material"].naglowek._krok[:2], ("Materiał i dysza", 0))

    def test_wspolne_elementy_panelu(self):
        from uszczelki.panel_wspolny import OpisOpcji, PrzelacznikTrybu, bez_podpowiedzi
        self.assertIsInstance(self.p.wybor_trybu, PrzelacznikTrybu)
        opis = self.p.glowny.findChild(OpisOpcji)
        QtWidgets.QApplication.sendEvent(self.p.lista_doboru, QtCore.QEvent(QtCore.QEvent.Type.Enter))
        self.assertIn("Co masz uszczelnić", opis.tresc.text())
        for zaawansowany in (False, True):
            self.p.ustaw_tryb(zaawansowany)
            zdarzenia()
            self.assertEqual(bez_podpowiedzi(self.p), [], f"zaawansowany={zaawansowany}")
        # Listy wyboru mają rysunek przekroju przy pozycjach.
        self.assertFalse(self.p.lista_doboru.itemIcon(0).isNull())
        self.assertFalse(self.p.lista_rodzajow.itemIcon(0).isNull())

    def test_dokumentacja_modelu(self):
        from uszczelki import dokumentacja, dokumentacja_wspolna
        self._dobierz("pokrywa")
        self.p._utworz()
        d = dokumentacja.dokument_modelu(self.p.stan.obiekt)
        self.assertEqual(len(d.czesci), 1)
        self.assertTrue(d.rysunki and d.parametry and d.druk and d.uwagi)
        widoki = dokumentacja_wspolna.obrazy(d, (600, 400))
        self.assertIn("wnetrze", widoki)
        self.assertNotIn("rozstrzelony", widoki)
        self.assertIs(App.ActiveDocument, self.dok)
        plik = os.path.join(tempfile.mkdtemp(), "uszczelka.pdf")
        dokumentacja_wspolna.zapisz_pdf(d, plik, widoki)
        self.assertGreater(os.path.getsize(plik), 20000)

    def test_dokumentacja_przyssawki_z_mechanizmem_ma_widok_rozstrzelony(self):
        from uszczelki import dokumentacja, dokumentacja_wspolna
        self._dobierz("przyssawka", zakonczenie="dźwignia")
        self.p._utworz()
        d = dokumentacja.dokument_modelu(self.p.stan.obiekt)
        self.assertGreater(len(d.czesci), 2)
        widoki = dokumentacja_wspolna.obrazy(d, (600, 400))
        self.assertIn("rozstrzelony", widoki)
        # Kolejność składania mechanizmu program podaje w uwagach obiektu.
        self.assertTrue(any("Mechanizm" in u for u in d.uwagi), d.uwagi)

    def test_prosty_dobiera_sam_a_zaawansowany_czeka(self):
        self._prosty()
        self.p.lista_doboru.setCurrentIndex(self.p.lista_doboru.findData("przyssawka"))
        self._przelicz_dobor()
        self.assertEqual(self.p.stan.kod, "przyssawka")
        self.p.ustaw_tryb(True)
        self.p.lista_doboru.setCurrentIndex(self.p.lista_doboru.findData("pokrywa"))
        self.assertFalse(self.p.zegar_doboru.isActive())
        self.assertEqual(self.p.stan.kod, "przyssawka")

    def test_prosty_mowi_o_recznych_zmianach(self):
        self._dobierz("pokrywa")
        self._prosty()
        self.assertTrue(self.p.reczne_zmiany.isHidden())
        self.p.ustaw_tryb(True)
        self._wpisz("wysokosc", 3.6)
        self.p.ustaw_tryb(False)
        self.assertIn("wysokość przekroju", self.p.reczne_zmiany.text())
        self.p.ustaw_tryb(True)
        self.p._ustaw_rodzaj("x_ring")
        self.p.ustaw_tryb(False)
        self.assertIn("zmieniono rodzaj", self.p.reczne_zmiany.text())

    def test_pomiary_wracaja_z_dokumentu(self):
        self._dobierz("przewod", srednica_kabla=6.3)
        self.p._utworz()
        obj = self.p.stan.obiekt
        self._dobierz("blacha")
        self.p._nowa()
        self.p.wczytaj_obiekt(obj)
        self.assertEqual(self.p.lista_doboru.currentData(), "przewod")
        self.assertAlmostEqual(self.p.pomiary["przewod"]["srednica_kabla"], 6.3)
        obj.PomiaryDoboru = '["przypadek z przyszłości", {}]'
        self.p.wczytaj_obiekt(obj)
        self.assertIsNone(self.p.stan.dobor)

    def test_szukanie_otwiera_ustawienie_rodzaj_i_przypadek(self):
        s = self.p.wyszukiwarka
        s.pole.setText("glebokosc rowka")
        self.assertTrue(any("Luz głębokości" in t.nazwa for t in s.trafienia), [t.nazwa for t in s.trafienia])
        for fraza in ("oring", "o-ring", "O ring"):
            s.pole.setText(fraza)
            self.assertTrue(s.trafienia[0].nazwa.startswith("O-ring"), fraza)
        s.pole.setText("mieszek")
        s.otworz(0)
        self.assertEqual(self.p.stan.kod, "mieszek")
        self.p.ustaw_tryb(False)
        s.pole.setText("przyssawka")
        s.otworz(0)
        self.assertEqual(self.p.lista_doboru.currentData(), "przyssawka")
        s.pole.setText("qwerty")
        self.assertEqual(s.trafienia, [])
        self.assertIn("Nic nie pasuje", s.wyniki.item(0).text())
        s.pole.clear()

    def test_przelacznik_podpowiedzi(self):
        zdarzenie = QtGui.QHelpEvent(QtCore.QEvent.Type.ToolTip, QtCore.QPoint(2, 2), QtCore.QPoint(2, 2))
        n = self.p.naglowek
        n.dymki.setChecked(True)
        self.assertFalse(n.eventFilter(self.p.lista_doboru, zdarzenie))
        n.dymki.setChecked(False)
        self.assertTrue(n.eventFilter(self.p.lista_doboru, zdarzenie))
        self.assertFalse(n.eventFilter(n.dymki, zdarzenie))
        self.assertFalse(n.eventFilter(Gui.getMainWindow(), zdarzenie))
        n.dymki.setChecked(True)

    def test_wyglad_wspolny_dla_dodatkow_zmienia_sie_od_razu(self):
        from uszczelki import wyglad
        for motyw in ("jasny", "ciemny", ""):
            wyglad.ustaw_wyglad(motyw)
            petla = QtCore.QEventLoop()
            QtCore.QTimer.singleShot(200, petla.quit)
            petla.exec()
            self.assertEqual(self.p.barwy["nazwa"], motyw or wyglad.nazwa_motywu())

    def test_wartosc_spoza_zakresu_jest_poprawiana(self):
        k = self.p.pola["srednica"].kontrolka
        k.lineEdit().setText("99999")
        k.interpretText()
        self.assertEqual(k.value(), k.maximum())

    def test_podpory_i_druk_na_plasko(self):
        self.p._ustaw_rodzaj("profil_d")
        self._wpisz("srednica_walka", 150.0)
        self._wpisz("srednica_otworu", 150.4)
        self._wpisz("zabudowa", obl.W_WALKU)
        self.assertIn("Potrzebne podpory", self.p.stan_podpor.text())
        self.assertFalse(self.p.przycisk_podpor.isHidden())
        self.p.przycisk_podpor.click()
        self.assertIn("bez podpór", self.p.stan_podpor.text())
        self.assertTrue(self.p.przycisk_podpor.isHidden())

    def test_dzwignia_powstaje_razem_z_przyssawka(self):
        self._dobierz("przyssawka", zakonczenie="dźwignia")
        self.p._utworz()
        czesci = [o for o in self.dok.Objects if obiekty.rodzina(o) == "dźwignia"]
        self.assertEqual([o.Czesc for o in czesci], ["cięgno", "pierścień", "pokrętło", "dźwignia", "sworzeń"], self.p.komunikat.text())
        self.assertTrue(all(o.isValid() for o in czesci))
        self.p._przestaw_raczke()
        self.assertTrue(all(o.Zamknieta for o in czesci))
        self.assertEqual(self.p.przycisk_raczki.text(), "Podnieś dźwignię")

    def test_zmiana_trzpienia_wymienia_czesci_zestawu(self):
        self._dobierz("przyssawka", zakonczenie="dźwignia")
        self.p._utworz()
        for trzpien, ile in ((przyssawki.Z_TARCZA, 3), (przyssawki.CIEGNO, 5)):
            self._dobierz("przyssawka", zakonczenie="dźwignia", trzpien=trzpien)
            self.p.zegar.stop()
            self.p._zastosuj()
            czesci = [o for o in self.dok.Objects if obiekty.rodzina(o) == "dźwignia"]
            self.assertEqual(len(czesci), ile, trzpien)
            self.assertTrue(all(o.isValid() for o in self.dok.Objects))

    def test_zmiana_przypadku_zmienia_istniejacy_obiekt(self):
        """Przyssawka i kapturek to ta sama klasa obiektu; dawniej zostawał stary kształt pod nową nazwą."""
        self._dobierz("przyssawka", zakonczenie="dźwignia")
        self.p._utworz()
        obj = self.p.stan.obiekt
        self._dobierz("rurka")
        self.p.zegar.stop()
        self.p._zastosuj()
        self.assertEqual((obj.Kod, obj.Label), ("kapturek", "Kapturek na rurkę"))
        self.assertLess(obj.Shape.BoundBox.XLength, 10)
        self.assertTrue(obj.isValid())
        self.assertIn("Hidden", obj.getEditorMode("SrednicaPrzyssawki"))
        # Części dźwigni już nie pasują: panel sam proponuje ich usunięcie.
        self.assertFalse(self.p.przycisk_bez_dzwigni.isHidden())
        self.p.przycisk_bez_dzwigni.click()
        self.assertEqual([o for o in self.dok.Objects if not o.isValid() or obiekty.rodzina(o) == "dźwignia"], [])
        self._dobierz("przyssawka", zakonczenie="ucho do ciągnięcia")
        self.p.zegar.stop()
        self.p._zastosuj()
        self.assertEqual(obj.Kod, "przyssawka")
        self.assertGreater(obj.Shape.BoundBox.XLength, 49)

    def test_zapis_do_druku_sam_tworzy_uszczelke(self):
        self._dobierz("rurka")
        plik = os.path.join(tempfile.mkdtemp(), "kapturek.3mf")
        pytanie = QtWidgets.QFileDialog.getSaveFileName
        QtWidgets.QFileDialog.getSaveFileName = staticmethod(lambda *_: (plik, ""))
        try:
            self.p._zapisz_do_druku()
        finally:
            QtWidgets.QFileDialog.getSaveFileName = pytanie
        self.assertTrue(os.path.getsize(plik) > 1000)
        self.assertIn("Zapisano: kapturek.3mf", self.p.komunikat.text())

    def test_ostatni_filament_jest_pamietany(self):
        self.p._zmien_material("Professional LAB TPU 95A")
        nowy = modul_panelu.PanelUszczelek(Gui.getMainWindow())
        try:
            self.assertEqual(nowy.stan.dane["material"], "Professional LAB TPU 95A")
        finally:
            QtWidgets.QApplication.instance().removeEventFilter(nowy)
            nowy.deleteLater()
            self.p._zmien_material("Bambu TPU 95A HF")

    def test_kropka_i_przecinek(self):
        k = self.p.pola["srednica"].kontrolka
        for tekst in ("41.5", "41,5"):
            k.setValue(10)
            k.lineEdit().setText(tekst)
            k.interpretText()
            self.assertAlmostEqual(k.value(), 41.5)

    def test_utworz_i_zmien(self):
        self.p._utworz()
        obj = self.p.stan.obiekt
        self.assertTrue(obj.isValid())
        przed = obj.Shape.Volume
        self._wpisz("srednica_przekroju", 4)
        self.assertEqual(self.p.stan.obiekt.Name, obj.Name)
        self.assertGreater(obj.Shape.Volume, przed)
        self.dok.undo()
        self.assertAlmostEqual(obj.Shape.Volume, przed, places=3)

    def test_kazdy_rodzaj_z_listy_daje_bryle(self):
        for grupa in range(self.p.lista_grup.count()):
            self.p.lista_grup.setCurrentIndex(grupa)
            self.p._zmien_grupe(grupa)
            for i in range(self.p.lista_rodzajow.count()):
                self.p.lista_rodzajow.setCurrentIndex(i)
                self.p._zmien_rodzaj(i)
                nazwa = self.p.lista_rodzajow.currentText()
                if self.p.stan.kod in (obiekty.KOD_WLASNEGO, "plaska_z_konturu"):
                    continue
                with self.subTest(nazwa):
                    self.p.zegar.stop()
                    if self.p.stan.obiekt_istnieje():
                        self.p._zastosuj()
                    else:
                        self.p._utworz()
                    self.assertTrue(self.p.stan.obiekt_istnieje(), self.p.komunikat.text())
                    self.assertTrue(self.p.stan.obiekt.isValid(), self.p.komunikat.text())
                    self.assertNotIn("■", self.p.komunikat.text())

    def test_wszystkie_zastosowania(self):
        for i, z in enumerate(ZASTOSOWANIA, 1):
            with self.subTest(z.nazwa):
                self.p._wybierz_zastosowanie(i)
                if z.parametry.get("ksztalt_drogi", z.parametry.get("ksztalt_obrysu")) == obiekty.Z_MODELU:
                    continue
                self.p._utworz()
                self.assertTrue(self.p.stan.obiekt.isValid(), self.p.komunikat.text())

    def test_zmiana_parametrow_nie_gubi_powiazania(self):
        """Wymiary, rodzaj, struktura i tryb nie mogą wyzerować wybranej ściany."""
        b = self._pokrywa()
        self._zaznacz(b, "Face6")
        self.p._z_zaznaczenia()
        obj = self.p.stan.obiekt
        self.assertEqual((obj.Zrodlo[0].Name, tuple(obj.Zrodlo[1])), ("Pokrywa", ("Face6",)))
        self._wpisz("srednica_przekroju", 4)
        self._wpisz("struktura", "wzmocniona")
        self._wpisz("obrysy", 5)
        self.p.ustaw_tryb(False)
        self.p._ustaw_rodzaj("profil_d")
        self.p.zegar.stop()
        self.p._zastosuj()
        Gui.Selection.clearSelection()
        self.assertEqual((obj.Zrodlo[0].Name, tuple(obj.Zrodlo[1])), ("Pokrywa", ("Face6",)))
        self.assertTrue(obj.isValid(), obj.getStatusString())
        self.assertAlmostEqual(obj.Placement.Base.z, 8)

    def test_nieudane_dopasowanie_nie_zmienia_wymiarow(self):
        k = self.dok.addObject("Part::Sphere", "Kula")
        self.dok.recompute()
        przed = dict(self.p.stan.dane)
        self._zaznacz(k, "Face1")
        self.p._z_zaznaczenia()
        self.assertIn("nie jest płaska", self.p.komunikat.text())
        self.assertEqual(self.p.stan.dane, przed)
        self.assertIsNone(self.p.stan.zrodlo)

    def test_rowek_zlozenie_i_cofanie(self):
        b = self._pokrywa()
        self._zaznacz(b, "Face6")
        self.p._z_zaznaczenia()
        self._zaznacz(b)
        self.p._wytnij_rowek()
        self.assertIn("Rowek wycięty", self.p.komunikat.text())
        self.assertAlmostEqual(b.Shape.Volume, 120 * 80 * 8)
        self.p._pokaz_zlozenie()
        self.assertEqual(len([o for o in self.dok.Objects if obiekty.rodzina(o) == "pokaz"]), 2)
        self.assertEqual(self.p.stan.postac, "w zabudowie")
        ile = len(self.dok.Objects)
        self.dok.undo()
        self.assertEqual(len(self.dok.Objects), ile - 2)

    def test_przepust_z_otworu(self):
        s = self.dok.addObject("Part::Feature", "Scianka")
        s.Shape = Part.makeBox(60, 40, 3).cut(Part.makeCylinder(10, 5, App.Vector(30, 20, -1)))
        self.p._ustaw_rodzaj("przepust")
        nr = next(i for i, f in enumerate(s.Shape.Faces, 1) if isinstance(f.Surface, Part.Cylinder))
        self._zaznacz(s, f"Face{nr}")
        self.p._z_zaznaczenia()
        self.assertTrue(self.p.stan.obiekt.isValid(), self.p.komunikat.text())
        self.assertEqual(self.p.pola["srednica_otworu"].kontrolka.value(), 20)
        self._zaznacz(s)
        self.p._wytnij_rowek()
        self.assertIn("ubyło", self.p.komunikat.text())

    def test_pelny_korek_nie_chowa_pol_przepustu(self):
        self.p._ustaw_rodzaj("korek_gwintowany")
        self._wpisz("wersja_korka", korek_gwintowany.PELNY)
        self.assertTrue(self.p.pola["srednica_przewodu"].kontrolka.isHidden())
        self.p._ustaw_rodzaj("przepust")
        self.assertFalse(self.p.pola["srednica_przewodu"].kontrolka.isHidden())

    def test_porownanie_i_tuleje(self):
        self.p._ustaw_rodzaj("profil_d")
        self._wpisz("zabudowa", obl.W_WALKU)
        self.p._utworz()
        self.p._porownaj()
        self.assertTrue(any(obiekty.rodzina(o) == "kopia" and o.isValid() for o in self.dok.Objects))
        self.p._ustaw_rodzaj("plaska_kolnierzowa")
        self.p._utworz()
        self.p._dodaj_tuleje()
        self.assertTrue(any(obiekty.rodzina(o) == "tuleje" and o.isValid() for o in self.dok.Objects), self.p.komunikat.text())

    def test_wczytanie_obiektu_podwojnym_kliknieciem(self):
        obj = obiekty.utworz_profilowa(self.dok, "x_ring", {"srednica": 33})
        self.dok.recompute()
        self.assertTrue(obj.ViewObject.Proxy.doubleClicked(obj.ViewObject))
        self.assertEqual((self.p.stan.kod, self.p.pola["srednica"].kontrolka.value()), ("x_ring", 33))

    def test_usuniety_obiekt_nie_wywraca_panelu(self):
        self.p._utworz()
        self.dok.removeObject(self.p.stan.obiekt.Name)
        self.p.odswiez()
        self._wpisz("srednica", 44)
        self.assertTrue(self.p.przycisk_glowny.isEnabled())

    def test_kazda_kontrolka_ma_podpowiedz(self):
        rodzaje = [r.kod for r in PRZEKROJE] + ["przepust", "korek_gwintowany", "przyssawka", "membrana", "mieszek", "plaska_kolnierzowa", obiekty.KOD_WLASNEGO]
        for kod in rodzaje:
            self.p._ustaw_rodzaj(kod)
            self._sprawdz_podpowiedzi(self.p)
        for okno in (OknoMaterialow(self.p), OknoProbek(self.p), OknoPomocy(self.p)):
            self._sprawdz_podpowiedzi(okno)
            okno.deleteLater()

    def _sprawdz_podpowiedzi(self, okno):
        klasy = (QtWidgets.QPushButton, QtWidgets.QCheckBox, QtWidgets.QComboBox, QtWidgets.QDoubleSpinBox, QtWidgets.QSpinBox, QtWidgets.QLineEdit,
                 QtWidgets.QToolButton)
        for klasa in klasy:
            for k in okno.findChildren(klasa):
                wewnetrzna = isinstance(k.parent(), (QtWidgets.QAbstractSpinBox, QtWidgets.QComboBox, QtWidgets.QTabBar, QtWidgets.QLineEdit)) or k.objectName().startswith("qt_")
                if not wewnetrzna:
                    tekst = k.text() if hasattr(k, "text") else ""
                    self.assertTrue(k.toolTip(), f"{klasa.__name__}: {tekst} w {type(k.parent()).__name__}")

    def test_panel_miesci_sie_w_szerokosci(self):
        self.p.resize(360, 900)
        zdarzenia()
        self.assertLessEqual(self.p.obszar.widget().minimumSizeHint().width(), 350)

    def test_wlasny_przekroj_ze_szkicu(self):
        s = self.dok.addObject("Sketcher::SketchObject", "Szkic")
        punkty = [App.Vector(*p) for p in ((0, 0, 0), (5, 0, 0), (5, 2, 0), (2.5, 4, 0), (0, 2, 0))]
        for a, b in zip(punkty, punkty[1:] + punkty[:1]):
            s.addGeometry(Part.LineSegment(a, b))
        self.dok.recompute()
        self.p._ustaw_rodzaj(obiekty.KOD_WLASNEGO)
        self._zaznacz(s)
        self.p._przekroj_ze_szkicu()
        self.p._utworz()
        self.assertTrue(self.p.stan.obiekt.isValid(), self.p.komunikat.text())
        wlasne_profile.zapisz("Daszek", self.p.stan.projekt().przekroj)
        self.p._przekroj_z_biblioteki("Daszek")
        self.p.zegar.stop()
        self.p._zastosuj()
        self.assertIsNone(self.p.stan.obiekt.SzkicPrzekroju)
        self.assertTrue(self.p.stan.obiekt.isValid())
        wlasne_profile.usun("Daszek")

    def test_okna_i_pliki(self):
        katalog = tempfile.mkdtemp()
        pytanie = QtWidgets.QFileDialog.getSaveFileName
        nazwy = iter(("k.step", "k.stl", "k.3mf", "k.pdf", "k.svg"))
        QtWidgets.QFileDialog.getSaveFileName = staticmethod(lambda *_: (os.path.join(katalog, next(nazwy)), ""))
        try:
            self.p._utworz()
            for dzialanie in (lambda: self.p._zapisz_ksztalt("step"), lambda: self.p._zapisz_ksztalt("stl"), lambda: self.p._zapisz_ksztalt("3mf"),
                              self.p._zapisz_pdf, self.p._zapisz_svg):
                dzialanie()
                self.assertIn("Zapisano", self.p.komunikat.text())
        finally:
            QtWidgets.QFileDialog.getSaveFileName = pytanie
        self.assertEqual(len(os.listdir(katalog)), 5)
        self.p._techdraw()
        self.assertTrue(any(o.TypeId == "TechDraw::DrawPage" for o in self.dok.Objects), self.p.komunikat.text())

    def test_okno_probek(self):
        okno = OknoProbek(self.p)
        okno.lista.item(0).setCheckState(QtCore.Qt.CheckState.Checked)
        okno._wstaw()
        self.assertIn("Wstawiono", okno.komunikat.text())
        okno.identyfikator.setText("C3")
        okno.pomiary[0].setText("60")
        okno.pomiary[1].setText("59,4")
        okno._zapisz_wynik()
        nazwa = okno.material_wyniku.currentText()
        self.assertAlmostEqual(materialy.znajdz(nazwa)["skurcz_xy"], 1.0)
        materialy.usun(nazwa)

    def test_okno_pomocy(self):
        okno = OknoPomocy(self.p)
        for nazwa, plik in DZIALY:
            okno.pokaz(plik)
            self.assertGreater(len(okno.tresc.toPlainText()), 500, nazwa)
        okno.deleteLater()

    def test_okno_materialow(self):
        okno = OknoMaterialow(self.p, "Bambu TPU 90A")
        self.assertFalse(okno.zapisz.isEnabled())
        okno._kopiuj()
        self.assertTrue(okno.zapisz.isEnabled())
        okno.pola["skurcz_xy"].setText("0,7")
        okno._zapisz()
        self.assertEqual(materialy.znajdz("Bambu TPU 90A – kopia")["skurcz_xy"], 0.7)
        materialy.usun("Bambu TPU 90A – kopia")


if __name__ == "__main__":
    unittest.main()
