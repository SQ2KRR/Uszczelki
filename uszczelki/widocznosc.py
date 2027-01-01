"""Które pola mają sens przy bieżących wyborach.

Reguły są osobno od panelu, żeby dało się je sprawdzić bez okna.
"""

from . import obliczenia as obl
from . import plaskie_opis as plaskie
from . import korek_gwintowany, przyssawki
from . import technologia as tech
from .uklad import ODCINEK, OKRAG, Z_MODELU


def ukryte(d, ma_komory=False):
    """Zbiór nazw parametrów do schowania; `d` to słownik wartości."""
    return (_ksztalt(d) | _zabudowa(d) | _druk(d) | _plaska(d) | przyssawki.ukryte(d) | korek_gwintowany.ukryte(d)
            | (set() if ma_komory else {"liczba_odpowietrzen", "srednica_odpowietrzen"}))


def _ksztalt(d):
    ksztalt = d.get("ksztalt_drogi")
    if ksztalt is None:
        return set()
    potrzebne = {OKRAG: {"wymiar_nadrzedny", "srednica"}, ODCINEK: {"dlugosc_konturu"}, Z_MODELU: {"odsuniecie_konturu", "promien_konturu"},
                 "prostokąt": {"dlugosc_konturu", "szerokosc_konturu", "promien_konturu"},
                 "wielokąt": {"dlugosc_konturu", "promien_konturu", "liczba_bokow"}}.get(ksztalt, {"dlugosc_konturu", "szerokosc_konturu"})
    if ksztalt == OKRAG and d.get("zabudowa") in (obl.W_WALKU, obl.W_OTWORZE):
        # Średnicę pierścienia wyznaczają wtedy wałek i otwór.
        potrzebne = set()
    wszystkie = {"wymiar_nadrzedny", "srednica", "dlugosc_konturu", "szerokosc_konturu", "promien_konturu", "liczba_bokow", "odsuniecie_konturu"}
    return wszystkie - potrzebne


def _zabudowa(d):
    zabudowa = d.get("zabudowa")
    if zabudowa is None:
        return set()
    if zabudowa == obl.SWOBODNA:
        return {"srednica_walka", "srednica_otworu", "zgniot", "wypelnienie_rowka", "naciag", "szczelina", "glebokosc_rowka",
                "szerokosc_rowka", "obroty", "praca", "bez_rowka"}
    wynik = {"kierunek_swobodny"}
    promieniowa = zabudowa in (obl.W_WALKU, obl.W_OTWORZE)
    wynik |= {"szczelina"} if promieniowa else {"srednica_walka", "srednica_otworu", "naciag", "obroty"}
    if d.get("bez_rowka"):
        wynik |= {"zgniot", "wypelnienie_rowka", "glebokosc_rowka", "szerokosc_rowka"}
    if d.get("glebokosc_rowka"):
        wynik.add("zgniot")
    if d.get("praca") != obl.OBROTOWA:
        wynik.add("obroty")
    return wynik


def _druk(d):
    return set() if d.get("struktura") in (tech.GABCZASTA, tech.HYBRYDOWA) else {"obrysy", "wypelnienie_druku"}


def _plaska(d):
    ksztalt = d.get("ksztalt_obrysu")
    if ksztalt is None:
        return set()
    wynik = set()
    if ksztalt == Z_MODELU:
        wynik |= {"dlugosc", "szerokosc", "liczba_bokow"}
    else:
        wynik.add("cofniecie")
        wynik |= {OKRAG: {"szerokosc", "promien_narozy", "liczba_bokow"}, "wielokąt": {"szerokosc"},
                  "prostokąt": {"liczba_bokow"}}.get(ksztalt, {"promien_narozy", "liczba_bokow"})
    return wynik | _otwory(d) | _dodatki(d)


def _otwory(d):
    potrzebne = {plaskie.W_NAROZACH: {"srednica_otworow", "rozstaw_x", "rozstaw_y"},
                 plaskie.NA_OKREGU: {"srednica_otworow", "liczba_otworow", "srednica_rozstawu", "kat_otworow"},
                 plaskie.WLASNE: {"lista_otworow"}}.get(d.get("uklad_otworow"), set())
    return {"srednica_otworow", "rozstaw_x", "rozstaw_y", "liczba_otworow", "srednica_rozstawu", "kat_otworow", "lista_otworow"} - potrzebne


def _dodatki(d):
    wynik = set()
    if not d.get("liczba_linii") and not d.get("linie_wokol_otworow"):
        wynik |= {"szerokosc_linii", "wysokosc_linii", "polozenie_linii"}
    if not d.get("szerokosc_strefy"):
        wynik.add("dodatek_strefy")
    if not d.get("liczba_kolkow"):
        wynik |= {"srednica_kolka", "wysokosc_kolka"}
    return wynik
