"""Biblioteka przekrojów uszczelek prowadzonych po okręgu lub konturze.

Każda funkcja przyjmuje wartości parametrów i zwraca `Przekroj` w układzie:
podstawa na v = 0, środek szerokości na u = 0, strona robocza u góry.
To także położenie do druku płaską stroną na stole.

Aby dodać rodzaj: napisz funkcję przekroju i dopisz wpis w `PRZEKROJE`.
"""

import math
from dataclasses import dataclass, field

from .kontur import (BladGeometrii, Kontur, Luk, Odcinek, Przekroj, Przeksztalcenie, Wymiar, elipsa, gruba_lamana,
                     luk_przez_punkty, okrag, przesuniecie, skalowanie, zaokraglona_lamana)
from .parametry import KAT, LICZBA, PROCENT, Parametr, tak_nie, wartosci, wybor

KIERUNKI_WARG = ("w prawo", "w lewo", "rozbieżne", "zbieżne", "naprzemienne")
KSZTALTY_KOMORY = ("kropla (bez podpór)", "zgodna ze ścianką", "okrągła")
UWAGA_PROMIEN = "Promień zaokrąglenia nie mieści się w przekroju – użyto największego możliwego."


@dataclass(frozen=True)
class RodzajPrzekroju:
    kod: str
    nazwa: str
    grupa: str
    opis: str
    parametry: tuple
    funkcja: object
    stale: dict = field(default_factory=dict)
    strona_robocza: str = "góra przekroju"
    bezstykowy: bool = False

    def buduj(self, podane=None):
        w = wartosci(self.parametry, podane)
        for nazwa, wartosc in self.stale.items():
            setattr(w, nazwa, wartosc)
        return self.funkcja(w)


# --- Elementy wspólne --------------------------------------------------------

def _wymiary_obrysu(przekroj, opis_b="B", opis_h="H"):
    u0, u1, v0, v1 = przekroj.zakres()
    return [Wymiar((u0, v0), (u1, v0), opis_b, "poziomy", -1),
            Wymiar((u0, v0), (u0, v1), opis_h, "pionowy", -1)]


def _z_wielokata(punkty, komory=(), wymiary=None, opisy=("B", "H")):
    obrys, zmniejszono = zaokraglona_lamana(punkty)
    p = Przekroj(obrys, list(komory), uwagi=[UWAGA_PROMIEN] if zmniejszono else [])
    p.wymiary = _wymiary_obrysu(p, *opisy) + list(wymiary or [])
    return p


def _dopasuj_do_gabarytu(buduj, szerokosc, wysokosc):
    """Koryguje wymiary osi tak, by gotowy kształt miał dokładnie zadany gabaryt.

    Zaokrąglenia i pochylenia przesuwają skrajne punkty, a wzór zamknięty
    byłby inny dla każdego kształtu. Kilka poprawek daje błąd poniżej 0,1 µm.
    """
    b, h = szerokosc, wysokosc
    for _ in range(12):
        u0, u1, v0, v1 = buduj(b, h).zakres()
        db, dh = szerokosc - (u1 - u0), wysokosc - (v1 - v0)
        if max(abs(db), abs(dh)) < 1e-4:
            break
        b, h = b + db, h + dh
    kontur = buduj(b, h)
    u0, u1, v0, _ = kontur.zakres()
    return kontur.przeksztalc(przesuniecie(-(u0 + u1) / 2, -v0))


def _kopula(b, v0, v1):
    """Półelipsa od (b/2, v0) do (−b/2, v0) o wierzchołku na v1."""
    return Luk((0.0, v0), (b / 2, 0.0), (0.0, v1 - v0), 0.0, math.pi)


# --- Przekroje pełne ---------------------------------------------------------

def _obly(szerokosc, wysokosc, splaszczenie):
    if splaszczenie <= 0:
        return elipsa((0.0, wysokosc / 2), szerokosc / 2, wysokosc / 2)
    if splaszczenie >= wysokosc / 2:
        raise BladGeometrii("Spłaszczenie spodu musi być mniejsze niż połowa wysokości przekroju.")
    kat = math.asin((wysokosc / 2 - splaszczenie) / (wysokosc / 2))
    luk = Luk((0.0, wysokosc / 2 - splaszczenie), (szerokosc / 2, 0.0), (0.0, wysokosc / 2), -kat, math.pi + kat)
    return Kontur([luk, Odcinek(luk.punkt(1), luk.punkt(0))])


def o_ring(w):
    p = Przekroj(_obly(w.srednica_przekroju, w.srednica_przekroju, w.splaszczenie))
    s = w.srednica_przekroju / 2
    p.wymiary = [Wymiar((-s, s - w.splaszczenie), (s, s - w.splaszczenie), "d₂", "poziomy", -1.6)]
    if w.splaszczenie > 0:
        p.wymiary += _wymiary_obrysu(p)[1:]
    return p


def eliptyczny(w):
    p = Przekroj(_obly(w.szerokosc, w.wysokosc, w.splaszczenie))
    p.wymiary = _wymiary_obrysu(p)
    return p


def _prostokat_punkty(b, h, r, v0=0.0):
    return [(-b / 2, v0, r), (b / 2, v0, r), (b / 2, v0 + h, r), (-b / 2, v0 + h, r)]


def kwadratowy(w):
    return _z_wielokata(_prostokat_punkty(w.bok, w.bok, w.promien), opisy=("a", "a"))


def prostokatny(w):
    return _z_wielokata(_prostokat_punkty(w.szerokosc, w.wysokosc, w.promien))


def _kontur_d(b, h, scianka):
    scianka = min(scianka, h * 0.9)
    prawa, lewa = (b / 2, scianka), (-b / 2, scianka)
    return Kontur([Odcinek((-b / 2, 0.0), (b / 2, 0.0)), Odcinek((b / 2, 0.0), prawa),
                   _kopula(b, scianka, h), Odcinek(lewa, (-b / 2, 0.0))])


def profil_d(w):
    p = Przekroj(_kontur_d(w.szerokosc, w.wysokosc, w.wysokosc_scianki))
    p.wymiary = _wymiary_obrysu(p)
    if w.wysokosc_scianki > 0:
        p.wymiary.append(Wymiar((w.szerokosc / 2, 0), (w.szerokosc / 2, w.wysokosc_scianki), "h₀", "pionowy", 1))
    return p


