"""Uszczelnienia, które nie są przekrojem prowadzonym po linii:
przepusty kablowe, membrany, mieszki i osłony."""

import math
from dataclasses import dataclass

import FreeCAD as App
import Part

from .bryly import drut, sprawdzona
from .kontur import BladGeometrii, Przekroj, gruba_lamana, przesuniecie, zaokraglona_lamana
from .parametry import LICZBA, PROCENT, Parametr, tak_nie

V = App.Vector


@dataclass(frozen=True)
class RodzajSpecjalny:
    kod: str
    nazwa: str
    opis: str
    parametry: tuple
    przekroj: object   # wartości → Przekroj we współrzędnych (promień, wysokość)
    dodatki: object = None  # (bryła, wartości) → bryła


def zbuduj(rodzaj, w):
    """Obrót przekroju z ewentualnym domknięciem osi i operacjami dodatkowymi."""
    bryla = Part.Face(drut(rodzaj.przekroj(w).obrys, lambda r, z: V(r, 0, z))).revolve(V(), V(0, 0, 1), 360)
    bryla = sprawdzona(bryla if bryla.Volume > 0 else bryla.reversed())
    return sprawdzona(rodzaj.dodatki(bryla, w)) if rodzaj.dodatki else bryla


# --- Przepust kablowy --------------------------------------------------------

def _przekroj_przepustu(w):
    """Kołnierz, szyjka w otworze ścianki i stożkowy zaczep po drugiej stronie."""
    szyjka = w.srednica_otworu / 2 - w.luz_przepustu / 2
    zaczep = w.srednica_otworu / 2 * (1 + w.zaczep / 100)
    kolnierz = w.srednica_kolnierza / 2
    if kolnierz <= w.srednica_otworu / 2 + 0.5:
        raise BladGeometrii("Kołnierz przepustu musi być większy od otworu w ściance.")
    k, g, a = w.grubosc_kolnierza, w.grubosc_scianki, w.dlugosc_zaczepu
    os = 0.0 if _osobne_otwory(w) else _promien_przewodu(w)
    if szyjka - os < 0.8:
        raise BladGeometrii("Między przewodem i ścianką zostaje mniej niż 0,8 mm materiału.")
    stozek = max(szyjka * 0.85, os + 0.6)
    punkty = [(os, 0, 0), (kolnierz, 0, 0), (kolnierz, k, min(0.4, k * 0.3)), (szyjka, k, 0.2), (szyjka, k + g, 0.2),
              (zaczep, k + g, 0.3), (zaczep, k + g + a * 0.3, 0.3), (stozek, k + g + a, 0.3), (os, k + g + a, 0)]
    return Przekroj(zaokraglona_lamana(punkty)[0])


def _promien_przewodu(w):
    return w.srednica_przewodu / 2 * (1 - w.zacisk / 100)


def _osobne_otwory(w):
    return w.liczba_przewodow > 1 or w.grubosc_membrany > 0


def polozenia_przewodow(w):
    """Jeden przewód w osi, więcej – na okręgu; od siedmiu także w środku."""
    n = w.liczba_przewodow
    if n == 1:
        return [(0.0, 0.0)]
    na_okregu = n - 1 if n >= 7 else n
    podzialka = (_promien_przewodu(w) * 2 + w.odstep_przewodow) / 2
    r = podzialka / math.sin(math.pi / na_okregu)
    punkty = [(r * math.cos(2 * math.pi * i / na_okregu), r * math.sin(2 * math.pi * i / na_okregu)) for i in range(na_okregu)]
    return punkty + ([(0.0, 0.0)] if n >= 7 else [])


def _dodatki_przepustu(bryla, w):
    wysokosc = bryla.BoundBox.ZMax
    if _osobne_otwory(w):
        r, miejsca = _promien_przewodu(w), polozenia_przewodow(w)
        zasieg = max(math.hypot(x, y) for x, y in miejsca) + r
        if zasieg > w.srednica_otworu / 2 - w.luz_przepustu / 2 - 0.8:
            raise BladGeometrii("Przewody nie mieszczą się w szyjce przepustu. Powiększ otwór w ściance.")
        # Membrana zostaje od strony kołnierza; przebija się ją przewodem.
        dol = w.grubosc_membrany if w.grubosc_membrany > 0 else -1.0
        bryla = bryla.cut([Part.makeCylinder(r, wysokosc + 2, V(x, y, dol)) for x, y in miejsca])
    if w.naciecie:
        r_maks = w.srednica_kolnierza / 2 + 1
        for x, y in polozenia_przewodow(w):
            kat = math.degrees(math.atan2(y, x)) if (x, y) != (0.0, 0.0) else 0.0
            klin = Part.makeBox(r_maks, w.szerokosc_naciecia, wysokosc + 2, V(0, -w.szerokosc_naciecia / 2, -1))
            klin.rotate(V(), V(0, 0, 1), kat)
            klin.translate(V(x, y, 0))
            bryla = bryla.cut(klin)
    return bryla


