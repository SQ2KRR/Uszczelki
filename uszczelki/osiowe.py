"""Kapturek, korek i V-ring: kształty, które wystarczy obrócić wokół osi.

Każdy stoi na szerokim, płaskim końcu, a ścianki pochylają się najwyżej
o 45°, więc żaden nie potrzebuje podpór. Moduł nie zna FreeCAD.
"""

import math

from .jezyk import T
from .kontur import BladGeometrii, Przekroj, zaokraglona_lamana
from .parametry import LICZBA, PROCENT, Parametr
from .uwagi import informacja, liczba, ostrzezenie

ZADZIOR = 0.45  # mm; jedna ścieżka dyszy 0,4 wystająca poza ściankę


def _przekroj(punkty):
    return Przekroj(zaokraglona_lamana([p if len(p) == 3 else (*p, 0) for p in punkty])[0])


# --- Kapturek na rurkę, śrubę albo wałek ---------------------------------------------

KAPTUREK = (
    Parametr("srednica_rurki", "Średnica rurki", 4.75, "Średnica zewnętrzna rurki, śruby albo wałka. Przewód hamulcowy ma zwykle 4,75 mm.",
             1.5, 200, symbol="d"),
    Parametr("zacisk", "Zacisk", 5.0, "O ile procent wnętrze jest mniejsze od rurki.", 0, 25, PROCENT),
    Parametr("dlugosc", "Długość", 14.0, "Głębokość nasunięcia na rurkę.", 3, 200, symbol="L"),
    Parametr("grubosc_scianki", "Grubość ścianki", 1.3, "Trzy ścieżki dyszy 0,4 to 1,26 mm.", 0.4, 15, symbol="t"),
    Parametr("grubosc_dna", "Grubość dna", 1.6, "Zamknięty koniec, który leży na stole.", 0.4, 30),
)


def kapturek(w):
    r, h = w.srednica_rurki / 2 * (1 - w.zacisk / 100), w.grubosc_dna + w.dlugosc
    faza = min(0.6, w.grubosc_scianki / 2)
    zew = r + w.grubosc_scianki
    return _przekroj([(0, 0), (zew, 0, 0.3), (zew, h, 0.3), (r + faza, h), (r, h - faza), (r, w.grubosc_dna), (0, w.grubosc_dna)])


# --- Korek do rury ---------------------------------------------------------------------

KOREK = (
    Parametr("srednica_wewnetrzna", "Średnica wewnętrzna rury", 16.0, "Wnętrze rury albo otworu.", 3, 300, symbol="d"),
    Parametr("wcisk", "Wcisk żeber", 0.4, "O ile żebro jest większe od otworu na promieniu. Żebra się uginają, a rdzeń wchodzi luźno.",
             0, 3),
    Parametr("dlugosc", "Długość", 12.0, "Część wchodząca do rury.", 3, 200, symbol="L"),
    Parametr("liczba_zeber", "Liczba żeber", 3, "Każde żebro to osobna linia uszczelnienia.", 1, 12, LICZBA),
    Parametr("srednica_kolnierza", "Średnica kołnierza", 20.0, "Kołnierz opiera się na czole rury.", 4, 350, symbol="K"),
    Parametr("grubosc_kolnierza", "Grubość kołnierza", 2.0, "Kołnierz leży na stole.", 0.4, 20),
)


