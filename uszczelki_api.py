"""Interfejs dla innych dodatków FreeCAD.

Zasady: funkcje przyjmują zwykłe słowniki, a nazwy parametrów są takie jak
w dokumentacji. Numer `WERSJA_API` rośnie tylko przy zmianie łamiącej
zgodność. Dodatek nie wymaga żadnego innego i nie jest przez żaden wymagany:

    try:
        import uszczelki_api
    except ImportError:
        uszczelki_api = None   # obsłuż brak dodatku

Opis i przykłady: dokumentacja/API.md.
"""

from uszczelki import WERSJA
from uszczelki import dobor as _dobor
from uszczelki import obiekty as _obiekty
from uszczelki import plaskie as _plaskie
from uszczelki import rowki as _rowki
from uszczelki import specjalne as _specjalne
from uszczelki import zalezne as _zalezne
from uszczelki.jezyk import T
from uszczelki.kontur import BladGeometrii
from uszczelki.parametry import nieznane as _nieznane
from uszczelki.parametry import poza_zakresem as _poza_zakresem
from uszczelki.parametry import wartosci as _wartosci
from uszczelki.projekt import DO_DRUKU, DO_WYWINIECIA, PARAMETRY_DRUKU, PARAMETRY_WSPOLNE, ROBOCZA, W_ZABUDOWIE
from uszczelki.projekt import Projekt as _Projekt
from uszczelki.przekroje import PRZEKROJE as _PRZEKROJE
from uszczelki.przekroje import rodzaj as _rodzaj

WERSJA_API = 1
__all__ = ["dobierz", "przypadki_doboru", "WERSJA", "WERSJA_API", "BladGeometrii", "DO_DRUKU", "DO_WYWINIECIA", "ROBOCZA", "W_ZABUDOWIE", "rodzaje", "opis_parametrow",
           "oblicz", "bryla", "bryla_rowka", "utworz", "dopasuj", "utworz_rowek", "utworz_zlozenie", "wytnij_rowek"]


def rodzaje():
    """{kod: nazwa} wszystkich uszczelek."""
    wynik = {r.kod: r.nazwa for r in _PRZEKROJE}
    wynik.update({kod: opis[0] for kod, opis in _plaskie.RODZAJE.items()})
    wynik.update({kod: r.nazwa for kod, r in _specjalne.RODZAJE.items()})
    return wynik


def przypadki_doboru():
    """{kod: {nazwa, opis, pomiary}} – co można dobrać z samych pomiarów."""
    return {p.kod: {"nazwa": p.nazwa, "opis": p.opis, "pomiary": _opis(p.parametry)} for p in _dobor.PRZYPADKI.values()}


def dobierz(przypadek, pomiary=None, dysza=0.4):
    """Uszczelka z pomiarów części: słownik `kod`, `parametry`, `opis`.

    Wynik podaj dalej do `utworz`, `bryla` albo `oblicz`.
    """
    pomiary = dict(pomiary or {})
    if przypadek in _dobor.PRZYPADKI:
        _sprawdz_parametry(T("Dobór „{0}”").format(przypadek), _dobor.PRZYPADKI[przypadek].parametry, pomiary)
    d = _dobor.dobierz(przypadek, pomiary, dysza)
    return {"kod": d.kod, "parametry": d.parametry, "opis": d.opis}


def _parametry(kod):
    if kod in _plaskie.RODZAJE:
        return (*_plaskie.PARAMETRY, *PARAMETRY_DRUKU)
    if kod in _specjalne.RODZAJE:
        return (*_specjalne.RODZAJE[kod].parametry, *PARAMETRY_DRUKU)
    return (*_rodzaj(kod).parametry, *PARAMETRY_WSPOLNE)


def opis_parametrow(kod):
    """Lista słowników: nazwa, etykieta, wartość domyślna, zakres, jednostka, opcje, podpowiedź."""
    return _opis(_parametry(kod))


def _opis(parametry):
    return [{"nazwa": p.nazwa, "etykieta": p.etykieta, "domyslna": p.domyslna, "minimum": p.minimum, "maksimum": p.maksimum,
             "jednostka": p.jednostka, "opcje": list(p.opcje), "podpowiedz": p.podpowiedz} for p in parametry]


def _sprawdz(kod, parametry):
    _sprawdz_parametry(T("Uszczelka „{0}”").format(kod), _parametry(kod), parametry)


def _sprawdz_parametry(nazwa, znane, parametry):
    """Literówka albo wartość spoza zakresu bez tego przeszłaby niezauważona."""
    obce = _nieznane(znane, parametry)
    if obce:
        raise BladGeometrii(T("{0} nie ma parametrów: {1}.").format(nazwa, ', '.join(obce)))
    zle = _poza_zakresem(znane, parametry)
    if zle:
        raise BladGeometrii(T("Niedozwolone wartości: {0}.").format('; '.join(zle)))


