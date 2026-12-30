"""Kontrolki panelu. Kółko myszy przewija okno i nigdy nie zmienia wartości."""

from PySide import QtCore, QtGui, QtSvg, QtWidgets

from ..jezyk import T, jezyk, przecinek
from ..parametry import KAT, LICZBA, TAK_NIE, TEKST, WYBOR
from ..uwagi import liczba


_ZAPIS_LICZB = {"pl": QtCore.QLocale.Language.Polish, "en": QtCore.QLocale.Language.English, "ru": QtCore.QLocale.Language.Russian}


def _znak_dziesietny(tekst):
    """Kropka i przecinek znaczą to samo, w każdym języku."""
    return przecinek(tekst.replace(",", "."))


class _BezKolka:
    """Pole pod kursorem nie przejmuje kółka: inaczej przewijanie panelu
    zmieniałoby wymiary bez wiedzy użytkownika."""

    def wheelEvent(self, zdarzenie):
        zdarzenie.ignore()


class _PoprawiaZakres(_BezKolka):
    """Liczbę spoza zakresu da się wpisać; pole zamienia ją na najbliższą
    dozwoloną i mówi o tym, zamiast po cichu nie przyjmować klawiszy."""

    def validate(self, tekst, pozycja):
        """Kropka z klawiatury numerycznej działa tak samo jak przecinek."""
        wynik = super().validate(_znak_dziesietny(tekst), pozycja)
        if wynik[0] == QtGui.QValidator.State.Invalid and self._liczba(tekst) is not None:
            return (QtGui.QValidator.State.Intermediate, *wynik[1:])
        return wynik

    def fixup(self, tekst):
        wartosc = self._liczba(tekst)
        if wartosc is None or self.minimum() <= wartosc <= self.maximum():
            return super().fixup(tekst)
        dobra = min(max(wartosc, self.minimum()), self.maximum())
        opis = T("<p>Dozwolone od {0} do {1}{2}. Wpisano najbliższą wartość.</p>").format(
            self.textFromValue(self.minimum()), self.textFromValue(self.maximum()), self.suffix())
        QtWidgets.QToolTip.showText(self.mapToGlobal(QtCore.QPoint(0, self.height())), opis, self, QtCore.QRect(), 5000)
        return self.textFromValue(dobra) + self.suffix()

    def _liczba(self, tekst):
        try:
            return type(self.minimum())(float(tekst.replace(self.suffix(), "").replace(" ", "").replace(",", ".")))
        except ValueError:
            return None


class PoleLiczby(_PoprawiaZakres, QtWidgets.QDoubleSpinBox):
    def __init__(self, parametr):
        super().__init__()
        self.setLocale(QtCore.QLocale(_ZAPIS_LICZB[jezyk()]))
        self.setRange(parametr.minimum, parametr.maksimum)
        self.setDecimals(2 if parametr.jednostka in ("mm", "%", KAT) else 0)
        self.setSingleStep({"mm": 0.1, KAT: 1.0, "%": 1.0}.get(parametr.jednostka, 1.0))
        self.setSuffix(f" {T(parametr.jednostka)}" if parametr.jednostka else "")
        # Wartość wchodzi dopiero po zatwierdzeniu, a nie po każdej cyfrze.
        self.setKeyboardTracking(False)
        self.setFocusPolicy(QtCore.Qt.FocusPolicy.StrongFocus)

    def valueFromText(self, tekst):
        return super().valueFromText(_znak_dziesietny(tekst))

    def textFromValue(self, wartosc):
        """Bez zbędnych zer: 2,4 zamiast 2,40, jak w pozostałych dodatkach."""
        return liczba(wartosc, self.decimals())


class PoleCalkowite(_PoprawiaZakres, QtWidgets.QSpinBox):
    def __init__(self, parametr):
        super().__init__()
        self.setRange(int(parametr.minimum), int(parametr.maksimum))
        self.setSuffix(f" {T(parametr.jednostka)}")
        self.setKeyboardTracking(False)
        self.setFocusPolicy(QtCore.Qt.FocusPolicy.StrongFocus)


