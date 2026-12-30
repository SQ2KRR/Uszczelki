"""Wywijanie pierścienia wydrukowanego płasko.

Pierścień drukuje się podstawą na stole, a potem obraca się jego przekrój
o 90° wokół osi obwodowej: płaska podstawa trafia na wałek albo do otworu,
a strona robocza na zewnątrz albo do środka.

MODEL. Przekrój obraca się jak sztywna figura, a włókna obwodowe zmieniają
długość. To opis geometryczny z liniową sprężystością, a nie symulacja
mechaniczna. Nie obejmuje pełzania, tarcia, rozwarstwienia ani nieliniowości
materiału. Wynik pokazuje, które wymiary warto próbować.

Oznaczenia: a – odległość włókna od środka ciężkości w kierunku promienia,
b – w kierunku osi, φ – kąt obrotu, R – promień środka ciężkości.
    ε = [δ + a·(cos φ − 1) − b·sin φ] / (R + a)
"""

import math
from dataclasses import dataclass, field

from .jezyk import T
from .kontur import BladGeometrii, obrot, przesuniecie
from .uwagi import informacja, liczba, ostrzezenie
from .warga_osiowa import dlugosc_wargi

DO_WALKA = "podstawa na wałek"
DO_OTWORU = "podstawa do otworu"
KIERUNKI = (DO_WALKA, DO_OTWORU)

WZORY_WYWIJANIA = (
    ("Odkształcenie obwodowe włókna", "ε = [δ + a(cos φ − 1) − b sin φ] / (R + a)", "geometria sztywnego obrotu przekroju"),
    ("Moment powrotny na mm obwodu", "m = E/R² · [I_aa(1 − cos φ) sin φ + I_bb sin φ cos φ − I_ab(cos 2φ − cos φ)]",
     "pochodna energii sprężystej po kącie; pierścień cienki, S. Timoshenko, Strength of Materials, cz. II"),
    ("Naciąg potrzebny do ustalenia podstawy", "ε_min = 2·m·R / (E·A·B)", "równowaga momentu z naciskiem rozłożonym na "
     "szerokości podstawy; moduł E się skraca"),
    ("Pofalowanie wargi", "ε_kr = 0,425·π²/[12(1 − ν²)]·(t/l)²", "Timoshenko, Gere, Theory of Elastic Stability: płyta "
     "z wolnym brzegiem; ν = 0,5"),
    ("Wyboczenie ściskanego pierścienia", "ε_kr = 3·I_aa / (A·R²)", "Timoshenko, Gere: pierścień pod równomiernym "
     "naciskiem, bez podparcia otworem – wartość ostrożna"),
)


@dataclass
class Wywiniecie:
    kierunek: str
    promien_druku: float           # środek ciężkości w położeniu do druku
    promien_montazu: float         # środek ciężkości po wywinięciu
    srednica_wewnetrzna_druku: float
    naciag: float                  # % względem średnicy wydruku
    odksztalcenie_maks: float      # %
    odksztalcenie_min: float       # %
    moment_na_modul: float         # m/E [mm²]; mnożony przez E daje N
    naciag_wymagany: float         # % przy współczynniku 1
    wspolczynnik_ustalenia: float
    smuklosc: float                # największy wymiar przekroju / R
    granica_falowania: float       # % albo 0, gdy brak warg
    granica_wyboczenia: float      # % albo 0, gdy nie dotyczy
    sciskanie_warg: float = 0.0    # %
    punkty: list = field(default_factory=list)  # (u, v, ε%) na brzegu przekroju
    uwagi: list = field(default_factory=list)


def analizuj(przekroj, srednica_osadzenia, kierunek=DO_WALKA, naciag=3.0, warga=None, modul=None, dopuszczalne=None):
    """Liczy średnicę wydruku i odkształcenia po wywinięciu.

    `srednica_osadzenia`: średnica wałka (lub dna rowka) albo otworu, na której
    ma leżeć podstawa. `warga`: (grubość, długość, wysokość nasady).
    `naciag` dla otworu oznacza nadwyżkę, czyli ściśnięcie na obwodzie.
    """
    m = przekroj.momenty()
    odleglosc = m.sv - przekroj.zakres()[2]
    znak = 1 if kierunek == DO_WALKA else -1
    r_montazu = srednica_osadzenia / 2 + znak * odleglosc
    r_druku = r_montazu / (1 + znak * naciag / 100)
    if r_druku - przekroj.szerokosc() / 2 <= 0.5:
        raise BladGeometrii(T("Średnica jest za mała: w położeniu do druku pierścień nie miałby otworu."))
    delta = r_montazu - r_druku
    punkty = [(u, v, _odksztalcenie(u - m.su, v - m.sv, r_druku, delta, znak)) for u, v in przekroj.obrys.lamana()]
    moment = (m.iuu + znak * m.iuv) / r_druku ** 2
    w = _zloz_wynik(przekroj, m, kierunek, naciag, r_druku, r_montazu, moment, punkty)
    if warga:
        w.granica_falowania = 42.5 * math.pi ** 2 / 9 * (warga[0] / warga[1]) ** 2
        # Faluje tylko warga; podstawa jest krępa, więc jej ściskanie jest niegroźne.
        w.sciskanie_warg = max(0.0, -min(e for _, v, e in punkty if v >= warga[2] - 1e-6))
    w.granica_wyboczenia = 0.0 if kierunek == DO_WALKA else 300 * m.iuu / (m.pole * r_montazu ** 2)
    w.uwagi = _oceny(w, modul, dopuszczalne)
    return w