def profil_d_odwrocony(w):
    p = profil_d(w)
    odbite = p.przeksztalc(skalowanie(1, -1)).przeksztalc(przesuniecie(0, w.wysokosc))
    odbite.wymiary = _wymiary_obrysu(odbite)
    return odbite


def polokragly(w):
    p = Przekroj(_kontur_d(w.szerokosc, w.szerokosc / 2, 0.0))
    p.wymiary = _wymiary_obrysu(p)
    return p


def _wielokat_w_gabarycie(w, punkty):
    """Wielokąt o skośnych bokach: zaokrąglenie ostrego naroża skraca gabaryt,
    więc wierzchołki trzeba odsunąć tak, by B i H były dokładne."""
    zmniejszono = []

    def buduj(b, h):
        kontur, mniejsze = zaokraglona_lamana([(u, v, w.promien) for u, v in punkty(b, h)])
        zmniejszono.append(mniejsze)
        return kontur

    p = Przekroj(_dopasuj_do_gabarytu(buduj, w.szerokosc, w.wysokosc),
                 uwagi=[UWAGA_PROMIEN] if zmniejszono[-1] else [])
    p.wymiary = _wymiary_obrysu(p)
    return p


def trapezowy(w):
    t = min(w.szerokosc_gory, w.szerokosc)
    p = _wielokat_w_gabarycie(w, lambda b, h: [(-b / 2, 0), (b / 2, 0), (t / 2, h), (-t / 2, h)])
    p.wymiary.append(Wymiar((-t / 2, w.wysokosc), (t / 2, w.wysokosc), "B₁", "poziomy", 1))
    return p


def klinowy(w):
    k, b = min(w.wysokosc_mniejsza, w.wysokosc), w.szerokosc
    p = _wielokat_w_gabarycie(w, lambda b, h: [(-b / 2, 0), (b / 2, 0), (b / 2, k), (-b / 2, h)])
    p.wymiary.append(Wymiar((b / 2, 0), (b / 2, k), "h₁", "pionowy", 1))
    return p


def soczewkowy(w):
    b, h, k = w.szerokosc, w.wysokosc, min(w.grubosc_krawedzi, w.wysokosc * 0.9)
    v0, v1 = (h - k) / 2, (h + k) / 2
    dol = luk_przez_punkty((-b / 2, v0), (0.0, 0.0), (b / 2, v0))
    gora = luk_przez_punkty((b / 2, v1), (0.0, h), (-b / 2, v1))
    p = Przekroj(Kontur([dol, Odcinek((b / 2, v0), (b / 2, v1)), gora, Odcinek((-b / 2, v1), (-b / 2, v0))]))
    p.wymiary = _wymiary_obrysu(p) + [Wymiar((b / 2, v0), (b / 2, v1), "k", "pionowy", 1)]
    return p


def _luki_x_ringu(b, h, r, g):
    """Cztery płatki połączone łukami stycznymi.

    Promień łuku wklęsłego wynika z warunku styczności do obu płatków
    i przejścia przez dno przewężenia, więc nie jest osobnym parametrem.
    """
    segmenty = []
    pu, pv = b / 2 - r, h / 2 - r
    for obrot_cw, a, polowa in ((0, pu, h / 2), (1, pv, b / 2), (2, pu, h / 2), (3, pv, b / 2)):
        s = (a * a + g * g) / (2 * g)
        if s <= r * 1.02:
            raise BladGeometrii("Przewężenie X-ringu jest za głębokie dla tego promienia płatka.")
        srodek = (0.0, -(polowa - g + s - r))
        kat = math.atan2(a, (s - r) + r - g)
        luk = Luk(srodek, (s - r, 0.0), (0.0, s - r), math.pi / 2 + kat, math.pi / 2 - kat)
        segmenty.append(luk.przeksztalc(_obrot_cwiartki(obrot_cw)))
        segmenty.append(("platek", _punkt_cwiartki(obrot_cw, (a, -(polowa - r)))))
    return segmenty


def _obrot_cwiartki(n):
    c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[n]
    return Przeksztalcenie(c, -s, s, c)


def _punkt_cwiartki(n, p):
    return _obrot_cwiartki(n).punkt(p)


def x_ring(w):
    b, h, r, g = w.szerokosc, w.wysokosc, w.promien_platka, w.glebokosc_przewezenia
    if 2 * r >= min(b, h) or 2 * g >= min(b, h) - 1e-6:
        raise BladGeometrii("Płatki lub przewężenia X-ringu są za duże względem przekroju.")
    czesci = _luki_x_ringu(b, h, r, g)
    segmenty = []
    for i in range(0, len(czesci), 2):
        wklesly, platek, nastepny = czesci[i], czesci[i + 1][1], czesci[(i + 2) % len(czesci)]
        segmenty.append(wklesly)
        segmenty.append(_luk_platka(platek, r, wklesly.punkt(1), nastepny.punkt(0)))
    p = Przekroj(Kontur(segmenty).przeksztalc(przesuniecie(0, h / 2)))
    p.wymiary = _wymiary_obrysu(p) + [Wymiar((b / 2, h / 2), (b / 2 - g, h / 2), "g", "poziomy", 0.0)]
    return p


def _luk_platka(srodek, r, od, do):
    k0 = math.atan2(od[1] - srodek[1], od[0] - srodek[0])
    k1 = math.atan2(do[1] - srodek[1], do[0] - srodek[0])
    return Luk(srodek, (r, 0.0), (0.0, r), k0, k1 + 2 * math.pi * (k1 <= k0))


# --- Przekroje wargowe -------------------------------------------------------

def _katy_warg(kierunek, n, kat):
    if kierunek in ("w prawo", "w lewo"):
        return [kat if kierunek == "w prawo" else -kat] * n
    if kierunek == "naprzemienne":
        return [kat if i % 2 else -kat for i in range(n)]
    rozklad = [(-1 + 2 * i / (n - 1)) if n > 1 else 1 for i in range(n)]
    znak = 1 if kierunek == "rozbieżne" else -1
    return [znak * kat * x for x in rozklad]


