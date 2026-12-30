"""Szukanie ustawień, rodzajów i poleceń w jednym polu.

Spis nie jest nigdzie zapisany. Panel składa go z tego, co naprawdę ma,
więc nowy parametr albo rodzaj sam trafia do wyników.
"""

from dataclasses import dataclass

from PySide import QtCore, QtWidgets

from ..jezyk import T

NAJWIECEJ = 7
OGONKI = str.maketrans("ąćęłńóśźż", "acelnoszz")


@dataclass(frozen=True)
class Trafienie:
    nazwa: str
    gdzie: str
    tresc: str       # opis, po którym też można znaleźć pozycję
    akcja: object


def _uprosc(tekst):
    """Bez ogonków i łączników, żeby „oring” znalazł O-ring."""
    return tekst.lower().translate(OGONKI).replace("-", "")


def znajdz(spis, fraza):
    """Najpierw trafienia w nazwie, potem w położeniu, na końcu w opisie."""
    slowa = _uprosc(fraza).split()
    if not slowa:
        return []
    pasujace = [t for t in spis if all(s in _uprosc(f"{t.nazwa} {t.gdzie} {t.tresc}") for s in slowa)]

    def waga(t):
        nazwa, gdzie = _uprosc(t.nazwa), _uprosc(t.gdzie)
        poziom = 0 if all(s in nazwa for s in slowa) else 1 if all(s in nazwa + gdzie for s in slowa) else 2
        return poziom, not nazwa.startswith(slowa[0])
    return sorted(pasujace, key=waga)[:NAJWIECEJ]


class Wyszukiwarka(QtWidgets.QWidget):
    def __init__(self, zrodlo):
        """`zrodlo()` oddaje świeży spis; pola zmieniają się razem z rodzajem uszczelki."""
        super().__init__()
        self.zrodlo, self.trafienia, self._spis = zrodlo, [], None
        self.pole = QtWidgets.QLineEdit()
        self.pole.setPlaceholderText(T("Szukaj, np. oring, dźwignia, luz"))
        self.pole.setToolTip(T("<p>Wpisz kawałek nazwy ustawienia, rodzaju uszczelki albo polecenia. Enter otwiera pierwszy wynik.</p>"))
        self.pole.setClearButtonEnabled(True)
        self.pole.textChanged.connect(self._szukaj)
        self.pole.returnPressed.connect(lambda: self.otworz(0))
        self.wyniki = QtWidgets.QListWidget(objectName="Wyniki")
        self.wyniki.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.wyniki.itemClicked.connect(lambda _: self.otworz(self.wyniki.currentRow()))
        self.wyniki.hide()
        uklad = QtWidgets.QVBoxLayout(self)
        uklad.setContentsMargins(0, 0, 0, 0)
        uklad.setSpacing(2)
        uklad.addWidget(self.pole)
        uklad.addWidget(self.wyniki)

    def _szukaj(self, fraza):
        if not fraza.strip():
            self._spis, self.trafienia = None, []
            self.wyniki.hide()
            return
        self._spis = self._spis or self.zrodlo()
        self.trafienia = znajdz(self._spis, fraza)
        self.wyniki.clear()
        self.wyniki.addItems([f"{t.nazwa}\n{t.gdzie}" for t in self.trafienia] or [T("Nic nie pasuje. Spróbuj innego słowa.")])
        self.wyniki.setFixedHeight(self.wyniki.sizeHintForRow(0) * self.wyniki.count() + 2 * self.wyniki.frameWidth() + 4)
        self.wyniki.show()

    def otworz(self, numer):
        if not 0 <= numer < len(self.trafienia):
            return
        akcja = self.trafienia[numer].akcja
        self.pole.clear()
        akcja()
