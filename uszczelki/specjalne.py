"""Uszczelnienia, które nie są przekrojem prowadzonym po linii:
przepusty kablowe, zaślepki, korki, przyssawki, membrany, mieszki i osłony."""

import math
from dataclasses import dataclass

import FreeCAD as App
import Part

from . import bryly_korka, bryly_przyssawek, korek_gwintowany, osiowe, przyssawki, rysunek_korka
from .bryly import drut, sprawdzona
from .jezyk import T
from .kontur import BladGeometrii, Przekroj, gruba_lamana, przesuniecie, zaokraglona_lamana
from .parametry import LICZBA, PROCENT, Parametr, tak_nie, wybor
from .uwagi import liczba

V = App.Vector
# Rodzaje wciskane w otwór ścianki: mają wspólny kołnierz, szyjkę, zaczep i gniazdo.
W_SCIANCE = ("przepust", "przepust_stopniowany", "zaslepka")


@dataclass(frozen=True)
class RodzajSpecjalny:
    kod: str
    nazwa: str
    opis: str
    parametry: tuple
    przekroj: object   # wartości → Przekroj we współrzędnych (promień, wysokość)
    dodatki: object = None  # (bryła, wartości) → bryła
    wyniki: object = None   # wartości → [(klucz wzoru, nazwa, wartość, jednostka)]
    uwagi: object = None    # wartości → [Uwaga]
    rysunek: object = None  # (wartości, kolory) → SVG, gdy przekrój samej bryły nie pokazuje tego, co ważne


def zbuduj(rodzaj, w):
    """Obrót przekroju z ewentualnym domknięciem osi i operacjami dodatkowymi."""
    bryla = Part.Face(drut(rodzaj.przekroj(w).obrys, lambda r, z: V(r, 0, z))).revolve(V(), V(0, 0, 1), 360)
    bryla = sprawdzona(bryla if bryla.Volume > 0 else bryla.reversed())
    return sprawdzona(rodzaj.dodatki(bryla, w)) if rodzaj.dodatki else bryla


# --- Przepust kablowy --------------------------------------------------------

def _przekroj_przepustu(w):
    """Kołnierz, szyjka w otworze ścianki i stożkowy zaczep po drugiej stronie."""
    os = 0.0 if _osobne_otwory(w) else _promien_przewodu(w)
    punkty = [(os, 0, 0), *_zewnetrze(w, os + 0.6), (os, _wysokosc_zaczepu(w), 0)]
    if _promien_szyjki(w) - os < 0.8:
        raise BladGeometrii(T("Między przewodem i ścianką zostaje mniej niż 0,8 mm materiału."))
    return Przekroj(zaokraglona_lamana(punkty)[0])


def _promien_szyjki(w):
    return w.srednica_otworu / 2 - w.luz_przepustu / 2


def _wysokosc_zaczepu(w):
    return w.grubosc_kolnierza + w.grubosc_scianki + w.dlugosc_zaczepu


def _zewnetrze(w, najmniejszy_koniec):
    """Zewnętrzny zarys od spodu kołnierza do końca zaczepu."""
    szyjka, zaczep = _promien_szyjki(w), w.srednica_otworu / 2 * (1 + w.zaczep / 100)
    kolnierz = w.srednica_kolnierza / 2
    if kolnierz <= w.srednica_otworu / 2 + 0.5:
        raise BladGeometrii(T("Kołnierz musi być większy od otworu w ściance."))
    k, g, a = w.grubosc_kolnierza, w.grubosc_scianki, w.dlugosc_zaczepu
    stozek = max(szyjka * 0.85, najmniejszy_koniec)
    return [(kolnierz, 0, 0), (kolnierz, k, min(0.4, k * 0.3)), (szyjka, k, 0.2), (szyjka, k + g, 0.2),
            (zaczep, k + g, 0.3), (zaczep, k + g + a * 0.3, 0.3), (stozek, k + g + a, 0.3)]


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
            raise BladGeometrii(T("Przewody nie mieszczą się w szyjce przepustu. Powiększ otwór w ściance."))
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


