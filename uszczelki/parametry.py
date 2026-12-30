"""Opis parametrów: jedna definicja zasila właściwości obiektu FreeCAD,
panel, podpowiedzi, walidację i dokumentację.

Gdyby etykieta albo zakres były wpisane w kilku miejscach, po pierwszej
zmianie panel i obiekt pokazywałyby co innego.
"""

from dataclasses import dataclass
from types import SimpleNamespace

from .jezyk import T

DLUGOSC, KAT, PROCENT, LICZBA = "mm", "°", "%", "szt."
WYBOR, TAK_NIE, TEKST = "wybór", "tak/nie", "tekst"


@dataclass(frozen=True)
class Parametr:
    nazwa: str
    etykieta: str
    domyslna: object
    podpowiedz: str
    minimum: float = 0.0
    maksimum: float = 2000.0
    jednostka: str = DLUGOSC
    symbol: str = ""
    zaawansowany: bool = False
    opcje: tuple = ()

    def przytnij(self, wartosc):
        """Sprowadza wartość do zakresu zamiast zgłaszać błąd."""
        if self.jednostka == WYBOR:
            return wartosc if wartosc in self.opcje else self.domyslna
        if self.jednostka == TAK_NIE:
            return bool(wartosc)
        if self.jednostka == TEKST:
            return str(wartosc)
        wartosc = min(max(float(wartosc), self.minimum), self.maksimum)
        return int(round(wartosc)) if self.jednostka == LICZBA else wartosc

    def wlasciwosc(self):
        """srednica_walka → SrednicaWalka (konwencja nazw właściwości FreeCAD)."""
        return "".join(czlon.capitalize() for czlon in self.nazwa.split("_"))


def wybor(nazwa, etykieta, opcje, podpowiedz, **reszta):
    return Parametr(nazwa, etykieta, opcje[0], podpowiedz, jednostka=WYBOR, opcje=tuple(opcje), **reszta)


def tak_nie(nazwa, etykieta, domyslna, podpowiedz, **reszta):
    return Parametr(nazwa, etykieta, domyslna, podpowiedz, jednostka=TAK_NIE, **reszta)


def wartosci(parametry, podane=None):
    """Uzupełnia brakujące wartości domyślnymi i przycina do zakresów."""
    podane = podane or {}
    return SimpleNamespace(**{p.nazwa: p.przytnij(podane.get(p.nazwa, p.domyslna)) for p in parametry})


def nieznane(parametry, podane):
    """Nazwy, których rodzaj nie zna – literówki w wywołaniu z innego dodatku."""
    znane = {p.nazwa for p in parametry}
    return sorted(set(podane) - znane)


def poza_zakresem(parametry, podane):
    """Opisy wartości, które `przytnij` po cichu by zmienił."""
    wynik = []
    for p in parametry:
        if p.nazwa not in podane or p.przytnij(podane[p.nazwa]) == podane[p.nazwa]:
            continue
        zakres = ", ".join(p.opcje) if p.jednostka == WYBOR else T("od {0:g} do {1:g} {2}").format(p.minimum, p.maksimum, p.jednostka)
        wynik.append(T("{0} = {1} (dozwolone: {2})").format(p.nazwa, podane[p.nazwa], zakres))
    return wynik
