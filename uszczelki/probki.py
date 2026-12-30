"""Zestawy próbek technologicznych i proste przyrządy do prób.

Każda próbka ma na chorągiewce wypukły identyfikator, np. C3. Ten sam
identyfikator jest w karcie próbek i przy wynikach zapisanych w materiale.
"""

import csv
import math
from dataclasses import dataclass, field

import FreeCAD as App
import Part

from . import obliczenia as obl
from . import technologia as tech
from .bryly import przesunieta, sprawdzona
from .jezyk import T
from .obiekty import bryla_uszczelki
from .projekt import DO_DRUKU, DO_WYWINIECIA, Projekt
from .uwagi import liczba

V = App.Vector
_SEGMENTY = {"A": "abcefg", "b": "cdefg", "C": "adef", "d": "bcdeg", "E": "adefg", "F": "aefg", "H": "bcefg", "J": "bcde",
             "L": "def", "P": "abefg", "U": "bcdef", "n": "ceg", "0": "abcdef", "1": "bc", "2": "abdeg", "3": "abcdg",
             "4": "bcfg", "5": "acdfg", "6": "acdefg", "7": "abc", "8": "abcdefg", "9": "abcdfg"}


@dataclass
class Probka:
    identyfikator: str
    opis: str
    bryla: object
    parametry: dict = field(default_factory=dict)
    ustawienia: dict = field(default_factory=dict)  # nadpisania programu tnącego tylko dla tej próbki


# --- Oznaczenia ----------------------------------------------------------------

def napis(tekst, wysokosc=4.0, kreska=0.8, wypuklosc=0.6):
    """Znaki siedmiosegmentowe z prostopadłościanów. Nie wymagają czcionki,
    a kreska 0,8 mm wychodzi także z miękkiego filamentu."""
    szer, bryly = wysokosc * 0.55, []
    for i, znak in enumerate(tekst):
        x0 = i * (szer + 1.4)
        for s in _SEGMENTY[znak]:
            x, y, dx, dy = _segment(s, szer, wysokosc, kreska)
            bryly.append(Part.makeBox(dx, dy, wypuklosc, V(x0 + x, y, 0)))
    return bryly


def _segment(s, b, h, k):
    pol = h / 2
    return {"a": (0, h - k, b, k), "g": (0, pol - k / 2, b, k), "d": (0, 0, b, k), "f": (0, pol, k, pol), "b": (b - k, pol, k, pol),
            "e": (0, 0, k, pol), "c": (b - k, 0, k, pol)}[s]


def z_choragiewka(bryla, identyfikator):
    """Dokleja z prawej strony tabliczkę 0,8 mm, którą po druku się odcina."""
    # Zasięg mierzymy na wysokości tabliczki: gabaryt łuku jest szerszy
    # niż materiał przy stole i tabliczka wisiałaby obok pierścienia.
    b = Part.makeCompound(bryla.slice(V(0, 0, 1), 0.4)).optimalBoundingBox(False)
    dlugosc, x, y = len(identyfikator) * 3.6 + 1.6, b.XMax - 0.6, b.Center.y
    tabliczka = Part.makeBox(dlugosc + 1.6, 6.4, 0.8, V(x, y - 3.2, 0))
    znaki = [przesunieta(z, V(x + 2.2, y - 2.0, 0.8 - 0.1)) for z in napis(identyfikator)]
    return sprawdzona(bryla.fuse([tabliczka, *znaki]).removeSplitter())


# --- Zestawy --------------------------------------------------------------------

def _pierscien(kod, parametry, postac=DO_DRUKU):
    return bryla_uszczelki(Projekt(kod, parametry), postac)