def _osie_warg(w, katy):
    """Położenia środków warg u nasady; rozstaw 0 oznacza równy podział."""
    stopa = max(w.grubosc_wargi / math.cos(k) for k in katy)
    if len(katy) == 1:
        return [0.0]
    miejsce = w.szerokosc - 2 * w.margines - stopa
    rozstaw = w.rozstaw_warg or miejsce / (len(katy) - 1)
    if rozstaw * (len(katy) - 1) > w.szerokosc - stopa + 1e-6 or rozstaw < stopa:
        raise BladGeometrii("Wargi nie mieszczą się na podstawie. Zwiększ szerokość, zmniejsz grubość, "
                            "liczbę albo rozstaw warg.")
    return [(i - (len(katy) - 1) / 2) * rozstaw for i in range(len(katy))]


def _warga(os, kat, podstawa, czubek, nasada, koniec, przejscie):
    """Wierzchołki wargi od prawej strony nasady do lewej (kierunek obiegu)."""
    d, n = (math.sin(kat), math.cos(kat)), (math.cos(kat), -math.sin(kat))
    pol = nasada / (2 * math.cos(kat))
    s = (os + (czubek - koniec / 2 - podstawa) * math.tan(kat), czubek - koniec / 2)
    # 0,49 zamiast 0,5: zostaje krótki odcinek między łukami czubka,
    # którego potrzebuje Open CASCADE przy obrocie.
    r, k = koniec * 0.49, koniec / 2
    return [(os + pol, podstawa, przejscie), (s[0] + (d[0] + n[0]) * k, s[1] + (d[1] + n[1]) * k, r),
            (s[0] + (d[0] - n[0]) * k, s[1] + (d[1] - n[1]) * k, r), (os - pol, podstawa, przejscie)]


def wargowy(w):
    katy = [math.radians(k) for k in _katy_warg(w.kierunek_warg, w.liczba_warg, w.kat_wargi)]
    if w.wysokosc - w.grubosc_podstawy < w.grubosc_wargi:
        raise BladGeometrii("Wargi są krótsze niż ich grubość. Zwiększ wysokość albo zmniejsz podstawę.")
    osie, koniec = _osie_warg(w, katy), min(w.grubosc_konca, w.grubosc_wargi)
    b, zmniejszono = w.szerokosc, []

    def buduj(czubek):
        punkty = [(-b / 2, 0, w.promien_podstawy), (b / 2, 0, w.promien_podstawy), (b / 2, w.grubosc_podstawy, 0)]
        for os, kat in reversed(list(zip(osie, katy))):
            punkty += _warga(os, kat, w.grubosc_podstawy, czubek, w.grubosc_wargi, koniec, w.promien_przejscia)
        kontur, mniejsze = zaokraglona_lamana(punkty + [(-b / 2, w.grubosc_podstawy, 0)])
        zmniejszono.append(mniejsze)
        return kontur

    czubek = w.wysokosc
    for _ in range(6):
        czubek += w.wysokosc - buduj(czubek).zakres()[3]
    p = Przekroj(buduj(czubek), uwagi=[UWAGA_PROMIEN] if zmniejszono[-1] else [])
    p.wymiary = _wymiary_warg(w, osie, katy)
    return p


def _wymiary_warg(w, osie, katy):
    b, g, os, kat = w.szerokosc, w.grubosc_podstawy, osie[-1], katy[-1]
    c, s = math.cos(kat), math.sin(kat)
    m = ((w.wysokosc - g) * 0.45) / c
    srodek, pol = (os + m * s, g + m * c), w.grubosc_wargi / 2 * 0.92
    wynik = [Wymiar((-b / 2, 0), (b / 2, 0), "B", "poziomy", -1),
             Wymiar((-b / 2, 0), (-b / 2, w.wysokosc), "H", "pionowy", -1.6),
             Wymiar((b / 2, 0), (b / 2, g), "g", "pionowy", 1.2),
             Wymiar((srodek[0] - c * pol, srodek[1] + s * pol), (srodek[0] + c * pol, srodek[1] - s * pol),
                    "t", "wzdluz", 0, w.grubosc_wargi)]
    if len(osie) > 1:
        wynik.append(Wymiar((osie[0], g), (osie[1], g), "p", "poziomy", -1.9))
    return wynik


def profil_u(w):
    w.liczba_warg, w.kierunek_warg, w.margines, w.rozstaw_warg = 2, "rozbieżne", 0.0, 0.0
    return wargowy(w)


def _profil_lamany(w, os):
    zmniejszono = []

    def buduj(b, h):
        kontur, mniejsze = zaokraglona_lamana(gruba_lamana(os(b, h), w.grubosc_scianki, w.promien_przejscia))
        zmniejszono.append(mniejsze)
        return kontur

    p = Przekroj(_dopasuj_do_gabarytu(buduj, w.szerokosc, w.wysokosc),
                 uwagi=[UWAGA_PROMIEN] if zmniejszono[-1] else [])
    p.wymiary = _wymiary_obrysu(p)
    return p


def profil_v(w):
    # Mały promień zewnętrzny przy stopce zostawia płaskie dno o zadanej szerokości.
    f, r = w.szerokosc_stopki / 2, 0.2 * w.grubosc_scianki
    return _profil_lamany(w, lambda b, h: [(-b / 2, h), (-f, 0.0, r), (f, 0.0, r), (b / 2, h)])


def profil_w(w):
    f, r = w.szerokosc_stopki / 2, 0.2 * w.grubosc_scianki

    def os(b, h):
        srodek = h * w.wysokosc_srodka / 100
        return [(-b / 2, h), (-b / 4 - f, 0.0, r), (-b / 4 + f, 0.0, r), (0.0, srodek),
                (b / 4 - f, 0.0, r), (b / 4 + f, 0.0, r), (b / 2, h)]

    return _profil_lamany(w, os)


# --- Przekroje komorowe ------------------------------------------------------

def _kropla(srodek, r):
    """Koło z dachem 45°: górna część komory drukuje się bez podpór."""
    k = math.pi / 4
    luk = Luk(srodek, (r, 0.0), (0.0, r), math.pi - k, 2 * math.pi + k)
    szczyt = (srodek[0], srodek[1] + r * math.sqrt(2))
    return Kontur([luk, Odcinek(luk.punkt(1), szczyt), Odcinek(szczyt, luk.punkt(0))])


def _kropla_w_kole(srodek, r):
    """Największa kropla w kole: dno i szczyt dotykają koła o promieniu r."""
    rk = 2 * r / (1 + math.sqrt(2))
    return _kropla((srodek[0], srodek[1] - (r - rk)), rk)