def _przekroj_stopniowanego(w):
    """Przepust z zamkniętym stożkiem ze stopni. Ucina się go na stopniu
    pasującym do przewodu; nieucięty jest zaślepką."""
    n, t, h = w.liczba_stopni, w.grubosc_stozka, w.wysokosc_stopnia
    if w.srednica_najmniejsza >= w.srednica_najwieksza:
        raise BladGeometrii(T("Najmniejszy stopień musi być węższy od największego."))
    if _promien_szyjki(w) - w.srednica_najwieksza / 2 < 0.8:
        raise BladGeometrii(T("Między największym stopniem i ścianką zostaje mniej niż 0,8 mm. Zmniejsz stopień albo powiększ otwór."))
    promienie = [(w.srednica_najwieksza + (w.srednica_najmniejsza - w.srednica_najwieksza) * i / (n - 1)) / 2 for i in range(n)]
    uskok = promienie[0] - promienie[1]
    if h < uskok + 1:
        raise BladGeometrii(T("Stopnie są za niskie na tę różnicę średnic. Zwiększ wysokość stopnia albo ich liczbę."))
    dol = _wysokosc_zaczepu(w)
    wnetrze, zewnatrz = [(promienie[0], 0, 0)], []
    for nr, r in enumerate(promienie):
        poczatek = dol + nr * h
        if nr:
            # Przejście pod 45° drukuje się bez podpór, a przewód się po nim ślizga.
            wnetrze.append((r, poczatek + uskok, 0.2))
            zewnatrz.append((r + t, poczatek + uskok + 0.414 * t, 0.2))
        wnetrze.append((r, poczatek + h, 0.2))
        zewnatrz.append((r + t, poczatek + h + 0.414 * t, 0.2))
    szczyt = dol + n * h + promienie[-1]
    punkty = [*wnetrze, (0, szczyt, 0), (0, szczyt + math.sqrt(2) * t, 0), *reversed(zewnatrz), (promienie[0] + t, dol, 0.2)]
    return Przekroj(zaokraglona_lamana(punkty + list(reversed(_zewnetrze(w, promienie[0] + t + 0.05))))[0])


def _przekroj_zaslepki(w):
    """Kołnierz z pustym trzpieniem: pusty ugina się przy wciskaniu."""
    zaczep, srodek = _wysokosc_zaczepu(w), _promien_szyjki(w) - w.grubosc_trzpienia
    if srodek < 0.8:
        return Przekroj(zaokraglona_lamana([(0, 0, 0), *_zewnetrze(w, 0.5), (0, zaczep, 0)])[0])
    punkty = [(0, 0, 0), *_zewnetrze(w, srodek + 0.6), (srodek, zaczep, 0.2), (srodek, w.grubosc_kolnierza, 0.3), (0, w.grubosc_kolnierza, 0)]
    return Przekroj(zaokraglona_lamana(punkty)[0])


# --- Membrana i mieszek ------------------------------------------------------

NA_SPODZIE, W_SRODKU = "na spodzie (bez podpór)", "w środku obrzeża"


def _przekroj_membrany(w):
    return _membrana_na_spodzie(w) if w.polozenie_membrany == NA_SPODZIE else _membrana_w_srodku(w)


def _membrana_na_spodzie(w):
    """Membrana leży na stole, a fale mają ścianki pod 45°, więc drukują się bez podpór."""
    r, t, ro, a, n = w.srednica / 2, w.grubosc_membrany, w.srednica / 2 - w.szerokosc_obrzeza, w.wysokosc_fali, w.liczba_fal
    if ro <= 1:
        raise BladGeometrii(T("Obrzeże zajmuje całą membranę."))
    if t >= w.grubosc_obrzeza:
        raise BladGeometrii(T("Membrana musi być cieńsza od obrzeża."))
    dodatek = t * (math.sqrt(2) - 1)      # ścianka fali mierzona w poprzek ma tę samą grubość co płaska część
    podstawa, srodek = 2 * (a + dodatek), ro * 0.35
    podzialka = (ro - srodek) / max(1, n)
    if n and podzialka < podstawa + 0.6:
        raise BladGeometrii(T("Fale się nie mieszczą. Zmniejsz ich liczbę albo wysokość poniżej {0} mm.").format(
            liczba((podzialka - 0.6) / 2 - dodatek, 1)))
    spod, gora = [(0, 0, 0)], [(0, t, 0)]
    for i in range(n):
        x = srodek + podzialka * (i + 0.5)
        spod += [(x - a, 0, 0), (x, a, 0.3), (x + a, 0, 0)]
        gora += [(x - podstawa / 2, t, 0.3), (x, a + t + dodatek, 0.3 + t), (x + podstawa / 2, t, 0.3)]
    obrzeze = [(r, 0, 0), (r, w.grubosc_obrzeza, 0.3), (ro, w.grubosc_obrzeza, 0.3), (ro, t, 0.2)]
    return Przekroj(zaokraglona_lamana([*spod, *obrzeze, *reversed(gora)])[0])