def _seria(litera, kod, warianty, wspolne, opis, postac=DO_DRUKU):
    """Jeden pierścień na wariant; opis dostaje wartości wariantu."""
    wynik = []
    for nr, wariant in enumerate(warianty, 1):
        dane = {**wspolne, **wariant}
        znak = f"{litera}{nr}"
        wynik.append(Probka(znak, T(opis).format(**{k: liczba(v) if isinstance(v, (int, float)) else T(v) for k, v in wariant.items()}),
                            z_choragiewka(_pierscien(kod, dane, postac), znak), {"rodzaj": kod, **dane}))
    return wynik


def o_ringi(druk):
    return _seria("A", "o_ring", [{"srednica_przekroju": d} for d in (2.0, 2.5, 3.0, 4.0, 5.0)],
                  {"srednica": 30.0, "splaszczenie": 0.3}, "O-ring Ø30, przekrój {srednica_przekroju} mm")


def profile_d(druk):
    warianty = [{"szerokosc": b, "wysokosc": h} for b, h in ((3, 2), (3, 3), (3, 4), (4, 4), (5, 4), (6, 4))]
    return _seria("b", "profil_d", warianty, {"srednica": 30.0, "wysokosc_scianki": 0.6}, "Profil D {szerokosc} × {wysokosc} mm")


def do_wywijania(druk):
    """Pierścienie na wałek Ø30 z różnym naciągiem oraz sam wałek pomiarowy."""
    wspolne = {"zabudowa": obl.W_WALKU, "bez_rowka": True, "srednica_walka": 30.0, "wysokosc_scianki": 0.8, "grubosc_podstawy": 1.4}
    probki = []
    for nr, (kod, b, h, naciag) in enumerate((("profil_d", 4, 4, 2), ("profil_d", 4, 4, 5), ("profil_d", 4, 4, 8), ("profil_d", 6, 4, 5),
                                              ("wargowy_1", 4, 4, 8), ("wargowy_2", 6, 4, 8), ("wargowy_3", 9, 4, 8)), 1):
        dane = {**wspolne, "szerokosc": b, "wysokosc": h, "naciag": naciag, "srednica_otworu": 30.0 + 2 * h}
        znak = f"C{nr}"
        nazwa = Projekt(kod, dane).rodzaj.nazwa
        probki.append(Probka(znak, T("{0} {1} × {2} mm na wałek Ø30, naciąg {3}%").format(T(nazwa), b, h, naciag),
                             z_choragiewka(_pierscien(kod, dane, DO_WYWINIECIA), znak), {"rodzaj": kod, **dane}))
    walek = Part.makeCylinder(15, 20).cut(Part.makeCylinder(12, 22, V(0, 0, -1)))
    probki.append(Probka("C0", T("Wałek pomiarowy Ø30 – wydrukuj z twardego materiału"), walek.makeChamfer(0.6, _gorna_krawedz(walek, 15))))
    return probki


def _gorna_krawedz(walek, promien):
    return [k for k in walek.Edges if isinstance(k.Curve, Part.Circle) and abs(k.Curve.Radius - promien) < 1e-6 and k.Curve.Center.z > 1]


def _wargi(litera, kod, szerokosc):
    def zestaw(druk):
        # Grubości w wielokrotnościach ścieżki: tak widać, ile ścieżek potrzebuje warga.
        warianty = [{"grubosc_wargi": round(druk.sciezka * n, 2), "grubosc_konca": round(druk.sciezka * n, 2)} for n in (1, 1.5, 2, 3)]
        return _seria(litera, kod, warianty, {"srednica": 30.0, "szerokosc": szerokosc, "wysokosc": 5.0, "promien_przejscia": 0.3},
                      "Warga {grubosc_wargi} mm")
    return zestaw


def scianki(druk):
    """Pionowe ścianki o grubości od 1 do 5 ścieżek na wspólnych podstawkach."""
    probki = []
    for n in range(1, 6):
        g = round(druk.sciezka * n, 2)
        bryla = Part.makeBox(25, 8, 1.2).fuse(Part.makeBox(25, g, 10, V(0, 4 - g / 2, 0))).removeSplitter()
        probki.append(Probka(f"F{n}", T("Ścianka {0} mm ({1} × ścieżka)").format(liczba(g), n), z_choragiewka(bryla, f"F{n}"), {"grubosc": g}))
    return probki