def _komora_w_obrysie(w, b, h):
    """Największa komora wybranego kształtu z zachowaną grubością ścianek."""
    dol, bok = w.grubosc_dna, w.grubosc_scianki
    wolne_b, wolne_h = b - 2 * bok, h - dol - bok
    if min(wolne_b, wolne_h) <= 0.2:
        raise BladGeometrii("Ścianki są za grube – nie zostaje miejsce na komorę.")
    if w.ksztalt_komory == "zgodna ze ścianką" and w.obrys == "D":
        scianka = max(0.0, w.wysokosc_scianki - dol)
        return _kontur_d(wolne_b, wolne_h, scianka).przeksztalc(przesuniecie(0, dol))
    if w.ksztalt_komory == "zgodna ze ścianką":
        return zaokraglona_lamana(_prostokat_punkty(wolne_b, wolne_h, max(0.2, w.promien - bok), dol))[0]
    if w.ksztalt_komory == "okrągła":
        r = min(wolne_b, wolne_h) / 2
        return okrag((0.0, dol + r), r)
    r = min(wolne_b / 2, wolne_h / (1 + math.sqrt(2)))
    return _kropla((0.0, dol + r), r)


def komorowy(w):
    b, h = w.szerokosc, w.wysokosc
    komora = _komora_w_obrysie(w, b, h)
    if w.obrys == "D":
        p = Przekroj(_kontur_d(b, h, w.wysokosc_scianki), [komora])
        p.wymiary = _wymiary_obrysu(p)
    else:
        p = _z_wielokata(_prostokat_punkty(b, h, w.promien), [komora])
    dol = komora.zakres()[2]
    p.wymiary.append(Wymiar((0, 0), (0, dol), "s₀", "pionowy", 0))
    return p


def wielokomorowy(w):
    b, h, s, n = w.szerokosc, w.wysokosc, w.grubosc_scianki, w.liczba_komor
    szer = (b - 2 * s - (n - 1) * w.grubosc_zebra) / n
    wys = h - 2 * s
    if min(szer, wys) < 0.4:
        raise BladGeometrii("Komory są węższe niż 0,4 mm. Zmniejsz ich liczbę albo grubość ścianek.")
    komory = []
    for i in range(n):
        u = -b / 2 + s + szer / 2 + i * (szer + w.grubosc_zebra)
        komory.append(_komora_z_dachem(u, s, szer, wys, w.dach_komory))
    p = _z_wielokata(_prostokat_punkty(b, h, w.promien), komory)
    p.wymiary.append(Wymiar((b / 2 - s, h / 2), (b / 2, h / 2), "s", "poziomy", 0))
    return p


def _komora_z_dachem(u, v, b, h, dach):
    r = min(b, h) * 0.15
    if not dach:
        return zaokraglona_lamana([(u + x, y, r) for x, y, _ in _prostokat_punkty(b, h, 0, v)])[0]
    skos = min(b / 2, h * 0.7)
    return zaokraglona_lamana([(u - b / 2, v, r), (u + b / 2, v, r), (u + b / 2, v + h - skos, 0),
                               (u, v + h, 0), (u - b / 2, v + h - skos, 0)])[0]


# --- Przekroje o szczególnym zastosowaniu ------------------------------------

def z_przetloczeniami(w):
    """Płaska taśma z wypukłymi liniami; nacisk skupia się na liniach."""
    b, g, n, szer, wys = w.szerokosc, w.grubosc, w.liczba_linii, w.szerokosc_linii, w.wysokosc_linii
    podzial = b / n
    if szer > podzial:
        raise BladGeometrii("Wypukłe linie nie mieszczą się na szerokości taśmy.")
    osie = [(i - (n - 1) / 2) * podzial for i in range(n)]
    gora = _linie_wypukle(osie, szer, wys, g)
    boki = [Odcinek((-b / 2, 0.0), (b / 2, 0.0)), Odcinek((b / 2, 0.0), (b / 2, g))]
    kontur = Kontur(_polacz(boki + gora + [Odcinek((-b / 2, g), (-b / 2, 0.0))]))
    p = Przekroj(kontur)
    p.wymiary = _wymiary_obrysu(p) + [Wymiar((b / 2, 0), (b / 2, g), "g", "pionowy", 1)]
    return p


def _linie_wypukle(osie, szer, wys, v):
    return [Luk((u, v), (szer / 2, 0.0), (0.0, wys), 0.0, math.pi) for u in reversed(osie)]


def _polacz(segmenty):
    """Uzupełnia brakujące odcinki między kolejnymi krawędziami."""
    wynik = []
    for s in segmenty:
        if wynik and math.dist(wynik[-1].punkt(1), s.punkt(0)) > 1e-7:
            wynik.append(Odcinek(wynik[-1].punkt(1), s.punkt(0)))
        wynik.append(s)
    return wynik


def z_ogranicznikiem(w):
    """Garb roboczy między barkami, które przejmują docisk po zgnieceniu."""
    b, h, g, garb, bark = w.szerokosc, w.wysokosc, w.grubosc_podstawy, w.szerokosc_garbu, w.szerokosc_barku
    wys_barku = h * (1 - w.zgniot_graniczny / 100)
    if garb + 2 * bark > b - 0.4 or g >= wys_barku:
        raise BladGeometrii("Garb i barki nie mieszczą się w przekroju. Zwiększ szerokość albo zwęź barki.")
    if h - g < 0.3:
        raise BladGeometrii("Garb jest za niski względem podstawy.")
    x = b / 2 - bark
    segmenty = [Odcinek((-b / 2, 0.0), (b / 2, 0.0)), Odcinek((b / 2, 0.0), (b / 2, wys_barku)),
                Odcinek((b / 2, wys_barku), (x, wys_barku)), Odcinek((x, wys_barku), (x, g)),
                _kopula(garb, g, h), Odcinek((-x, g), (-x, wys_barku)),
                Odcinek((-x, wys_barku), (-b / 2, wys_barku)), Odcinek((-b / 2, wys_barku), (-b / 2, 0.0))]
    p = Przekroj(Kontur(_polacz(segmenty)))
    p.wymiary = _wymiary_obrysu(p) + [Wymiar((b / 2, 0), (b / 2, wys_barku), "hₒ", "pionowy", 1)]
    return p