def _membrana_w_srodku(w):
    r, t, ro = w.srednica / 2, w.grubosc_membrany, w.srednica / 2 - w.szerokosc_obrzeza
    if ro <= 1:
        raise BladGeometrii(T("Obrzeże zajmuje całą membranę."))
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
        raise BladGeometrii(T("Fałdy są niższe niż dwie grubości ścianki – mieszek by się skleił."))
    p = Przekroj(zaokraglona_lamana(gruba_lamana(os, t, w.promien_zgiecia, 0.1))[0])
    return p.przeksztalc(przesuniecie(0, -p.zakres()[2]))


# --- Parametry ---------------------------------------------------------------

_OTWOR = (
    Parametr("srednica_otworu", "Otwór w ściance", 12.0, "Średnica otworu w obudowie.", 3, 200, symbol="D"),
    Parametr("grubosc_scianki", "Grubość ścianki", 2.5, "Grubość ścianki obudowy, którą obejmuje przepust.", 0.5, 30, symbol="g"),
)
_KOLNIERZ = (
    Parametr("srednica_kolnierza", "Średnica kołnierza", 18.0, "Kołnierz od strony zewnętrznej obudowy.", 4, 250, symbol="K"),
    Parametr("grubosc_kolnierza", "Grubość kołnierza", 2.0, "Grubość kołnierza.", 0.4, 20),
    Parametr("dlugosc_zaczepu", "Długość zaczepu", 4.0, "Długość części za ścianką.", 1, 40),
    Parametr("zaczep", "Wysięg zaczepu", 10.0, "O ile procent zaczep jest większy od otworu.", 0, 40, PROCENT, zaawansowany=True),
    Parametr("luz_przepustu", "Luz szyjki", 0.0, "Różnica średnic otworu i szyjki. Zero: szyjka dotyka ścianki.", -1, 3, zaawansowany=True),
)