def komorowe(druk):
    warianty = [{"grubosc_scianki": s, "grubosc_dna": s, "ksztalt_komory": k} for s, k in
                ((0.8, "kropla (bez podpór)"), (1.2, "kropla (bez podpór)"), (1.6, "kropla (bez podpór)"), (1.2, "zgodna ze ścianką"))]
    return _seria("H", "komorowy", warianty, {"srednica": 30.0, "szerokosc": 6.0, "wysokosc": 6.0}, "Ścianka {grubosc_scianki} mm, komora {ksztalt_komory}")


def wypelnienia(druk):
    """Walce o różnym wypełnieniu. Różnica jest w ustawieniach obiektu, nie
    w kształcie, dlatego zestaw ma sens w projekcie Bambu Studio."""
    probki = []
    for nr, gestosc in enumerate((10, 20, 30, 40, 60, 100), 1):
        d = tech.Druk(druk.dysza, druk.warstwa, tech.SZCZELNA if gestosc == 100 else tech.GABCZASTA, druk.obrysy, gestosc)
        ustawienia = tech.ustawienia_procesu(d, Projekt("prostokatny", {"szerokosc": 13, "wysokosc": 6.3}).przekroj)
        wybrane = {k: ustawienia[k] for k in ("wall_loops", "sparse_infill_density", "sparse_infill_pattern")}
        probki.append(Probka(f"J{nr}", T("Walec Ø13 × 6,3 mm, wypełnienie {0}%").format(gestosc),
                             z_choragiewka(Part.makeCylinder(6.5, 6.3), f"J{nr}"), {"wypelnienie": gestosc}, wybrane))
    return probki


def rozwarstwienie(druk):
    """Paski leżące i stojące: stosunek siły zerwania pokazuje, ile słabsze są warstwy."""
    def pasek(stojacy):
        p = Part.makeBox(40, 10, 2)
        p = p.cut([Part.makeCylinder(2, 4, V(x, 5, -1)) for x in (5, 35)] + [Part.makeCylinder(8, 4, V(20, y, -1)) for y in (-5, 15)])
        if stojacy:
            p.rotate(V(), V(0, 1, 0), -90)
            stopa = Part.makeBox(10, 14, 0.8, V(-6, -2, 0))
            p = przesunieta(p.copy(), V(0, 0, 0)).fuse(stopa)
        return p
    return [Probka("L1", T("Pasek leżący: siła działa wzdłuż ścieżek"), z_choragiewka(pasek(False), "L1"), {"orientacja": "leżąca"}),
            Probka("L2", T("Pasek stojący: siła rozrywa warstwy"), z_choragiewka(pasek(True), "L2"), {"orientacja": "stojąca"})]


def zgniot(druk):
    """Walce o wymiarach próbki typu B z ISO 815-1 (Ø13 × 6,3 mm)."""
    return [Probka(f"P{nr}", T("Walec Ø13 × 6,3 mm do próby zgniotu, sztuka {0}").format(nr), z_choragiewka(Part.makeCylinder(6.5, 6.3), f"P{nr}"),
                   {"srednica": 13.0, "wysokosc": 6.3}) for nr in range(1, 4)]


def szczelnosc(druk):
    """Pierścienie Ø40 pasujące do przyrządu z kubkiem."""
    wspolne = {"wymiar_nadrzedny": "średnica podziałowa", "srednica": 40.0}
    lista = (("o_ring", {"srednica_przekroju": 3.0, "splaszczenie": 0.3}), ("profil_d", {"szerokosc": 4.0, "wysokosc": 3.0}),
             ("z_przetloczeniami", {"szerokosc": 6.0, "grubosc": 2.0, "liczba_linii": 1, "szerokosc_linii": 2.0, "wysokosc_linii": 1.0}),
             ("wargowy_2", {"szerokosc": 6.0, "wysokosc": 3.0, "grubosc_podstawy": 1.2, "grubosc_wargi": 0.9, "kat_wargi": 15.0}))
    probki = []
    for nr, (kod, dane) in enumerate(lista, 1):
        pelne = {**wspolne, **dane}
        nazwa = Projekt(kod, pelne).rodzaj.nazwa
        probki.append(Probka(f"U{nr}", T("{0}, Ø40 w osi, wysokość 3 mm").format(T(nazwa)), z_choragiewka(_pierscien(kod, pelne), f"U{nr}"), {"rodzaj": kod, **pelne}))
    return probki