def labiryntowy(w):
    """Bezstykowe zęby: drugą połowę tworzy generator rowka jako negatyw z luzem."""
    n, t, h, g = w.liczba_zebow, w.grubosc_zeba, w.wysokosc, w.grubosc_podstawy
    podzialka = 2 * (t + w.luz_labiryntu)
    b = podzialka * (n - 1) + t + 2 * w.margines
    punkty = [(-b / 2, 0, 0), (b / 2, 0, 0), (b / 2, g, 0)]
    for i in reversed(range(n)):
        u = (i - (n - 1) / 2) * podzialka
        punkty += [(u + t / 2, g, w.promien_przejscia), (u + t / 2, h, 0),
                   (u - t / 2, h, 0), (u - t / 2, g, w.promien_przejscia)]
    p = _z_wielokata(punkty + [(-b / 2, g, 0)])
    p.wymiary.append(Wymiar((-podzialka * (n - 1) / 2, h), (-podzialka * (n - 1) / 2 + podzialka, h), "p", "poziomy", 1))
    return p


def krawedziowy(w):
    """Profil zaciskany na krawędzi ścianki, z wewnętrznymi zadziorami."""
    g, l, s = w.grubosc_krawedzi_panelu, w.glebokosc_osadzenia, w.grubosc_scianki
    prawa = [(g / 2 + s, 0, s * 0.3), (g / 2 + s, l + s, s * 0.6)]
    zadziory = _zadziory(g / 2, l, w.liczba_zadziorow, w.dlugosc_zadzioru)
    wnetrze = [(-x, y, r) for x, y, r in zadziory] + [(-g / 2, l, 0.2), (g / 2, l, 0.2)]
    wnetrze += [(x, y, r) for x, y, r in reversed(zadziory)]
    punkty = [(-g / 2 - s, 0, s * 0.3), (-g / 2, 0, s * 0.3)] + wnetrze + [(g / 2, 0, s * 0.3)] + prawa
    punkty.append((-g / 2 - s, l + s, s * 0.6))
    if not w.srednica_garbu:
        p = _z_wielokata(punkty)
    else:
        p = _z_garbem_rurowym(punkty, l + s, w.srednica_garbu / 2, w.grubosc_garbu, g / 2 + s)
    p.wymiary.append(Wymiar((-g / 2, 0), (g / 2, 0), "g", "poziomy", -2))
    return p


def _zadziory(polowa, glebokosc, n, dlugosc):
    wynik = []
    for i in range(n):
        v = glebokosc * (i + 0.6) / (n + 0.4)
        wynik += [(polowa, v - dlugosc * 1.2, 0), (polowa - dlugosc, v, 0.1), (polowa, v + dlugosc * 0.4, 0)]
    return wynik


def _z_garbem_rurowym(punkty, v, r, scianka, polowa):
    """Dokłada na górze pustą rurkę – miękką część dociskaną pokrywą."""
    if r - scianka < 0.3:
        raise BladGeometrii("Ścianka garbu jest za gruba – komora w środku by zanikła.")
    e = min(r * 0.8, polowa * 0.85)
    srodek = (0.0, v + math.sqrt(r * r - e * e))
    kat = math.asin((srodek[1] - v) / r)
    bez_gory = [q for q in punkty if q[1] < v - 1e-6]
    prawa = [(polowa, v, 0.0), (e, v, 0.0)]
    lewa = [(-e, v, 0.0), (-polowa, v, 0.0)]
    baza, _ = zaokraglona_lamana(bez_gory + prawa + lewa)
    garb = Luk(srodek, (r, 0.0), (0.0, r), -kat, math.pi + kat)
    segmenty = [garb if _laczy(s, (e, v), (-e, v)) else s for s in baza.segmenty]
    p = Przekroj(Kontur(segmenty), [_kropla_w_kole(srodek, r - scianka)])
    p.wymiary = _wymiary_obrysu(p)
    return p


def _laczy(s, p, q):
    return math.dist(s.punkt(0), p) < 1e-6 and math.dist(s.punkt(1), q) < 1e-6


def wciskany(w):
    """Trzpień z zadziorami trzyma uszczelkę w rowku pokrywy zatrzaskowej."""
    a, l, b, h, z = w.szerokosc_trzpienia, w.glebokosc_trzpienia, w.szerokosc, w.wysokosc_glowki, w.zadzior
    if b <= a:
        raise BladGeometrii("Główka musi być szersza od trzpienia.")
    skos = min((b - a) / 2, l * 0.5)
    strona = [(a / 2, 0.0), *_zadziory_trzpienia(a / 2, l - skos, w.liczba_zadziorow, z)]
    strona += [(a / 2, l - skos), (b / 2, l - skos + (b - a) / 2)]
    v = strona[-1][1]
    boki = [Odcinek(p, q) for p, q in zip(strona, strona[1:])]
    lustro = [Odcinek((-s.b[0], s.b[1]), (-s.a[0], s.a[1])) for s in reversed(boki)]
    spod = Odcinek((-a / 2, 0.0), (a / 2, 0.0))
    p = Przekroj(Kontur(_polacz([spod, *boki, _kopula(b, v, v + h), *lustro])))
    p.wymiary = _wymiary_obrysu(p) + [Wymiar((b / 2, 0), (b / 2, v), "l", "pionowy", 1)]
    return p


def _zadziory_trzpienia(polowa, dostepne, n, z):
    """Zadziory z czubkiem 0,5 mm: ostry zniknąłby między warstwami."""
    if not n:
        return []
    podzialka, wysokosc = dostepne / n, z * 1.6 + 0.5
    if podzialka < wysokosc + 0.1:
        raise BladGeometrii("Zadziory nie mieszczą się na trzpieniu. Wydłuż trzpień albo zmniejsz ich liczbę.")
    wynik = []
    for i in range(n):
        v = podzialka * i + (podzialka - wysokosc) * 0.6
        wynik += [(polowa, v), (polowa + z, v + z * 1.2), (polowa + z, v + z * 1.2 + 0.5), (polowa, v + wysokosc)]
    return wynik


# --- Parametry ---------------------------------------------------------------

def _szer(domyslna, opis="Szerokość przekroju równolegle do podstawy."):
    return Parametr("szerokosc", "Szerokość przekroju", domyslna, opis, 0.4, 200, symbol="B")


def _wys(domyslna, opis="Wysokość przekroju bez zgniotu, od podstawy do strony roboczej."):
    return Parametr("wysokosc", "Wysokość przekroju", domyslna, opis, 0.4, 100, symbol="H")