# --- Membrana i mieszek ------------------------------------------------------

def _przekroj_membrany(w):
    r, t, ro = w.srednica / 2, w.grubosc_membrany, w.srednica / 2 - w.szerokosc_obrzeza
    if ro <= 1:
        raise BladGeometrii("Obrzeże zajmuje całą membranę.")
    n, a, srodek = w.liczba_fal, w.wysokosc_fali, ro * 0.35
    z0 = w.grubosc_obrzeza / 2
    osie = [(0.0, 0.0), (srodek, 0.0)] if n else [(0.0, 0.0)]
    krok = (ro * 0.95 - srodek) / (2 * n) if n else 0
    for i in range(n):
        osie += [(srodek + krok * (2 * i + 1), a * (-1) ** i), (srodek + krok * (2 * i + 2), 0.0)]
    pion = t / 2 / math.cos(math.atan2(a, krok)) if n else t / 2
    # Promień fal zależny od grubości: ostra fala pękałaby na zgięciu.
    rz = 1.5 * t
    gora = [(x, z0 + z + (t / 2 if z == 0 and i < 2 else pion), rz if 0 < x else 0) for i, (x, z) in enumerate(osie)]
    dol = [(x, z0 + z - (t / 2 if z == 0 and i < 2 else pion), rz if 0 < x else 0) for i, (x, z) in enumerate(osie)]
    h = w.grubosc_obrzeza
    obrzeze = [(ro, z0 - t / 2, 0.2), (ro, 0, 0), (r, 0, 0), (r, h, 0.3), (ro, h, 0.3), (ro, z0 + t / 2, 0.2)]
    return Przekroj(zaokraglona_lamana(dol + obrzeze + gora[::-1])[0])


def _przekroj_mieszka(w):
    """Ścianka zygzakowa; średnice końców mogą być różne (osłona stożkowa)."""
    r1, r2, t = w.srednica_dolna / 2, w.srednica_gorna / 2, w.grubosc_scianki
    n, h, l1, l2 = w.liczba_fald, w.wysokosc_fald / 2, w.dlugosc_kolnierza_dolnego, w.dlugosc_kolnierza_gornego
    os = [(r1 + t / 2, 0.0), (r1 + t / 2, l1)]
    for i in range(n):
        r = r1 + (r2 - r1) * (i + 0.5) / n
        os += [(r + t / 2 + w.glebokosc_fald, l1 + h * (2 * i + 1)), (r1 + (r2 - r1) * (i + 1) / n + t / 2, l1 + h * (2 * i + 2))]
    os.append((r2 + t / 2, l1 + 2 * n * h + l2))
    if h * 2 < t * 2:
        raise BladGeometrii("Fałdy są niższe niż dwie grubości ścianki – mieszek by się skleił.")
    p = Przekroj(zaokraglona_lamana(gruba_lamana(os, t, w.promien_zgiecia, 0.1))[0])
    return p.przeksztalc(przesuniecie(0, -p.zakres()[2]))


# --- Parametry ---------------------------------------------------------------