def korek(w):
    r, wysieg = w.srednica_wewnetrzna / 2, max(0.8, 0.12 * w.srednica_wewnetrzna / 2) + w.wcisk
    rdzen, zebro, k = r + w.wcisk - wysieg, r + w.wcisk, w.srednica_kolnierza / 2
    if k < r + 0.5:
        raise BladGeometrii(T("Kołnierz musi być większy od otworu rury, inaczej korek wpadnie do środka."))
    # Żebro: spód 45°, prosty czubek na jedną ścieżkę i strome zejście z góry.
    wysokosc = wysieg + 0.5 + wysieg / 2
    podzialka = w.dlugosc / w.liczba_zeber
    if podzialka < wysokosc:
        raise BladGeometrii(T("Żebra się nie mieszczą. Korek z {0} żebrami musi mieć co najmniej {1} mm długości.").format(
            w.liczba_zeber, liczba(w.liczba_zeber * wysokosc, 1)))
    g = w.grubosc_kolnierza
    punkty = [(0, 0), (k, 0, 0.3), (k, g, 0.3), (rdzen, g)]
    for i in range(w.liczba_zeber):
        z = g + i * podzialka + podzialka - wysokosc
        punkty += [(rdzen, z), (zebro, z + wysieg), (zebro, z + wysieg + 0.5), (rdzen, z + wysokosc)]
    szczyt = g + w.dlugosc
    srodek = rdzen - max(1.6, 0.25 * rdzen)
    if srodek < 1.5:
        return _przekroj([*punkty, (0, szczyt)])
    # Pusty w środku ugina się przy wciskaniu i drukuje się szybciej.
    return _przekroj([*punkty, (srodek, szczyt), (srodek, g), (0, g)])


# --- V-ring -------------------------------------------------------------------------------

V_RING = (
    Parametr("srednica_walka", "Średnica wałka", 12.0, "Wałek, na który naciągasz pierścień. Obraca się razem z nim.", 3, 500, symbol="d"),
    Parametr("naciag_v", "Naciąg", 5.0, "O ile procent otwór jest mniejszy od wałka. Naciąg trzyma pierścień na miejscu.", 0, 20, PROCENT),
    Parametr("szerokosc_korpusu", "Szerokość korpusu", 3.0, "Wymiar od wałka na zewnątrz.", 1.2, 40),
    Parametr("wysokosc_korpusu", "Wysokość korpusu", 4.0, "Wymiar wzdłuż wałka, bez wargi.", 1.5, 40),
    Parametr("wysieg_wargi", "Wysięg wargi", 3.0, "O ile warga wystaje poza korpus. Biegnie pod 45°.", 1, 40),
    Parametr("grubosc_wargi", "Grubość wargi", 0.9, "Dwie ścieżki dyszy 0,4 to 0,84 mm.", 0.4, 8, symbol="t"),
)


def v_ring(w):
    r, b, h = w.srednica_walka / 2 * (1 - w.naciag_v / 100), w.szerokosc_korpusu, w.wysokosc_korpusu
    pozioma = w.grubosc_wargi * math.sqrt(2)
    nasada = h - max(0.6, 0.7 * w.grubosc_wargi)
    if pozioma > b - 0.4 or nasada < 0.6:
        raise BladGeometrii(T("Warga jest za gruba na ten korpus. Pogrub korpus albo zmniejsz wargę."))
    bok, czubek = r + b, nasada + w.wysieg_wargi
    # Wewnętrzna strona wargi schodzi równolegle do zewnętrznej aż do wierzchu korpusu.
    wewnatrz = bok + w.wysieg_wargi - pozioma
    if czubek <= h + 0.4:
        raise BladGeometrii(T("Warga nie wystaje ponad korpus. Zwiększ jej wysięg."))
    return _przekroj([(r, 0, 0.3), (bok, 0, 0.3), (bok, nasada, 0.2), (bok + w.wysieg_wargi, czubek), (wewnatrz, czubek),
                      (wewnatrz - (czubek - h), h, 0.2), (r, h, 0.3)])


def wyniki_v_ringu(w):
    luzem = v_ring(w).zakres()[3]
    ugiecie = ugiecie_v_ringu(w)
    return [("", "Wysokość luzem", luzem, "mm"), ("", "Wysokość po założeniu", luzem - ugiecie, "mm")]


def ugiecie_v_ringu(w):
    """Warga ma się położyć lekko: trzecia część tego, co wystaje ponad korpus."""
    return (v_ring(w).zakres()[3] - w.wysokosc_korpusu) / 3


def uwagi_v_ringu(w):
    return [informacja(T("Ustaw pierścień tak, żeby warga ugięła się o około {0} mm na gładkiej, prostopadłej ściance. Posmaruj ją.").format(
        liczba(ugiecie_v_ringu(w), 1))),
            ostrzezenie(T("Chroni wolno obracający się wałek przed brudem i zachlapaniem. TPU grzeje się od tarcia, a trwałości nikt nie zmierzył."))]
