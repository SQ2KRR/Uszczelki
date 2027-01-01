"""Zbiera polskie teksty interfejsu i pokazuje, czego brakuje w tłumaczeniach.

    freecadcmd narzedzia/zbierz_teksty.py

Teksty są w dwóch miejscach: w wywołaniach T("…") i w tabelach danych, które
interfejs tłumaczy dopiero przy pokazywaniu. Nazwy parametrów i opcji zostają
w tabelach po polsku, bo w tej postaci trafiają do zapisanych projektów.
"""

import ast
import json
import os
import re
import sys

KATALOG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if KATALOG not in sys.path:
    sys.path.insert(0, KATALOG)
JEZYKI = os.path.join(KATALOG, "uszczelki", "jezyki")


def pliki_zrodlowe():
    pakiet = os.path.join(KATALOG, "uszczelki")
    katalogi = (KATALOG, pakiet, os.path.join(pakiet, "gui"))
    return sorted(os.path.join(k, n) for k in katalogi for n in os.listdir(k) if n.endswith(".py") and n != "jezyk.py")


def _argumenty_t(wezel):
    """Literały wewnątrz T(…), także po obu stronach „jeżeli”."""
    if isinstance(wezel, ast.Constant) and isinstance(wezel.value, str):
        yield wezel.value
    if isinstance(wezel, ast.IfExp):
        yield from _argumenty_t(wezel.body)
        yield from _argumenty_t(wezel.orelse)


def z_kodu():
    wynik = []
    for sciezka in pliki_zrodlowe():
        with open(sciezka, encoding="utf-8") as plik:
            drzewo = ast.parse(plik.read())
        for w in ast.walk(drzewo):
            if isinstance(w, ast.Call) and getattr(w.func, "id", "") == "T" and w.args:
                wynik += _argumenty_t(w.args[0])
    return wynik


def _parametry():
    """Wszystkie tabele parametrów, z każdego modułu; nowa tabela trafia tu sama."""
    from uszczelki import dobor, przekroje, specjalne
    from uszczelki.parametry import Parametr
    tabele = [r.parametry for r in (*dobor.PRZYPADKI.values(), *przekroje.PRZEKROJE, *specjalne.RODZAJE.values())]
    for nazwa, modul in list(sys.modules.items()):
        if nazwa.startswith("uszczelki."):
            tabele += [w for w in vars(modul).values() if isinstance(w, tuple)]
            tabele += [(w,) for w in vars(modul).values() if isinstance(w, Parametr)]
    return [p for t in tabele for p in t if isinstance(p, Parametr)]


def _z_projektow():
    """Nazwy wyników; zależą od zabudowy, więc trzeba policzyć po jednym projekcie każdego rodzaju."""
    from uszczelki import obliczenia as obl
    from uszczelki import przekroje, specjalne
    from uszczelki.parametry import wartosci
    from uszczelki.projekt import Projekt
    wynik = []
    for r in przekroje.PRZEKROJE:
        for zabudowa in (obl.OSIOWA, obl.W_WALKU, obl.W_OTWORZE):
            try:
                wyniki = Projekt(r.kod, {"zabudowa": zabudowa, "material": "Bambu TPU 95A HF"}).wyniki()
            except ValueError:
                continue
            wynik += [x for _, nazwa, _, jednostka in wyniki for x in (nazwa, jednostka)]
    for r in specjalne.RODZAJE.values():
        for wybrane in _wybory(r.parametry) if r.wyniki else ():
            try:
                wyniki = r.wyniki(wartosci(r.parametry, wybrane))
            except ValueError:
                continue
            # Pierwsza nazwa przyssawki zawiera liczbę i jest tłumaczona już w swoim module.
            wynik += [x for _, nazwa, _, jednostka in wyniki for x in (nazwa, jednostka) if not re.search(r"\d", nazwa)]
    return wynik


def _wybory(parametry):
    """Po jednej zmianie na raz: wyniki korka na wprost mają inne nazwy niż korka z rowkiem."""
    return [{}, *({p.nazwa: opcja} for p in parametry for opcja in p.opcje)]