def kalibracja(druk):
    pierscienie = [Part.makeCylinder(d / 2 + 2, 4).cut(Part.makeCylinder(d / 2, 6, V(0, 0, -1))) for d in (20, 40)]
    wynik = [Probka(f"n{nr}", T("Pierścień: wewnątrz {0} mm, na zewnątrz {1} mm, wysokość 4 mm").format(d, d + 4), z_choragiewka(p, f"n{nr}"),
                    {"srednica_wewnetrzna": d, "srednica_zewnetrzna": d + 4, "wysokosc": 4}) for nr, (d, p) in enumerate(zip((20, 40), pierscienie), 1)]
    belka = Part.makeBox(60, 8, 10)
    return wynik + [Probka("n3", T("Belka 60 × 8 × 10 mm do pomiaru skurczu"), z_choragiewka(belka, "n3"), {"dlugosc": 60, "szerokosc": 8, "wysokosc": 10})]


ZESTAWY = (
    ("O-ringi o różnych przekrojach", o_ringi, "Zmierz owalność przekroju i sprawdź ślad spłaszczenia."),
    ("Profile D o różnych proporcjach", profile_d, "Sprawdź stateczność na stole i gładkość łuku."),
    ("Pierścienie do wywijania", do_wywijania, "Wywiń każdy na wałek C0 i zapisz, czy zostaje na miejscu po godzinie."),
    ("Dwuwargowe, różna grubość warg", _wargi("d", "wargowy_2", 6.0), "Znajdź najcieńszą wargę, która drukuje się bez dziur."),
    ("Trójwargowe, różna grubość warg", _wargi("E", "wargowy_3", 9.0), "Znajdź najcieńszą wargę, która drukuje się bez dziur."),
    ("Grubości ścianek", scianki, "Zmierz rzeczywistą grubość suwmiarką bez ściskania."),
    ("Profile komorowe", komorowe, "Przetnij próbkę i sprawdź, czy strop komory jest zamknięty."),
    ("Stopnie wypełnienia", wypelnienia, "Ściśnij między płytkami i porównaj siłę dla tego samego ugięcia."),
    ("Rozwarstwienie", rozwarstwienie, "Rozciągaj wagą hakową i zapisz siłę zerwania obu pasków."),
    ("Zgniot", zgniot, "Zmierz wysokość przed próbą, po 24 h ściśnięcia i 30 minut po zwolnieniu."),
    ("Szczelność", szczelnosc, "Załóż w kubku próbnym z wodą, bez ciśnienia. Zapisz zgniot i czas do pierwszej kropli."),
    ("Kalibracja wymiarów", kalibracja, "Zmierz po ostygnięciu. Program obliczy skurcz w poziomie i w pionie."),
)


# --- Przyrządy ----------------------------------------------------------------------

