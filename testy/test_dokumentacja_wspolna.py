"""Wspólna dokumentacja modelu: podział na strony nie gubi treści.

Wymaga FreeCAD z oknem, bo dokument układa i rysuje Qt; bez okna testy są pomijane.
"""

import unittest

try:
    import FreeCAD as App
    OKNO = bool(App.GuiUp)
except ImportError:
    OKNO = False

if OKNO:
    import Part
    from PySide import QtGui

    from uszczelki import dokumentacja_wspolna as dw

DPI = 150
POLE_STRONY = (174, 260)      # mm; A4 bez marginesów i stopki, tak jak w pliku PDF
CIEMNY = 160                  # jaśniejsze piksele to tło i wygładzanie krawędzi, ciemniejsze to litery


def _dlugi_dokument():
    ustawienia = [(f"ustawienie {n}", str(n)) for n in range(90)]       # tabela na ponad dwie strony
    return dw.Dokument(tytul="Próba podziału na strony", czesci=[dw.Czesc("Kostka", Part.makeBox(30, 20, 10), (.6, .7, .9))], parametry=ustawienia,
                       kroki=["Krok pierwszy.", "Krok drugi."], tabele=[("Tabela dodatku", ("Nr", "Opis"), [("1", "wiersz")])], uwagi=["Uwaga końcowa."])


def _strona():
    """Obraz o wymiarach i rozdzielczości strony PDF: dokument dzieli się na nim tak samo jak w pliku."""
    obraz = QtGui.QImage(*(round(mm / 25.4 * DPI) for mm in POLE_STRONY), QtGui.QImage.Format_RGB32)
    obraz.setDotsPerMeterX(round(DPI / 0.0254))
    obraz.setDotsPerMeterY(round(DPI / 0.0254))
    return obraz


def _atrament(obraz, pole):
    """Liczba ciemnych pikseli w polu obrazu."""
    x0, y0, x1, y1 = (max(0, int(v)) for v in (pole.left(), pole.top(), pole.right(), pole.bottom()))
    return sum(QtGui.QColor(obraz.pixel(x, y)).lightness() < CIEMNY
               for y in range(y0, min(y1, obraz.height()), 2) for x in range(x0, min(x1, obraz.width()), 2))


@unittest.skipUnless(OKNO, "Wymaga FreeCAD z oknem")
class PodzialNaStrony(unittest.TestCase):
    def test_rozdzialy_za_tabela_dluzsza_niz_strona_sa_narysowane(self):
        # Po przeniesieniu nagłówka na nową stronę Qt układał dokument tylko częściowo i nie rysował niczego,
        # co stało za długą tabelą: w PDF znikał montaż, uwagi i stopka.
        dane = _dlugi_dokument()
        obraz = _strona()
        tekst = dw._uloz_strony(dane, dw.obrazy(dane), obraz)
        uklad, wysokosc = tekst.documentLayout(), tekst.pageSize().height()
        naglowki, blok = [], tekst.begin()
        while blok.isValid():
            if blok.blockFormat().headingLevel() == 2:
                naglowki.append(blok)
            blok = blok.next()
        self.assertGreaterEqual(len(naglowki), 6)
        self.assertGreater(tekst.pageCount(), 2)
        przeniesione = [b.text() for b in naglowki if b.blockFormat().pageBreakPolicy() == QtGui.QTextFormat.PageBreak_AlwaysBefore]
        self.assertTrue(przeniesione, "próba ma sens tylko wtedy, gdy jakiś nagłówek przeszedł na nową stronę")
        for blok in naglowki:
            pole = uklad.blockBoundingRect(blok)
            numer = int(pole.top() // wysokosc)
            obraz.fill(QtGui.QColor("white"))
            malarz = QtGui.QPainter(obraz)
            dw._maluj_strone(tekst, malarz, numer)
            malarz.end()
            self.assertGreater(_atrament(obraz, pole.translated(0, -numer * wysokosc)), 20, blok.text())


if __name__ == "__main__":
    unittest.main()