class Lista(_BezKolka, QtWidgets.QComboBox):
    """Pokazuje tłumaczenie, a oddaje oryginał: do projektu i do obliczeń trafia zawsze polska nazwa."""

    def __init__(self, opcje=()):
        super().__init__()
        self.wstaw(opcje)
        self.setFocusPolicy(QtCore.Qt.FocusPolicy.StrongFocus)
        # Długie nazwy nie mogą rozpychać wąskiego panelu.
        self.setSizeAdjustPolicy(QtWidgets.QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.setMinimumContentsLength(12)


    def wstaw(self, opcje):
        self.clear()
        for opcja in opcje:
            self.addItem(T(opcja), opcja)

    def wybierz(self, opcja):
        numer = self.findData(opcja)
        if numer >= 0:
            self.setCurrentIndex(numer)


class Pole:
    """Wiersz jednego parametru: etykieta, kontrolka i wspólna podpowiedź."""

    def __init__(self, parametr, po_zmianie):
        self.parametr, self._po_zmianie = parametr, po_zmianie
        self.etykieta = QtWidgets.QLabel(T(parametr.etykieta))
        self.etykieta.setWordWrap(True)
        self.kontrolka = self._zbuduj()
        for element in (self.etykieta, self.kontrolka):
            element.setToolTip(_podpowiedz(parametr))

    def _zbuduj(self):
        p = self.parametr
        if p.jednostka == WYBOR:
            k = Lista(p.opcje)
            k.currentIndexChanged.connect(lambda _: self._zglos(k.currentData()))
        elif p.jednostka == TAK_NIE:
            k = QtWidgets.QCheckBox()
            k.toggled.connect(self._zglos)
        elif p.jednostka == TEKST:
            k = QtWidgets.QLineEdit()
            k.editingFinished.connect(lambda: self._zglos(k.text()))
        else:
            k = PoleCalkowite(p) if p.jednostka == LICZBA else PoleLiczby(p)
            k.valueChanged.connect(self._zglos)
        return k

    def _zglos(self, wartosc):
        self._po_zmianie(self.parametr, wartosc)

    def ustaw(self, wartosc):
        """Zmiana z programu, więc bez zgłaszania jej jako zmiany użytkownika."""
        blokada = QtCore.QSignalBlocker(self.kontrolka)
        k, p = self.kontrolka, self.parametr
        if p.jednostka == WYBOR:
            k.wybierz(str(wartosc))
        elif p.jednostka == TAK_NIE:
            k.setChecked(bool(wartosc))
        elif p.jednostka == TEKST:
            k.setText(str(wartosc))
        else:
            k.setValue(int(wartosc) if p.jednostka == LICZBA else float(wartosc))
        del blokada

    def pokaz(self, widoczne):
        self.etykieta.setVisible(widoczne)
        self.kontrolka.setVisible(widoczne)


def _podpowiedz(p):
    zakres = ""
    if p.jednostka in ("mm", "%", KAT, LICZBA):
        zakres = T(" Zakres: {0}–{1} {2}.").format(liczba(p.minimum), liczba(p.maksimum), T(p.jednostka))
    return f"<p>{T(p.podpowiedz)}{zakres}</p>"


class Sekcja(QtWidgets.QWidget):
    """Zwijana część panelu z polami w dwóch kolumnach."""

    def __init__(self, tytul, podpowiedz, otwarta=False):
        super().__init__()
        self.tytul = tytul
        self.naglowek = QtWidgets.QToolButton()
        self.naglowek.setProperty("rola", "sekcja")
        self.naglowek.setText(tytul)
        self.naglowek.setToolTip(podpowiedz)
        self.naglowek.setCheckable(True)
        self.naglowek.setToolButtonStyle(QtCore.Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.naglowek.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)
        self.tresc = QtWidgets.QWidget()
        self.siatka = QtWidgets.QGridLayout(self.tresc)
        self.siatka.setContentsMargins(10, 8, 10, 10)
        self.siatka.setColumnStretch(0, 45)
        self.siatka.setColumnStretch(1, 55)
        uklad = QtWidgets.QVBoxLayout(self)
        uklad.setContentsMargins(0, 0, 0, 0)
        uklad.setSpacing(0)
        uklad.addWidget(self.naglowek)
        uklad.addWidget(self.tresc)
        self.naglowek.toggled.connect(self._przelacz)
        self.naglowek.setChecked(otwarta)
        self._przelacz(otwarta)

    def _przelacz(self, otwarta):
        self.tresc.setVisible(otwarta)
        self.naglowek.setArrowType(QtCore.Qt.ArrowType.DownArrow if otwarta else QtCore.Qt.ArrowType.RightArrow)

    def ponumeruj(self, numer=0):
        """Numer prowadzi przez kolejne kroki trybu prostego."""
        self.naglowek.setText(f"{numer}  {self.tytul}" if numer else self.tytul)

    def otworz(self):
        self.naglowek.setChecked(True)

    def dodaj_pole(self, pole):
        wiersz = self.siatka.rowCount()
        self.siatka.addWidget(pole.etykieta, wiersz, 0)
        self.siatka.addWidget(pole.kontrolka, wiersz, 1)

    def dodaj_szeroko(self, element):
        self.siatka.addWidget(element, self.siatka.rowCount(), 0, 1, 2)

    def wyczysc(self):
        while self.siatka.count():
            element = self.siatka.takeAt(0).widget()
            if element:
                element.hide()
                element.deleteLater()


class Podglad(QtWidgets.QWidget):
    """Rysunek SVG skalowany do szerokości panelu."""

    def __init__(self):
        super().__init__()
        self._rysownik = QtSvg.QSvgRenderer(self)
        self.setMinimumHeight(170)
        self.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)

    def pokaz(self, svg):
        self._rysownik.load(QtCore.QByteArray(svg.encode("utf-8")))
        self.update()

    def sizeHint(self):
        return QtCore.QSize(380, 185)

    def paintEvent(self, _zdarzenie):
        malarz = QtGui.QPainter(self)
        rozmiar = QtCore.QSizeF(self._rysownik.defaultSize()).scaled(QtCore.QSizeF(self.size()), QtCore.Qt.AspectRatioMode.KeepAspectRatio)
        x, y = (self.width() - rozmiar.width()) / 2, (self.height() - rozmiar.height()) / 2
        self._rysownik.render(malarz, QtCore.QRectF(QtCore.QPointF(x, y), rozmiar))
        malarz.end()