def z_danych():
    from uszczelki import bryly_przyssawek, dobor, eksport, materialy, obiekty, obliczenia, plaskie, probki, przekroje, przyssawki, rowki, specjalne
    from uszczelki import technologia, wywijanie, zalezne, zastosowania
    from uszczelki.dokumentacja import ZASTRZEZENIE
    from uszczelki.projekt import POSTACIE
    wynik = [ZASTRZEZENIE, obiekty.NAZWA_WLASNEGO, obiekty.ZA_BLISKO_OTWOROW, technologia.ODWROCONY, *POSTACIE, *zalezne.CZESCI, *bryly_przyssawek.CZESCI,
             *przyssawki.TYLKO_PLASKA.values()]
    for p in _parametry():
        wynik += [p.etykieta, p.podpowiedz, *p.opcje] + ([p.jednostka] if p.jednostka not in ("wybór", "tak/nie", "tekst") else [])
    for r in (*przekroje.PRZEKROJE, *specjalne.RODZAJE.values()):
        wynik += [r.nazwa, r.opis, getattr(r, "grupa", "")]
    wynik += [x for nazwa, opis, _ in plaskie.RODZAJE.values() for x in (nazwa, opis)]
    wynik += [x for z in (*zastosowania.ZASTOSOWANIA, *dobor.PRZYPADKI.values()) for x in (z.nazwa, z.opis)]
    wynik += [x for w in obliczenia.WZORY.values() for x in (w.nazwa, w.wzor, w.jednostka, w.zrodlo, w.zakres, w.rodzaj)]
    wynik += [x for w in wywijanie.WZORY_WYWIJANIA for x in w]
    wynik += [x for _, nazwa, jednostka, opis in materialy.POLA for x in (nazwa, jednostka, opis)]
    wynik += [str(m.get(k) or "") for m in materialy.wbudowane() for k in ("nazwa", "rodzaj", "uwagi", "zrodlo", "odpornosc_uv", "odpornosc_chemiczna")]
    wynik += [x for nazwa, _, wskazowka in probki.ZESTAWY for x in (nazwa, wskazowka)]
    wynik += [*technologia.OPISY_STRUKTUR.values(), *eksport.NAZWY_USTAWIEN.values(), *eksport._NAZWY_WARTOSCI.values()]
    return wynik + _z_projektow()


def _z_okien():
    """Tabele w modułach okien wymagają Qt, więc czytamy je ze źródła."""
    from uszczelki.gui import okno_pomocy, okno_probek, polecenia, stan
    return ([nazwa for nazwa, _ in okno_pomocy.DZIALY] + list(okno_probek.WIELKOSCI) + list(okno_probek.OPISY_WYNIKOW)
            + [x for p in polecenia.POLECENIA.values() for x in p.teksty] + [stan.GRUPA_PLASKIE, stan.GRUPA_SPECJALNE, stan.GRUPA_WLASNE])


def do_tlumaczenia(tekst):
    """Same liczby, symbole i oznaczenia zostają bez zmian w każdym języku."""
    return bool(re.search(r"[A-Za-zĄ-ż]", tekst))


def wszystkie():
    teksty = z_kodu() + z_danych()
    try:
        teksty += _z_okien()
    except ImportError:
        pass    # Bez okna FreeCAD nie ma Qt; te teksty sprawdza test panelu.
    return [t for t in dict.fromkeys(teksty) if do_tlumaczenia(t)]


def tlumaczenie(kod):
    try:
        with open(os.path.join(JEZYKI, f"{kod}.json"), encoding="utf-8") as plik:
            return json.load(plik)
    except FileNotFoundError:
        return {}


def braki(kod):
    znane = tlumaczenie(kod)
    return [t for t in wszystkie() if t not in znane]


if __name__ == "__main__":
    wynik = {kod: braki(kod) for kod in ("en", "ru")}
    with open(os.environ.get("USZCZELKI_WYNIK", os.path.join(KATALOG, "braki_tlumaczen.json")), "w", encoding="utf-8") as plik:
        json.dump(wynik, plik, ensure_ascii=False, indent=1)