RODZAJE = {r.kod: r for r in (
    RodzajSpecjalny("przepust", "Przepust kablowy", "Wciskany w otwór ścianki; obejmuje jeden lub kilka przewodów.", (
        *_OTWOR,
        Parametr("srednica_przewodu", "Średnica przewodu", 5.0, "Zmierzona średnica zewnętrzna przewodu.", 0.5, 150, symbol="d"),
        Parametr("zacisk", "Zacisk na przewodzie", 10.0, "O ile procent otwór jest mniejszy od przewodu.", 0, 40, PROCENT),
        Parametr("liczba_przewodow", "Liczba przewodów", 1, "Ile jednakowych przewodów przechodzi przez przepust.", 1, 13, LICZBA),
        Parametr("odstep_przewodow", "Odstęp przewodów", 1.2, "Materiał między sąsiednimi przewodami.", 0.6, 20, zaawansowany=True),
        *_KOLNIERZ,
        Parametr("grubosc_membrany", "Membrana do przebicia", 0.0, "Cienkie dno zamiast otwartego otworu. Zero je usuwa.", 0, 5, zaawansowany=True),
        tak_nie("naciecie", "Nacięcie montażowe", False, "Rozcina przepust, żeby założyć go na przewód z wtyczką. "
                "Nacięcie jest drogą przecieku."),
        Parametr("szerokosc_naciecia", "Szerokość nacięcia", 0.2, "Szerokość szczeliny nacięcia.", 0.05, 3, zaawansowany=True)),
        _przekroj_przepustu, _dodatki_przepustu),
    RodzajSpecjalny("przepust_stopniowany", "Przepust do przycięcia", "Zamknięty stożek ze stopni: utnij go tam, gdzie pasuje do przewodu. "
                    "Nieucięty zaślepia otwór.", (
        *_OTWOR,
        Parametr("srednica_najwieksza", "Największy przewód", 7.0, "Wewnętrzna średnica pierwszego stopnia.", 1, 150),
        Parametr("srednica_najmniejsza", "Najmniejszy przewód", 2.5, "Wewnętrzna średnica ostatniego stopnia.", 0.8, 140),
        Parametr("liczba_stopni", "Liczba stopni", 4, "Im więcej stopni, tym łatwiej trafić w średnicę przewodu.", 2, 12, LICZBA),
        Parametr("wysokosc_stopnia", "Wysokość stopnia", 4.0, "Długość jednego stopnia. Na niej przewód jest uszczelniony.", 1.5, 40),
        Parametr("grubosc_stozka", "Ścianka stożka", 0.9, "Cienka ścianka lepiej obejmuje przewód. Dysza 0,4 potrzebuje co najmniej "
                 "0,84 mm na dwie ścieżki.", 0.4, 10, symbol="t"),
        *_KOLNIERZ), _przekroj_stopniowanego),
    RodzajSpecjalny("zaslepka", "Zaślepka otworu", "Zamyka nieużywany otwór w obudowie.", (
        *_OTWOR,
        Parametr("grubosc_trzpienia", "Ścianka trzpienia", 1.6, "Trzpień jest pusty, więc ugina się przy wciskaniu. Większa od promienia "
                 "otworu daje pełny.", 0.6, 30, symbol="t"),
        *_KOLNIERZ), _przekroj_zaslepki),
    RodzajSpecjalny("korek_gwintowany", "Korek z gwintem", "Wkręcany w otwór po dławiku: PG, metryczny albo rurowy. Pełny lub rozcięty, zakładany "
                    "na przewód z boku, z niskim łbem.", korek_gwintowany.PARAMETRY, korek_gwintowany.przekroj, bryly_korka.dodatki,
                    korek_gwintowany.wyniki, korek_gwintowany.uwagi, rysunek_korka.rysunek),
    RodzajSpecjalny("przyssawka", "Przyssawka", "Jedna czasza i szyjka, sześć zakończeń: ucho, uchwyt na rurkę, dźwignia, przyłącze "
                    "podciśnienia z góry lub z boku i grzybek.", przyssawki.PARAMETRY, przyssawki.przekroj, bryly_przyssawek.dodatki, przyssawki.wyniki,
                    przyssawki.uwagi),
    RodzajSpecjalny("kapturek", "Kapturek na rurkę", "Zakrywa koniec rurki, śruby albo wałka. Pasuje też na przewód hamulcowy odłożony na "
                    "półkę.", osiowe.KAPTUREK, osiowe.kapturek),
    RodzajSpecjalny("korek", "Korek do rury", "Zatyka rurę od środka. Uszczelniają go miękkie żebra.", osiowe.KOREK, osiowe.korek),
    RodzajSpecjalny("v_ring", "V-ring na wałek", "Pierścień naciągany na wałek, z wargą opartą o ściankę. Osłania łożysko przed brudem.",
                    osiowe.V_RING, osiowe.v_ring, wyniki=osiowe.wyniki_v_ringu, uwagi=osiowe.uwagi_v_ringu),
    RodzajSpecjalny("membrana", "Membrana", "Cienka przegroda z grubszym obrzeżem; fale zwiększają skok.", (
        Parametr("srednica", "Średnica zewnętrzna", 50.0, "Średnica z obrzeżem.", 5, 500, symbol="D"),
        Parametr("grubosc_membrany", "Grubość membrany", 0.8, "Grubość cienkiej części.", 0.2, 10, symbol="t"),
        Parametr("szerokosc_obrzeza", "Szerokość obrzeża", 5.0, "Obrzeże zaciskane między częściami.", 1, 100),
        Parametr("grubosc_obrzeza", "Grubość obrzeża", 2.4, "Grubość obrzeża.", 0.4, 30),
        Parametr("liczba_fal", "Liczba fal", 2, "Koncentryczne fale. Zero daje płaską membranę.", 0, 8, LICZBA),
        Parametr("wysokosc_fali", "Wysokość fali", 1.5, "Wychylenie fali od płaszczyzny.", 0.1, 20),
        wybor("polozenie_membrany", "Położenie membrany", (NA_SPODZIE, W_SRODKU), "Na spodzie obrzeża membrana leży na stole. W środku wisi "
              "w powietrzu i potrzebuje podpór.", zaawansowany=True)), _przekroj_membrany),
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