class Wybor(QtWidgets.QWidget):
    """Przyciski obok siebie, z których wybrany jest dokładnie jeden."""

    def __init__(self, opcje, po_wyborze):
        """`opcje`: [(klucz, napis, podpowiedź)]"""
        super().__init__()
        self._po_wyborze, self.przyciski = po_wyborze, {}
        uklad = QtWidgets.QHBoxLayout(self)
        uklad.setContentsMargins(0, 0, 0, 0)
        uklad.setSpacing(4)
        for klucz, napis, podpowiedz in opcje:
            p = przycisk(napis, podpowiedz, lambda k=klucz: self._klik(k))
            p.setCheckable(True)
            p.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)
            self.przyciski[klucz] = p
            uklad.addWidget(p)

    def _klik(self, klucz):
        self.ustaw(klucz)
        self._po_wyborze(klucz)

    def ustaw(self, klucz):
        for k, p in self.przyciski.items():
            p.setChecked(k == klucz)


def wskaz(obszar, element, czas=1800):
    """Przewija panel do kontrolki i na chwilę ją obrysowuje, żeby oko nie musiało jej szukać."""
    obszar.ensureWidgetVisible(element, 0, 60)
    strona = obszar.widget()
    ramka = QtWidgets.QFrame(strona)
    ramka.setAttribute(QtCore.Qt.WidgetAttribute.WA_TransparentForMouseEvents)
    ramka.setProperty("rola", "wskazanie")
    ramka.setGeometry(QtCore.QRect(element.mapTo(strona, QtCore.QPoint(-4, -3)), element.size() + QtCore.QSize(8, 6)))
    ramka.show()
    # Zegar należy do ramki, więc znika razem z nią po zamknięciu panelu.
    zegar = QtCore.QTimer(ramka, singleShot=True, interval=czas)
    zegar.timeout.connect(ramka.deleteLater)
    zegar.start()


def etykieta(tekst, rola="opis"):
    w = QtWidgets.QLabel(tekst)
    w.setProperty("rola", rola)
    w.setWordWrap(True)
    return w


def przycisk(tekst, podpowiedz, dzialanie, glowny=False):
    b = QtWidgets.QPushButton(tekst)
    b.setToolTip(f"<p>{podpowiedz}</p>")
    b.clicked.connect(lambda _=False: dzialanie())
    if glowny:
        b.setProperty("rola", "glowny")
    return b


def rzad(*elementy):
    ramka = QtWidgets.QWidget()
    uklad = QtWidgets.QHBoxLayout(ramka)
    uklad.setContentsMargins(0, 0, 0, 0)
    for e in elementy:
        uklad.addWidget(e)
    return ramka