def _prom(domyslna):
    return Parametr("promien", "Promień naroży", domyslna,
                    "Zaokrąglenie krawędzi przekroju. Za duża wartość jest zmniejszana do największej możliwej.",
                    0, 50, symbol="r")


_SPLASZCZENIE = Parametr("splaszczenie", "Spłaszczenie spodu", 0.0,
                         "Ścięcie dołu przekroju, żeby pierścień miał płaski styk ze stołem. Zmniejsza wysokość "
                         "o tę wartość. Zero daje pełny przekrój.", 0, 20, symbol="f", zaawansowany=True)

_WARGI = (
    Parametr("grubosc_podstawy", "Grubość podstawy", 1.6, "Grubość pełnej stopy, z której wyrastają wargi.", 0.4, 50, symbol="g"),
    Parametr("grubosc_wargi", "Grubość wargi u nasady", 1.2, "Grubość wargi przy podstawie. Druk wymaga zwykle co najmniej "
             "dwóch ścieżek dyszy.", 0.2, 20, symbol="t"),
    Parametr("grubosc_konca", "Grubość wargi na końcu", 0.9, "Grubość przy czubku. Cieńszy koniec lepiej układa się "
             "na powierzchni.", 0.2, 20, symbol="t₁", zaawansowany=True),
    Parametr("kat_wargi", "Pochylenie warg", 20.0, "Kąt odchylenia wargi od prostopadłej do podstawy. Warga pochylona "
             "w stronę ciśnienia jest przez nie dociskana.", 0, 55, KAT, symbol="α"),
    Parametr("promien_przejscia", "Promień przy nasadzie", 0.5, "Zaokrąglenie między wargą i podstawą. Zmniejsza "
             "spiętrzenie naprężeń i ryzyko oderwania wargi.", 0, 20, symbol="r₁", zaawansowany=True),
    Parametr("promien_podstawy", "Promień spodu podstawy", 0.0, "Zaokrąglenie dolnych krawędzi. Zostaw zero, jeśli "
             "uszczelka ma leżeć płasko na stole.", 0, 10, zaawansowany=True),
)
_KIERUNEK = wybor("kierunek_warg", "Kierunek warg", KIERUNKI_WARG, "W którą stronę pochylone są wargi patrząc na przekrój. "
                  "Rozbieżne działają w obie strony.")
_ROZSTAW = Parametr("rozstaw_warg", "Rozstaw warg", 0.0, "Odległość między osiami warg u nasady. Zero rozkłada je równo.",
                    0, 100, symbol="p", zaawansowany=True)
_MARGINES = Parametr("margines", "Margines podstawy", 0.8, "Odległość skrajnej wargi od krawędzi podstawy.", 0, 50, zaawansowany=True)

_KOMORA = (
    wybor("obrys", "Obrys zewnętrzny", ("D", "prostokąt"), "Kształt zewnętrzny profilu z komorą."),
    Parametr("grubosc_scianki", "Grubość ścianki", 1.2, "Grubość ścianki wokół komory. Decyduje o miękkości profilu.",
             0.2, 50, symbol="s"),
    Parametr("grubosc_dna", "Grubość dna", 1.2, "Grubość materiału między komorą a podstawą.", 0.2, 50, symbol="s₀"),
    wybor("ksztalt_komory", "Kształt komory", KSZTALTY_KOMORY, "Kropla ma dach 45° i zamyka się w druku bez podpór. "
          "Komora zgodna ze ścianką jest największa, ale wymaga mostkowania."),
    Parametr("wysokosc_scianki", "Wysokość prostej ścianki", 1.0, "Wysokość pionowych boków profilu D pod łukiem.", 0, 50,
             symbol="h₀", zaawansowany=True),
    _prom(0.8),
)

_STOPKA = Parametr("szerokosc_stopki", "Szerokość stopki", 1.2, "Płaskie dno zgięcia, którym profil stoi na stole.",
                   0.2, 20, symbol="f")
_SCIANKA_V = Parametr("grubosc_scianki", "Grubość ramion", 1.2, "Stała grubość ramion profilu.", 0.2, 20, symbol="t")
_PROMIEN_V = Parametr("promien_przejscia", "Promień zgięcia", 0.5, "Wewnętrzny promień w zgięciach.", 0, 20, zaawansowany=True)

PELNE, WARGOWE, KOMOROWE, SZCZEGOLNE = "Pełne", "Wargowe", "Komorowe", "O szczególnym zastosowaniu"