def oblicz(kod, parametry=None):
    """Wyniki bez tworzenia obiektu: rowek, średnice, uwagi. Tylko uszczelki profilowe."""
    parametry = dict(parametry or {})
    _sprawdz(kod, parametry)
    p = _Projekt(kod, parametry)
    z = p.zabudowa
    return {"wyniki": {nazwa: (wartosc, jednostka) for _, nazwa, wartosc, jednostka in p.wyniki()},
            "rowek": {"glebokosc": z.glebokosc, "szerokosc": z.szerokosc, "zgniot": z.zgniot, "wypelnienie": z.wypelnienie},
            "uwagi": [(u.poziom, u.tresc) for u in p.uwagi()]}


def bryla(kod, parametry=None, postac=ROBOCZA, sciezka=None):
    """Sama bryła (Part.Shape) bez obiektu w dokumencie.

    `sciezka`: zamknięty Part.Wire w płaszczyźnie XY dla uszczelek profilowych.
    """
    parametry = dict(parametry or {})
    _sprawdz(kod, parametry)
    if kod in _plaskie.RODZAJE:
        w = _wartosci(_plaskie.PARAMETRY, {**_plaskie.RODZAJE[kod][2], **parametry})
        return _plaskie.zbuduj(w, sciezka)[0]
    if kod in _specjalne.RODZAJE:
        r = _specjalne.RODZAJE[kod]
        return _specjalne.zbuduj(r, _wartosci(r.parametry, parametry))
    p, droga = _projekt_i_droga(kod, parametry, sciezka)
    return _obiekty.bryla_uszczelki(p, postac, droga)


def bryla_rowka(kod, parametry=None, parametry_rowka=None, sciezka=None):
    """Bryła do odjęcia od obudowy; powierzchnia uszczelniana leży na z = 0."""
    p, droga = _projekt_i_droga(kod, dict(parametry or {}), sciezka)
    return _rowki.narzedzie(p, _wartosci(_rowki.PARAMETRY, parametry_rowka), droga)


def _projekt_i_droga(kod, parametry, sciezka):
    from uszczelki import kontury
    p = _Projekt(kod, parametry, sciezka_jest_okregiem=False if sciezka is not None else None)
    if sciezka is not None:
        return p, kontury.uporzadkuj(sciezka)
    w = p.w
    if w.ksztalt_drogi == kontury.OKRAG:
        return p, None
    return p, kontury.kontur(w.ksztalt_drogi, w.dlugosc_konturu, w.szerokosc_konturu, w.promien_konturu, w.liczba_bokow)


def utworz(dokument, kod, parametry=None, etykieta=None):
    """Parametryczny obiekt w dokumencie. Po zmianach wywołaj dokument.recompute()."""
    parametry = dict(parametry or {})
    _sprawdz(kod, parametry)
    if kod in _plaskie.RODZAJE:
        return _obiekty.utworz_plaska(dokument, kod, parametry, etykieta)
    if kod in _specjalne.RODZAJE:
        return _obiekty.utworz_specjalna(dokument, kod, parametry, etykieta)
    return _obiekty.utworz_profilowa(dokument, kod, parametry, etykieta)


def dopasuj(kod, obiekt, podelementy, parametry=None, etykieta=None):
    """Uszczelka według ściany, krawędzi albo szkicu; idzie za zmianami modelu.

    `podelementy`: np. ["Face6"]; dla szkicu pusta lista.
    """
    parametry = dict(parametry or {})
    klucz = "ksztalt_obrysu" if kod in _plaskie.RODZAJE else "ksztalt_drogi"
    if kod not in _specjalne.RODZAJE:
        parametry.setdefault(klucz, _obiekty.Z_MODELU)
    uszczelka = utworz(obiekt.Document, kod, parametry, etykieta)
    uszczelka.Zrodlo = (obiekt, list(podelementy) or [""])
    return uszczelka


def utworz_rowek(uszczelka, parametry=None):
    """Narzędzie rowka (dla przepustu: gniazda) zależne od uszczelki."""
    return _zalezne.utworz_rowek(uszczelka, dict(parametry or {}))


def utworz_zlozenie(uszczelka, rowek=None):
    """Wycinki dwóch części współpracujących; przestawia uszczelkę w położenie po założeniu."""
    return _zalezne.utworz_zlozenie(uszczelka, rowek)


def wytnij_rowek(cel, rowek):
    """Part::Cut; oryginalny obiekt pozostaje bez zmian."""
    return _zalezne.wytnij(cel, rowek)
