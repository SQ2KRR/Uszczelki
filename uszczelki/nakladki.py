"""Nakładki na krawędź blachy, płyty albo ścianki obudowy.

Profil U z zadziorami trzyma się krawędzi sam, a uszczelnia garb albo
warga. Rowek U patrzy w dół, więc wszystko drukuje się bez podpór.
"""

import math

from .elementy_przekroju import kropla_w_kole, podmien_odcinek, warga_ukosna, wymiary_obrysu, z_wielokata
from .jezyk import T
from .kontur import BladGeometrii, Luk, Przekroj, Wymiar, zaokraglona_lamana
from .parametry import LICZBA, Parametr, wybor

GARB_GORA, GARB_BOK, WARGA_GORA, WARGA_BOK, BEZ = ("garb na górze", "garb z boku", "warga na górze", "warga z boku", "bez dodatku")
DODATKI = (GARB_GORA, GARB_BOK, WARGA_GORA, WARGA_BOK, BEZ)
KAT_WARGI_BOCZNEJ = math.radians(40)  # od pionu; wargę o większym kącie trzeba by podpierać
KAT_WARGI_GORNEJ = math.radians(35)
KAT_SPODU_GARBU = math.radians(49)       # od pionu, tuż przed granicą nawisu 50°

PARAMETRY = (
    Parametr("grubosc_krawedzi_panelu", "Grubość blachy lub ścianki", 2.0, "Grubość krawędzi, na którą wchodzi profil. Zmierz razem "
             "z lakierem.", 0.4, 30, symbol="g"),
    Parametr("glebokosc_osadzenia", "Głębokość osadzenia", 7.0, "Jak głęboko krawędź wchodzi w profil.", 1, 60, symbol="l"),
    Parametr("grubosc_scianki", "Grubość ścianki profilu", 1.6, "Grubość ramion obejmujących krawędź.", 0.4, 20, symbol="s"),
    Parametr("liczba_zadziorow", "Liczba zadziorów", 2, "Zadziory na każdym ramieniu.", 0, 8, LICZBA),
    Parametr("dlugosc_zadzioru", "Długość zadzioru", 0.6, "O ile zadzior wystaje do szczeliny.", 0.1, 5),
    wybor("dodatek_nakladki", "Część uszczelniająca", DODATKI, "Garb na górze uszczelnia pokrywę dociskaną z góry, garb z boku drzwiczki, "
          "które zamykają się obok krawędzi. Warga potrzebuje mniejszego docisku. Bez dodatku zostaje sama osłona ostrej krawędzi."),
    Parametr("srednica_garbu", "Wielkość garbu lub wargi", 6.0, "Średnica pustej rurki albo wysięg wargi. Zero usuwa dodatek.", 0, 60),
    Parametr("grubosc_garbu", "Ścianka garbu lub grubość wargi", 1.0, "Grubość ścianki rurki albo wargi. Decyduje o miękkości.", 0.2, 10),
)


def nakladka(w):
    """Profil zaciskany na krawędzi, z wewnętrznymi zadziorami."""
    polowa, gora = w.grubosc_krawedzi_panelu / 2 + w.grubosc_scianki, w.glebokosc_osadzenia + w.grubosc_scianki
    dodatek = w.dodatek_nakladki if w.srednica_garbu > 0 else BEZ
    budowa = {GARB_GORA: _garb_na_gorze, GARB_BOK: _garb_z_boku, WARGA_GORA: _warga_na_gorze, WARGA_BOK: _warga_z_boku}.get(dodatek, _sam_profil)
    p = budowa(w, _wnetrze(w), polowa, gora)
    g = w.grubosc_krawedzi_panelu
    p.wymiary.append(Wymiar((-g / 2, 0), (g / 2, 0), "g", "poziomy", -2))
    if dodatek in (GARB_BOK, WARGA_BOK):
        p.docisk = (max(p.obrys.lamana(4)), (-1, 0))
    if dodatek == BEZ:
        p.docisk = ()
    return p


def _wnetrze(w):
    """Od lewej stopki przez szczelinę na blachę do prawej stopki."""
    g, l, s = w.grubosc_krawedzi_panelu, w.glebokosc_osadzenia, w.grubosc_scianki
    zadziory = _zadziory(g / 2, l, w.liczba_zadziorow, w.dlugosc_zadzioru)
    lewa = [(-g / 2 - s, 0, s * 0.3), (-g / 2, 0, s * 0.3), *((-x, y, r) for x, y, r in zadziory), (-g / 2, l, 0.2)]
    prawa = [(g / 2, l, 0.2), *reversed(zadziory), (g / 2, 0, s * 0.3), (g / 2 + s, 0, s * 0.3)]
    return lewa + prawa


def _zadziory(polowa, glebokosc, n, dlugosc):
    wynik = []
    for i in range(n):
        v = glebokosc * (i + 0.6) / (n + 0.4)
        wynik += [(polowa, v - dlugosc * 1.2, 0), (polowa - dlugosc, v, 0.1), (polowa, v + dlugosc * 0.4, 0)]
    return wynik


def _sam_profil(w, wnetrze, polowa, gora):
    r = w.grubosc_scianki * 0.6
    return z_wielokata([*wnetrze, (polowa, gora, r), (-polowa, gora, r)])


