"""Kontrolki panelu. Kółko myszy przewija okno i nigdy nie zmienia wartości."""

from PySide import QtCore, QtGui, QtSvg, QtWidgets

from ..parametry import KAT, LICZBA, TAK_NIE, TEKST, WYBOR


class _BezKolka:
    """Pole pod kursorem nie przejmuje kółka: inaczej przewijanie panelu
    zmieniałoby wymiary bez wiedzy użytkownika."""

    def wheelEvent(self, zdarzenie):
        zdarzenie.ignore()


class PoleLiczby(_BezKolka, QtWidgets.QDoubleSpinBox):
    def __init__(self, parametr):
        super().__init__()
        self.setLocale(QtCore.QLocale(QtCore.QLocale.Language.Polish))
        self.setRange(parametr.minimum, parametr.maksimum)
        self.setDecimals(2 if parametr.jednostka in ("mm", "%", KAT) else 0)
        self.setSingleStep({"mm": 0.1, KAT: 1.0, "%": 1.0}.get(parametr.jednostka, 1.0))
        self.setSuffix(f" {parametr.jednostka}" if parametr.jednostka else "")
        # Wartość wchodzi dopiero po zatwierdzeniu, a nie po każdej cyfrze.
        self.setKeyboardTracking(False)
        self.setFocusPolicy(QtCore.Qt.FocusPolicy.StrongFocus)

    def valueFromText(self, tekst):
        return super().valueFromText(tekst.replace(".", ","))

    def validate(self, tekst, pozycja):
        """Kropka z klawiatury numerycznej działa tak samo jak przecinek."""
        return super().validate(tekst.replace(".", ","), pozycja)


class PoleCalkowite(_BezKolka, QtWidgets.QSpinBox):
    def __init__(self, parametr):
        super().__init__()
        self.setRange(int(parametr.minimum), int(parametr.maksimum))
        self.setSuffix(f" {parametr.jednostka}")
        self.setKeyboardTracking(False)
        self.setFocusPolicy(QtCore.Qt.FocusPolicy.StrongFocus)


class Lista(_BezKolka, QtWidgets.QComboBox):
    def __init__(self, opcje=()):
        super().__init__()
        self.addItems(list(opcje))
        self.setFocusPolicy(QtCore.Qt.FocusPolicy.StrongFocus)
        # Długie nazwy nie mogą rozpychać wąskiego panelu.
        self.setSizeAdjustPolicy(QtWidgets.QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.setMinimumContentsLength(12)


class Pole:
    """Wiersz jednego parametru: etykieta, kontrolka i wspólna podpowiedź."""

    def __init__(self, parametr, po_zmianie):
        self.parametr, self._po_zmianie = parametr, po_zmianie
        self.etykieta = QtWidgets.QLabel(parametr.etykieta)
        self.etykieta.setWordWrap(True)
        self.kontrolka = self._zbuduj()
        for element in (self.etykieta, self.kontrolka):
            element.setToolTip(_podpowiedz(parametr))

    def _zbuduj(self):
        p = self.parametr
        if p.jednostka == WYBOR:
            k = Lista(p.opcje)
            k.currentTextChanged.connect(self._zglos)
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
            k.setCurrentText(str(wartosc))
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
        zakres = f" Zakres: {p.minimum:g}–{p.maksimum:g} {p.jednostka}.".replace(".", ",", 0)
    return f"<p>{p.podpowiedz}{zakres}</p>"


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
        self.setMinimumHeight(190)
        self.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)

    def pokaz(self, svg):
        self._rysownik.load(QtCore.QByteArray(svg.encode("utf-8")))
        self.update()

    def sizeHint(self):
        return QtCore.QSize(380, 205)

    def paintEvent(self, _zdarzenie):
        malarz = QtGui.QPainter(self)
        rozmiar = QtCore.QSizeF(self._rysownik.defaultSize()).scaled(QtCore.QSizeF(self.size()), QtCore.Qt.AspectRatioMode.KeepAspectRatio)
        x, y = (self.width() - rozmiar.width()) / 2, (self.height() - rozmiar.height()) / 2
        self._rysownik.render(malarz, QtCore.QRectF(QtCore.QPointF(x, y), rozmiar))
        malarz.end()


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
