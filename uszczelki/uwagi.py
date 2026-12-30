"""Uwagi z kontroli projektu: błąd, ostrzeżenie albo informacja."""

from dataclasses import dataclass

from .jezyk import przecinek

BLAD, OSTRZEZENIE, INFORMACJA = "błąd", "ostrzeżenie", "informacja"
ZNAKI = {BLAD: "■", OSTRZEZENIE: "▲", INFORMACJA: "○"}


@dataclass(frozen=True)
class Uwaga:
    poziom: str
    tresc: str

    def __str__(self):
        return f"{ZNAKI[self.poziom]} {self.tresc}"


def posortowane(uwagi):
    """Najważniejsze najpierw."""
    return sorted(uwagi, key=lambda u: list(ZNAKI).index(u.poziom))


def blad(tresc):
    return Uwaga(BLAD, tresc)


def ostrzezenie(tresc):
    return Uwaga(OSTRZEZENIE, tresc)


def informacja(tresc):
    return Uwaga(INFORMACJA, tresc)


def liczba(wartosc, miejsca=2):
    """Liczba bez zbędnych zer, ze znakiem dziesiętnym języka interfejsu."""
    tekst = f"{wartosc:.{miejsca}f}"
    if "." in tekst:
        tekst = tekst.rstrip("0").rstrip(".")
    return przecinek("0" if tekst in ("-0", "") else tekst)