# --- Garby -----------------------------------------------------------------------

def _promien_garbu(w):
    r = w.srednica_garbu / 2
    if r - w.grubosc_garbu < 0.3:
        raise BladGeometrii(T("Ścianka garbu jest za gruba – komora w środku by zanikła."))
    return r


def _z_garbem(punkty, poczatek, koniec, luk, srodek, r_komory):
    kontur = podmien_odcinek(zaokraglona_lamana(punkty)[0], poczatek, koniec, luk)
    p = Przekroj(kontur, [kropla_w_kole(srodek, r_komory)])
    p.wymiary = wymiary_obrysu(p)
    return p


def _garb_na_gorze(w, wnetrze, polowa, gora):
    """Pusta rurka na grzbiecie – miękka część dociskana pokrywą."""
    r = _promien_garbu(w)
    e = min(r * 0.8, polowa * 0.85)
    srodek = (0.0, gora + math.sqrt(r * r - e * e))
    kat = math.asin((srodek[1] - gora) / r)
    punkty = [*wnetrze, (polowa, gora, 0.0), (e, gora, 0.0), (-e, gora, 0.0), (-polowa, gora, 0.0)]
    luk = Luk(srodek, (r, 0.0), (0.0, r), -kat, math.pi + kat)
    return _z_garbem(punkty, (e, gora), (-e, gora), luk, srodek, r - w.grubosc_garbu)


def _odstep_garbu(r, r_komory, scianka):
    """Odległość środka rurki od ramienia. Komora może wejść w ramię
    najwyżej na 30% grubości, bo osłabione ramię puściłoby blachę."""
    return max(0.3 * r, 2 * r_komory / (1 + math.sqrt(2)) - 0.3 * scianka)


def _garb_z_boku(w, wnetrze, polowa, gora):
    """Rurka przy ramieniu. Spód schodzi do ramienia skośnie, inaczej pierwsze
    warstwy rurki wisiałyby w powietrzu."""
    r, naroze = _promien_garbu(w), w.grubosc_scianki * 0.3
    odstep = _odstep_garbu(r, r - w.grubosc_garbu, w.grubosc_scianki)
    styk = math.pi - math.acos(odstep / r)
    srodek = (polowa + odstep, gora - naroze - 0.1 - r * math.sin(styk))
    luk = Luk(srodek, (r, 0.0), (0.0, r), -KAT_SPODU_GARBU, styk)
    dol, szczyt = luk.punkt(0), luk.punkt(1)
    nizej = dol[1] - (dol[0] - polowa) / math.tan(KAT_SPODU_GARBU)
    if nizej < 0.1:
        raise BladGeometrii(T("Garb z boku jest za duży dla tej głębokości osadzenia. Zmniejsz go albo osadź profil głębiej."))
    punkty = [*wnetrze, (polowa, nizej, 0.0), (*dol, 0.0), (*szczyt, 0.0), (polowa, gora, naroze), (-polowa, gora, naroze)]
    return _z_garbem(punkty, dol, szczyt, luk, srodek, r - w.grubosc_garbu)


# --- Wargi -----------------------------------------------------------------------

def _warga_na_gorze(w, wnetrze, polowa, gora):
    t = w.grubosc_garbu
    if t > polowa:
        raise BladGeometrii(T("Warga jest za gruba dla tego profilu. Pocień ją albo pogrub ścianki."))
    if w.srednica_garbu < 1.5 * t:
        raise BladGeometrii(T("Warga jest za krótka względem grubości i nie ugnie się. Zwiększ wielkość albo pocień wargę."))
    warga = warga_ukosna(-0.25 * polowa, KAT_WARGI_GORNEJ, gora, gora + w.srednica_garbu, t, t, 0.5 * t)
    naroze = w.grubosc_scianki * 0.3
    return z_wielokata([*wnetrze, (polowa, gora, naroze), *warga, (-polowa, gora, naroze)])


def _warga_z_boku(w, wnetrze, polowa, gora):
    """Warga wyrasta z ramienia w bok i w górę, więc każda warstwa ma oparcie."""
    t, wysieg, naroze = w.grubosc_garbu, w.srednica_garbu, w.grubosc_scianki * 0.6
    if wysieg < 1.5 * t:
        raise BladGeometrii(T("Warga jest za krótka względem grubości i nie ugnie się. Zwiększ wielkość albo pocień wargę."))
    s, c = math.sin(KAT_WARGI_BOCZNEJ), math.cos(KAT_WARGI_BOCZNEJ)
    nizej = min(0.4 * gora, gora - naroze - 0.1 - t / s)
    if nizej < 0.3:
        raise BladGeometrii(T("Warga nie mieści się na ramieniu. Pocień ją albo osadź profil głębiej."))
    czubek = (polowa + wysieg, nizej + wysieg * c / s)
    punkty = [*wnetrze, (polowa, nizej, 0.3 * t), (*czubek, 0.4 * t), (czubek[0] - c * t, czubek[1] + s * t, 0.4 * t),
              (polowa, nizej + t / s, 0.5 * t), (polowa, gora, naroze), (-polowa, gora, naroze)]
    return z_wielokata(punkty)