RODZAJE = {r.kod: r for r in (
    RodzajSpecjalny("przepust", "Przepust kablowy", "Wciskany w otwór ścianki; obejmuje jeden lub kilka przewodów.", (
        Parametr("srednica_otworu", "Otwór w ściance", 12.0, "Średnica otworu w obudowie.", 3, 200, symbol="D"),
        Parametr("grubosc_scianki", "Grubość ścianki", 2.5, "Grubość ścianki obudowy, którą obejmuje przepust.", 0.5, 30, symbol="g"),
        Parametr("srednica_przewodu", "Średnica przewodu", 5.0, "Zmierzona średnica zewnętrzna przewodu.", 0.5, 150, symbol="d"),
        Parametr("zacisk", "Zacisk na przewodzie", 10.0, "O ile procent otwór jest mniejszy od przewodu.", 0, 40, PROCENT),
        Parametr("liczba_przewodow", "Liczba przewodów", 1, "Ile jednakowych przewodów przechodzi przez przepust.", 1, 13, LICZBA),
        Parametr("odstep_przewodow", "Odstęp przewodów", 1.2, "Materiał między sąsiednimi przewodami.", 0.6, 20, zaawansowany=True),
        Parametr("srednica_kolnierza", "Średnica kołnierza", 18.0, "Kołnierz od strony zewnętrznej obudowy.", 4, 250, symbol="K"),
        Parametr("grubosc_kolnierza", "Grubość kołnierza", 2.0, "Grubość kołnierza.", 0.4, 20),
        Parametr("dlugosc_zaczepu", "Długość zaczepu", 4.0, "Długość części za ścianką.", 1, 40),
        Parametr("zaczep", "Wysięg zaczepu", 10.0, "O ile procent zaczep jest większy od otworu.", 0, 40, PROCENT, zaawansowany=True),
        Parametr("luz_przepustu", "Luz szyjki", 0.0, "Różnica średnic otworu i szyjki. Zero: szyjka dotyka ścianki.", -1, 3, zaawansowany=True),
        Parametr("grubosc_membrany", "Membrana do przebicia", 0.0, "Cienkie dno zamiast otwartego otworu. Zero je usuwa.", 0, 5, zaawansowany=True),
        tak_nie("naciecie", "Nacięcie montażowe", False, "Rozcina przepust, żeby założyć go na przewód z wtyczką. "
                "Nacięcie jest drogą przecieku."),
        Parametr("szerokosc_naciecia", "Szerokość nacięcia", 0.2, "Szerokość szczeliny nacięcia.", 0.05, 3, zaawansowany=True)),
        _przekroj_przepustu, _dodatki_przepustu),
    RodzajSpecjalny("membrana", "Membrana", "Cienka przegroda z grubszym obrzeżem; fale zwiększają skok.", (
        Parametr("srednica", "Średnica zewnętrzna", 50.0, "Średnica z obrzeżem.", 5, 500, symbol="D"),
        Parametr("grubosc_membrany", "Grubość membrany", 0.8, "Grubość cienkiej części.", 0.2, 10, symbol="t"),
        Parametr("szerokosc_obrzeza", "Szerokość obrzeża", 5.0, "Obrzeże zaciskane między częściami.", 1, 100),
        Parametr("grubosc_obrzeza", "Grubość obrzeża", 2.4, "Grubość obrzeża.", 0.4, 30),
        Parametr("liczba_fal", "Liczba fal", 2, "Koncentryczne fale. Zero daje płaską membranę.", 0, 8, LICZBA),
        Parametr("wysokosc_fali", "Wysokość fali", 1.5, "Wychylenie fali od płaszczyzny.", 0.1, 20)), _przekroj_membrany),
    RodzajSpecjalny("mieszek", "Mieszek i osłona przeciwpyłowa", "Harmonijka osłaniająca przegub, drążek lub wałek.", (
        Parametr("srednica_dolna", "Średnica wewnętrzna dołu", 20.0, "Średnica części, na którą wchodzi dolny koniec.", 2, 500),
        Parametr("srednica_gorna", "Średnica wewnętrzna góry", 20.0, "Średnica części, na którą wchodzi górny koniec.", 2, 500),
        Parametr("grubosc_scianki", "Grubość ścianki", 0.9, "Stała grubość ścianki.", 0.2, 10, symbol="t"),
        Parametr("liczba_fald", "Liczba fałd", 5, "Im więcej fałd, tym większy skok.", 1, 40, LICZBA),
        Parametr("glebokosc_fald", "Głębokość fałd", 5.0, "Wysięg fałdy na zewnątrz.", 0.5, 100),
        Parametr("wysokosc_fald", "Wysokość fałdy", 11.0, "Wysokość jednej fałdy. Druk bez podpór wymaga co najmniej dwóch "
                 "głębokości.", 1, 200),
        Parametr("promien_zgiecia", "Promień zgięcia", 0.6, "Promień wewnętrzny zgięcia.", 0, 20, zaawansowany=True),
        Parametr("dlugosc_kolnierza_dolnego", "Kołnierz dolny", 6.0, "Prosta część dołu pod opaskę.", 0.5, 100),
        Parametr("dlugosc_kolnierza_gornego", "Kołnierz górny", 6.0, "Prosta część góry pod opaskę.", 0.5, 100)), _przekroj_mieszka),
)}