def _odksztalcenie(a, b, r, delta, znak):
    """Obrót o ±90°: nowa odległość włókna od osi pierścienia to ±b zamiast a."""
    return (delta + znak * b - a) / (r + a) * 100


def _zloz_wynik(przekroj, m, kierunek, naciag, r_druku, r_montazu, moment, punkty):
    eps = [p[2] for p in punkty]
    podstawa = przekroj.szerokosc_podstawy()
    wymagany = 200 * abs(moment) * r_druku / (m.pole * podstawa) if podstawa > 0 else math.inf
    ustalenie = naciag / wymagany if wymagany else math.inf
    srednica = 2 * (r_druku - m.su + przekroj.zakres()[0])
    smuklosc = max(przekroj.szerokosc(), przekroj.wysokosc()) / r_druku
    return Wywiniecie(kierunek, r_druku, r_montazu, srednica, naciag, max(eps), min(eps), moment, wymagany, ustalenie,
                      smuklosc, 0.0, 0.0, punkty=punkty)


def _oceny(w, modul, dopuszczalne):
    uwagi = [informacja(T("Wynik pochodzi z modelu geometrycznego. Potwierdź go próbką z zestawu „do wywijania”."))]
    uwagi += _ocena_ustalenia(w)
    uwagi += _ocena_odksztalcen(w, dopuszczalne)
    if w.smuklosc > 0.25:
        uwagi.append(ostrzezenie(T("Przekrój ma {0}% promienia pierścienia. Powyżej 25% model jest niedokładny i potrzebna jest analiza nieliniowa "
                                   "albo próba.").format(liczba(w.smuklosc * 100, 0))))
    if w.granica_wyboczenia and w.naciag > w.granica_wyboczenia:
        uwagi.append(informacja(T("Pierścień ściśnięty o {0}% trzyma kształt tylko dzięki ściance otworu (bez podparcia wybocza się już przy "
                                  "{1}%). Otwór musi go obejmować na całym obwodzie.").format(liczba(w.naciag, 1), liczba(w.granica_wyboczenia, 1))))
    if modul:
        uwagi.append(informacja(T("Moment powrotny około {0} N·mm na każdy mm obwodu (E = {1} MPa z karty materiału).").format(
            liczba(modul * abs(w.moment_na_modul), 3), liczba(modul, 1))))
    return uwagi


def _ocena_ustalenia(w):
    if math.isinf(w.naciag_wymagany):
        return [ostrzezenie(T("Przekrój nie ma płaskiej podstawy, więc po wywinięciu nic go nie ustali."))]
    stale = T("Przy obrocie o 90° pierścień zawsze chce wrócić; trzyma go naciąg, rowek albo klej.")
    if w.kierunek == DO_OTWORU:
        return [informacja(stale + " " + T("W otworze ustala go docisk do ścianki."))] + _ocena_wspolczynnika(w)
    return [informacja(stale)] + _ocena_wspolczynnika(w)


def _ocena_wspolczynnika(w):
    zalecany = 2 * w.naciag_wymagany
    opis = T("Do ustalenia samym naciskiem podstawy potrzeba co najmniej {0}% (z zapasem {1}%)").format(
        liczba(w.naciag_wymagany, 1), liczba(zalecany, 1))
    if w.wspolczynnik_ustalenia >= 2:
        return [informacja(T("{0}; jest {1}%.").format(opis, liczba(w.naciag, 1)))]
    skutek = T("przekrój wróci do położenia z druku") if w.wspolczynnik_ustalenia < 1 else T("ustalenie nie ma zapasu")
    return [ostrzezenie(T("{0}, a jest {1}%: bez rowka {2}. Zwiększ naciąg, poszerz podstawę albo daj rowek.").format(
        opis, liczba(w.naciag, 1), skutek))]


def _ocena_odksztalcen(w, dopuszczalne):
    uwagi = []
    if dopuszczalne and max(w.odksztalcenie_maks, -w.odksztalcenie_min) > dopuszczalne:
        uwagi.append(ostrzezenie(T("Odkształcenie {0}% przekracza dopuszczalne dla materiału {1}%.").format(
            liczba(max(w.odksztalcenie_maks, -w.odksztalcenie_min), 0), liczba(dopuszczalne, 0))))
    if w.granica_falowania and w.sciskanie_warg > w.granica_falowania:
        uwagi.append(ostrzezenie(T("Ściskanie warg {0}% przekracza granicę falowania {1}%. Czubek może się pofalować – pogrub albo skróć wargę.").format(
            liczba(w.sciskanie_warg, 1), liczba(w.granica_falowania, 1))))
    return uwagi


def przekroj_po_wywinieciu(przekroj, kierunek):
    """Przekrój obrócony tak, jak leży po montażu: oś pozioma to promień."""
    m = przekroj.momenty()
    kat = -math.pi / 2 if kierunek == DO_WALKA else math.pi / 2
    return przekroj.przeksztalc(obrot(kat, (m.su, m.sv))).przeksztalc(przesuniecie(-m.su, -m.sv))


def najdluzsza_warga(w):
    """(grubość, długość, wysokość nasady) wargi albo None."""
    if not hasattr(w, "grubosc_wargi"):
        return None
    if hasattr(w, "uklad_warg"):
        return w.grubosc_wargi, dlugosc_wargi(w), w.grubosc_podstawy
    dlugosc = (w.wysokosc - w.grubosc_podstawy) / math.cos(math.radians(w.kat_wargi))
    return min(w.grubosc_wargi, w.grubosc_konca), dlugosc, w.grubosc_podstawy
