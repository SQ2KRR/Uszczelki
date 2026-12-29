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
    from uszczelki import dobor, materialy, obiekty, wlasne_profile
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
        self.p.stan.__init__()
        self.p.odswiez_wszystko()

    def tearDown(self):
        self.p.zegar.stop()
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
        self.p.zaawansowany.toggle()
        self.p._ustaw_rodzaj("profil_d")
        self.p.zegar.stop()
        self.p._zastosuj()
        Gui.Selection.clearSelection()
        self.assertEqual((obj.Zrodlo[0].Name, tuple(obj.Zrodlo[1])), ("Pokrywa", ("Face6",)))
        self.assertTrue(obj.isValid(), obj.getStatusString())
        self.assertAlmostEqual(obj.Placement.Base.z, 8)
        self.p.zaawansowany.toggle()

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
        rodzaje = [r.kod for r in PRZEKROJE] + ["przepust", "membrana", "mieszek", "plaska_kolnierzowa", obiekty.KOD_WLASNEGO]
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
                wewnetrzna = isinstance(k.parent(), (QtWidgets.QAbstractSpinBox, QtWidgets.QComboBox, QtWidgets.QTabBar)) or k.objectName().startswith("qt_")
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