def przyrzad_zgniotu(wysokosc_probki=6.3, zgnioty=(10, 15, 20, 25, 30)):
    """Dwie płytki i tuleje dystansowe, które ustalają zgniot bez pomiaru siły."""
    plytka = Part.makeBox(40, 40, 5, V(-20, -20, 0)).cut([Part.makeCylinder(1.7, 7, V(x, y, -1)) for x in (-15, 15) for y in (-15, 15)])
    czesci = [Probka("", T("Płytka dolna, twardy materiał"), plytka), Probka("", T("Płytka górna, twardy materiał"), plytka.copy())]
    for s in zgnioty:
        h = wysokosc_probki * (1 - s / 100)
        for nr in range(4):
            tuleja = Part.makeCylinder(3.5, h).cut(Part.makeCylinder(1.7, h + 2, V(0, 0, -1)))
            czesci.append(Probka("", T("Tuleja {0} mm – zgniot {1}%, sztuka {2}").format(liczba(h), s, nr + 1), tuleja, {"wysokosc": h, "zgniot": s}))
    return czesci


def przyrzad_szczelnosci(wysokosc_uszczelki=3.0, zgnioty=(10, 20, 30)):
    """Kubek z kołnierzem i pokrywa. Tylko woda bez ciśnienia: przyrząd
    drukowany z plastiku nie może być zbiornikiem ciśnieniowym."""
    otwory = [Part.makeCylinder(1.7, 40, V(31 * math.cos(math.radians(60 * i)), 31 * math.sin(math.radians(60 * i)), -5)) for i in range(6)]
    kubek = Part.makeCylinder(18, 30).fuse(Part.makeCylinder(36, 5, V(0, 0, 25))).cut([Part.makeCylinder(15, 30, V(0, 0, 3)), *otwory])
    # Niski próg od środka ustala pierścień, ale nie przejmuje docisku.
    prog = Part.makeCylinder(16.4, 0.8, V(0, 0, 30)).cut(Part.makeCylinder(15, 2, V(0, 0, 29.5)))
    pokrywa = Part.makeCylinder(36, 5).cut(otwory)
    czesci = [Probka("", T("Kubek z kołnierzem, twardy materiał"), kubek.fuse(prog).removeSplitter()), Probka("", T("Pokrywa, twardy materiał"), pokrywa)]
    for s in zgnioty:
        h = wysokosc_uszczelki * (1 - s / 100)
        for nr in range(6):
            tuleja = Part.makeCylinder(3.5, h).cut(Part.makeCylinder(1.7, h + 2, V(0, 0, -1)))
            czesci.append(Probka("", T("Tuleja {0} mm – zgniot {1}%, sztuka {2}").format(liczba(h), s, nr + 1), tuleja, {"wysokosc": h, "zgniot": s}))
    return czesci


# --- Karta i wyniki ------------------------------------------------------------------

def zapisz_karte(sciezka, probki, material, druk):
    """CSV ze średnikiem: otwiera się w arkuszu z polskimi i rosyjskimi ustawieniami."""
    with open(sciezka, "w", newline="", encoding="utf-8-sig") as plik:
        pisarz = csv.writer(plik, delimiter=";")
        pisarz.writerow([T(n) for n in ("Identyfikator", "Opis", "Parametry", "Materiał", "Dysza [mm]", "Warstwa [mm]", "Wynik pomiaru", "Obserwacje")])
        for p in probki:
            opis = ", ".join(f"{k} = {liczba(v) if isinstance(v, (int, float)) else v}" for k, v in p.parametry.items())
            pisarz.writerow([p.identyfikator, p.opis, opis, material, liczba(druk.dysza), liczba(druk.warstwa), "", ""])
    return sciezka


def skurcz_z_pomiaru(wymiar_modelu, wymiar_zmierzony):
    """Skurcz w procentach do wpisania w profil materiału."""
    if wymiar_modelu <= 0 or wymiar_zmierzony <= 0:
        raise ValueError(T("Wymiary muszą być dodatnie."))
    return (wymiar_modelu - wymiar_zmierzony) / wymiar_modelu * 100


def odksztalcenie_trwale(przed, sciesnione, po):
    """Trwałe odkształcenie według ISO 815-1: (h₀ − h₁)/(h₀ − hₛ)·100."""
    if przed <= sciesnione:
        raise ValueError(T("Wysokość ściśnięta musi być mniejsza od początkowej."))
    return (przed - po) / (przed - sciesnione) * 100