PRZEKROJE = (
    RodzajPrzekroju("o_ring", "O-ring", PELNE, "Przekrój kołowy. Uniwersalny, do rowka; na stole opiera się tylko linią.",
                    (Parametr("srednica_przekroju", "Średnica przekroju", 3.0, "Grubość sznura O-ringu.", 0.4, 60, symbol="d₂"),
                     _SPLASZCZENIE), o_ring),
    RodzajPrzekroju("eliptyczny", "O-ring eliptyczny", PELNE, "Elipsa: przy tej samej szerokości rowka większy zapas zgniotu.",
                    (_szer(3.0), _wys(4.0), _SPLASZCZENIE), eliptyczny),
    RodzajPrzekroju("kwadratowy", "Kwadratowy", PELNE, "Stabilny w rowku, nie skręca się. Wymaga większego docisku niż O-ring.",
                    (Parametr("bok", "Bok przekroju", 3.0, "Bok kwadratu.", 0.4, 60, symbol="a"), _prom(0.3)), kwadratowy),
    RodzajPrzekroju("prostokatny", "Prostokątny", PELNE, "Płaski pierścień lub taśma o dowolnych proporcjach.",
                    (_szer(5.0), _wys(2.5), _prom(0.3)), prostokatny),
    RodzajPrzekroju("profil_d", "Profil D", PELNE, "Płaska podstawa i zaokrąglona strona robocza. Drukuje się bez podpór.",
                    (_szer(4.0), _wys(4.0), Parametr("wysokosc_scianki", "Wysokość prostej ścianki", 1.0,
                     "Wysokość pionowych boków pod łukiem.", 0, 50, symbol="h₀")), profil_d),
    RodzajPrzekroju("profil_d_odwrocony", "Profil D odwrócony", PELNE, "Łuk od strony rowka, płaska strona robocza na całej "
                    "szerokości.", (_szer(4.0), _wys(4.0), Parametr("wysokosc_scianki", "Wysokość prostej ścianki", 1.0,
                    "Wysokość pionowych boków nad łukiem.", 0, 50, symbol="h₀")), profil_d_odwrocony),
    RodzajPrzekroju("polokragly", "Półokrągły", PELNE, "Półkole na płaskiej podstawie; wysokość wynosi połowę szerokości.",
                    (_szer(5.0),), polokragly),
    RodzajPrzekroju("x_ring", "X-ring (czterowargowy)", PELNE, "Cztery płatki: dwie linie uszczelnienia z każdej strony "
                    "i mniejsza skłonność do skręcania niż w O-ringu.",
                    (_szer(4.0), _wys(4.0),
                     Parametr("promien_platka", "Promień płatka", 0.8, "Promień czterech zaokrąglonych naroży.", 0.1, 20, symbol="r"),
                     Parametr("glebokosc_przewezenia", "Głębokość przewężenia", 0.45, "O ile środek boku cofa się względem płatków.",
                              0.05, 20, symbol="g")), x_ring),
    RodzajPrzekroju("trapezowy", "Trapezowy", PELNE, "Zwężony ku górze: rośnie nacisk, a bok nie zakleszcza się w rowku.",
                    (_szer(5.0), Parametr("szerokosc_gory", "Szerokość u góry", 3.0, "Szerokość strony roboczej.", 0.4, 200,
                     symbol="B₁"), _wys(3.0), _prom(0.3)), trapezowy),
    RodzajPrzekroju("soczewkowy", "Soczewkowy", PELNE, "Wypukły z obu stron. Kontakt zaczyna się linią na środku.",
                    (_szer(6.0), _wys(3.0), Parametr("grubosc_krawedzi", "Grubość krawędzi", 1.2,
                     "Wysokość ściętego brzegu soczewki. Ostry brzeg byłby niedrukowalny.", 0.2, 50, symbol="k")), soczewkowy),
    RodzajPrzekroju("klinowy", "Klinowy", PELNE, "Jedna strona wyższa: do powierzchni nierównoległych i dociskanych z boku.",
                    (_szer(5.0), _wys(4.0), Parametr("wysokosc_mniejsza", "Wysokość niższej strony", 2.0,
                     "Wysokość po prawej stronie przekroju.", 0.4, 100, symbol="h₁"), _prom(0.3)), klinowy),
    RodzajPrzekroju("wargowy_1", "Jednowargowy", WARGOWE, "Jedna podatna warga na mocnej podstawie.",
                    (_szer(4.0), _wys(5.0), *_WARGI, wybor("kierunek_warg", "Kierunek wargi", KIERUNKI_WARG[:2],
                     "W którą stronę pochylona jest warga patrząc na przekrój.")), wargowy,
                    {"liczba_warg": 1, "rozstaw_warg": 0.0, "margines": 0.0}, "czubek wargi"),
    RodzajPrzekroju("wargowy_2", "Dwuwargowy", WARGOWE, "Dwie wargi: podwójna linia uszczelnienia.",
                    (_szer(6.0), _wys(5.0), *_WARGI, _KIERUNEK, _ROZSTAW, _MARGINES), wargowy, {"liczba_warg": 2}, "czubki warg"),
    RodzajPrzekroju("wargowy_3", "Trójwargowy", WARGOWE, "Trzy wargi: środkowa uszczelnia, skrajne chronią przed brudem.",
                    (_szer(9.0), _wys(5.0), *_WARGI, _KIERUNEK, _ROZSTAW, _MARGINES), wargowy, {"liczba_warg": 3}, "czubki warg"),
    RodzajPrzekroju("wielowargowy", "Wielowargowy", WARGOWE, "Dowolna liczba warg o wspólnych wymiarach.",
                    (_szer(14.0), _wys(5.0), Parametr("liczba_warg", "Liczba warg", 5, "Ile warg umieścić na podstawie.", 1, 20,
                     LICZBA, symbol="n"), *_WARGI, _KIERUNEK, _ROZSTAW, _MARGINES), wargowy, {}, "czubki warg"),
    RodzajPrzekroju("profil_u", "Profil U", WARGOWE, "Dwa ramiona na brzegach podstawy; ciśnienie od strony otwarcia "
                    "rozchyla je na boki.", (_szer(6.0), _wys(5.0), *[p for p in _WARGI if p.nazwa != "kat_wargi"],
                    Parametr("kat_wargi", "Rozchylenie ramion", 8.0, "Kąt odchylenia ramion na zewnątrz.", 0, 45, KAT,
                             symbol="α")), profil_u, {}, "końce ramion"),
    RodzajPrzekroju("profil_v", "Profil V", WARGOWE, "Dwa ramiona zbiegające się w stopce. Można układać jeden na drugim.",
                    (_szer(8.0), _wys(5.0), _SCIANKA_V, _STOPKA, _PROMIEN_V), profil_v, {}, "końce ramion"),
    RodzajPrzekroju("profil_w", "Profil W", WARGOWE, "Dwa połączone V: trzy linie styku i duża podatność.",
                    (_szer(14.0), _wys(5.0), _SCIANKA_V, _STOPKA, _PROMIEN_V,
                     Parametr("wysokosc_srodka", "Wysokość środka", 85.0, "Wysokość środkowego grzbietu względem ramion.",
                              20, 100, PROCENT)), profil_w, {}, "końce ramion i grzbiet"),
    RodzajPrzekroju("komorowy", "Komorowy", KOMOROWE, "Jedna komora: duże ugięcie przy małym docisku.",
                    (_szer(6.0), _wys(6.0), *_KOMORA), komorowy),
    RodzajPrzekroju("wielokomorowy", "Wielokomorowy", KOMOROWE, "Kilka komór obok siebie, rozdzielonych żebrami.",
                    (_szer(12.0), _wys(5.0), Parametr("liczba_komor", "Liczba komór", 3, "Ile komór w przekroju.", 1, 12, LICZBA, symbol="n"),
                     Parametr("grubosc_scianki", "Grubość ścianki", 1.0, "Grubość ścianek zewnętrznych, dna i stropu.", 0.2, 20, symbol="s"),
                     Parametr("grubosc_zebra", "Grubość żebra", 0.9, "Grubość ścianek między komorami.", 0.2, 20, symbol="s₁"),
                     tak_nie("dach_komory", "Dach dwuspadowy", True, "Skośny strop komory drukuje się bez podpór."), _prom(0.6)), wielokomorowy),
    RodzajPrzekroju("z_przetloczeniami", "Taśma z wypukłymi liniami", SZCZEGOLNE, "Płaska uszczelka, której nacisk skupiają "
                    "wypukłe linie.",
                    (_szer(8.0), Parametr("grubosc", "Grubość taśmy", 1.6, "Grubość płaskiej części.", 0.4, 50, symbol="g"),
                     Parametr("liczba_linii", "Liczba linii", 2, "Ile wypukłych linii biegnie wzdłuż uszczelki.", 1, 10, LICZBA, symbol="n"),
                     Parametr("szerokosc_linii", "Szerokość linii", 1.8, "Szerokość wypukłej linii u podstawy.", 0.4, 50),
                     Parametr("wysokosc_linii", "Wysokość linii", 0.8, "Wysokość wypukłej linii ponad taśmę.", 0.1, 20)),
                    z_przetloczeniami, {}, "wypukłe linie"),
    RodzajPrzekroju("z_ogranicznikiem", "Z ogranicznikiem zgniotu", SZCZEGOLNE, "Po zgnieceniu garbu docisk przejmują barki, "
                    "więc nie da się przekręcić śrub.",
                    (_szer(9.0), _wys(4.0), Parametr("zgniot_graniczny", "Zgniot graniczny", 25.0,
                     "Zgniot garbu, przy którym pokrywa siada na barkach.", 5, 60, PROCENT, symbol="hₒ"),
                     Parametr("szerokosc_garbu", "Szerokość garbu", 3.0, "Szerokość części uszczelniającej.", 0.4, 100),
                     Parametr("szerokosc_barku", "Szerokość barku", 1.8, "Szerokość każdego z dwóch ograniczników.", 0.4, 50),
                     Parametr("grubosc_podstawy", "Grubość podstawy", 1.2, "Grubość dna między garbem i barkami.", 0.4, 50, symbol="g")),
                    z_ogranicznikiem, {}, "garb"),
    RodzajPrzekroju("krawedziowy", "Nakładka na krawędź", SZCZEGOLNE, "Zaciska się na krawędzi ścianki. Z garbem rurowym "
                    "uszczelnia pokrywę lub drzwiczki.",
                    (Parametr("grubosc_krawedzi_panelu", "Grubość ścianki obudowy", 2.0, "Grubość krawędzi, na którą wchodzi profil.",
                              0.4, 30, symbol="g"),
                     Parametr("glebokosc_osadzenia", "Głębokość osadzenia", 7.0, "Jak głęboko krawędź wchodzi w profil.", 1, 60, symbol="l"),
                     Parametr("grubosc_scianki", "Grubość ścianki profilu", 1.6, "Grubość ramion obejmujących krawędź.", 0.4, 20, symbol="s"),
                     Parametr("liczba_zadziorow", "Liczba zadziorów", 2, "Zadziory na każdym ramieniu.", 0, 8, LICZBA),
                     Parametr("dlugosc_zadzioru", "Długość zadzioru", 0.6, "O ile zadzior wystaje do szczeliny.", 0.1, 5),
                     Parametr("srednica_garbu", "Średnica garbu", 6.0, "Zewnętrzna średnica pustej rurki na górze. Zero ją usuwa.", 0, 60),
                     Parametr("grubosc_garbu", "Grubość ścianki garbu", 1.0, "Grubość ścianki pustej rurki.", 0.2, 10)),
                    krawedziowy, {}, "garb rurowy"),
    RodzajPrzekroju("wciskany", "Wciskany w rowek", SZCZEGOLNE, "Trzpień z zadziorami trzyma się rowka, np. w pokrywie "
                    "zatrzaskowej.",
                    (_szer(5.0, "Szerokość główki uszczelniającej."),
                     Parametr("wysokosc_glowki", "Wysokość główki", 2.5, "Wysokość zaokrąglonej główki.", 0.4, 60, symbol="H₁"),
                     Parametr("szerokosc_trzpienia", "Szerokość trzpienia", 2.0, "Szerokość trzpienia bez zadziorów.", 0.4, 60, symbol="a"),
                     Parametr("glebokosc_trzpienia", "Długość trzpienia", 4.5, "Długość trzpienia wchodzącego w rowek.", 1, 60, symbol="l"),
                     Parametr("liczba_zadziorow", "Liczba zadziorów", 2, "Zadziory po każdej stronie trzpienia.", 0, 8, LICZBA),
                     Parametr("zadzior", "Wysięg zadzioru", 0.4, "O ile zadzior wystaje z trzpienia.", 0.1, 5)),
                    wciskany, {}, "główka"),
    RodzajPrzekroju("labiryntowy", "Labiryntowy", SZCZEGOLNE, "Bezstykowe zęby przeciw pyłowi i zachlapaniu. Nie zatrzyma wody "
                    "pod ciśnieniem.",
                    (_wys(5.0, "Wysokość zębów z podstawą."), Parametr("grubosc_podstawy", "Grubość podstawy", 1.6,
                     "Grubość pierścienia pod zębami.", 0.4, 50, symbol="g"),
                     Parametr("liczba_zebow", "Liczba zębów", 3, "Ile zębów ma pierścień.", 1, 12, LICZBA, symbol="n"),
                     Parametr("grubosc_zeba", "Grubość zęba", 1.2, "Grubość pojedynczego zęba.", 0.4, 20, symbol="t"),
                     Parametr("luz_labiryntu", "Luz między zębami", 0.5, "Szczelina między zębami obu połówek.", 0.1, 10),
                     Parametr("promien_przejscia", "Promień przy nasadzie", 0.3, "Zaokrąglenie u nasady zębów.", 0, 10, zaawansowany=True),
                     Parametr("margines", "Margines podstawy", 0.8, "Szerokość podstawy poza skrajnymi zębami.", 0, 50, zaawansowany=True)),
                    labiryntowy, {}, "brak styku", True),
)

_WEDLUG_KODU = {r.kod: r for r in PRZEKROJE}
KOD_WLASNEGO = "wlasny"


def rodzaj(kod):
    if kod not in _WEDLUG_KODU:
        raise BladGeometrii(f"Nieznany rodzaj przekroju: {kod}.")
    return _WEDLUG_KODU[kod]
