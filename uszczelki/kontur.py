"""Geometria płaska przekroju: odcinki, łuki, pola, momenty i grubości.

Moduł nie używa FreeCAD. Dzięki temu podgląd na żywo, obliczenia i testy
korzystają z dokładnie tych samych danych, z których powstaje bryła.

Układ przekroju: oś u – szerokość (środek w zerze), oś v – wysokość
od podstawy (v = 0) do strony roboczej.
"""

import math
from dataclasses import dataclass, field

from .jezyk import T

DOKLADNOSC = 1e-7

# Węzły kwadratury Gaussa–Legendre'a (8 punktów). Całka po brzegu jest
# wtedy ścisła dla odcinków, a dla łuków ma błąd poniżej 1e-10.
_WEZLY = (0.1834346424956498, 0.5255324099163290, 0.7966664774136267, 0.9602898564975363)
_WAGI = (0.3626837833783620, 0.3137066458778873, 0.2223810344533745, 0.1012285362903763)


class BladGeometrii(ValueError):
    """Wymiary, z których nie da się zbudować poprawnej uszczelki."""


@dataclass(frozen=True)
class Odcinek:
    a: tuple
    b: tuple

    def punkt(self, t):
        return (self.a[0] + (self.b[0] - self.a[0]) * t, self.a[1] + (self.b[1] - self.a[1]) * t)

    def pochodna(self, t):
        return (self.b[0] - self.a[0], self.b[1] - self.a[1])

    def dlugosc(self):
        return math.dist(self.a, self.b)

    def przeksztalc(self, m):
        return Odcinek(m.punkt(self.a), m.punkt(self.b))

    def odwroc(self):
        return Odcinek(self.b, self.a)

    def liczba_probek(self):
        return 1


@dataclass(frozen=True)
class Luk:
    """Łuk okręgu lub elipsy: P(t) = środek + a·cos(k) + b·sin(k).

    Jedna klasa na okrąg i elipsę wystarcza, bo obrót, odbicie i skalowanie
    zamieniają tylko wektory półosi.
    """
    srodek: tuple
    a: tuple
    b: tuple
    k0: float
    k1: float

    def _kat(self, t):
        return self.k0 + (self.k1 - self.k0) * t

    def punkt(self, t):
        k = self._kat(t)
        c, s = math.cos(k), math.sin(k)
        return (self.srodek[0] + self.a[0] * c + self.b[0] * s, self.srodek[1] + self.a[1] * c + self.b[1] * s)

    def pochodna(self, t):
        k, dk = self._kat(t), self.k1 - self.k0
        c, s = math.cos(k), math.sin(k)
        return ((self.b[0] * c - self.a[0] * s) * dk, (self.b[1] * c - self.a[1] * s) * dk)

    def dlugosc(self):
        punkty = [self.punkt(i / 64) for i in range(65)]
        return sum(math.dist(p, q) for p, q in zip(punkty, punkty[1:]))

    def przeksztalc(self, m):
        return Luk(m.punkt(self.srodek), m.wektor(self.a), m.wektor(self.b), self.k0, self.k1)._do_osi_glownych()

    def _do_osi_glownych(self):
        """Po nierównym skalowaniu wektory przestają być prostopadłe,
        a Open CASCADE przyjmuje tylko prawdziwe półosie elipsy."""
        a, b = self.a, self.b
        iloczyn = a[0] * b[0] + a[1] * b[1]
        roznica = math.hypot(*a) ** 2 - math.hypot(*b) ** 2
        if abs(iloczyn) < 1e-12:
            return self
        tau = 0.5 * math.atan2(2 * iloczyn, roznica)
        c, s = math.cos(tau), math.sin(tau)
        nowe_a = (a[0] * c + b[0] * s, a[1] * c + b[1] * s)
        nowe_b = (b[0] * c - a[0] * s, b[1] * c - a[1] * s)
        return Luk(self.srodek, nowe_a, nowe_b, self.k0 - tau, self.k1 - tau)

    def odwroc(self):
        return Luk(self.srodek, self.a, self.b, self.k1, self.k0)

    def polosie(self):
        return math.hypot(*self.a), math.hypot(*self.b)

    def jest_okregiem(self):
        a, b = self.polosie()
        return abs(a - b) < 1e-9 * max(a, b, 1)

    def liczba_probek(self):
        return max(3, math.ceil(abs(self.k1 - self.k0) / math.radians(10)))


@dataclass(frozen=True)
class Przeksztalcenie:
    """Przekształcenie afiniczne płaszczyzny: p' = M·p + t."""
    m11: float = 1.0
    m12: float = 0.0
    m21: float = 0.0
    m22: float = 1.0
    t1: float = 0.0
    t2: float = 0.0

    def punkt(self, p):
        return (self.m11 * p[0] + self.m12 * p[1] + self.t1, self.m21 * p[0] + self.m22 * p[1] + self.t2)

    def wektor(self, w):
        return (self.m11 * w[0] + self.m12 * w[1], self.m21 * w[0] + self.m22 * w[1])


def przesuniecie(du, dv):
    return Przeksztalcenie(t1=du, t2=dv)


def obrot(kat, srodek=(0.0, 0.0)):
    c, s = math.cos(kat), math.sin(kat)
    return Przeksztalcenie(c, -s, s, c, srodek[0] - c * srodek[0] + s * srodek[1],
                           srodek[1] - s * srodek[0] - c * srodek[1])


def skalowanie(ku, kv):
    return Przeksztalcenie(m11=ku, m22=kv)


@dataclass(frozen=True)
class Momenty:
    """Wielkości całkowe przekroju względem jego środka ciężkości."""
    pole: float
    su: float
    sv: float
    iuu: float  # całka z (u − su)² po polu
    ivv: float  # całka z (v − sv)² po polu
    iuv: float


class Kontur:
    """Zamknięty kontur, zawsze obiegany przeciwnie do ruchu wskazówek zegara."""

    def __init__(self, segmenty):
        segmenty = [s for s in segmenty if s.dlugosc() > DOKLADNOSC]
        if len(segmenty) < 1:
            raise BladGeometrii(T("Kontur nie zawiera żadnej krawędzi."))
        _sprawdz_ciaglosc(segmenty)
        if _calki(segmenty)[0] < 0:
            segmenty = [s.odwroc() for s in reversed(segmenty)]
        self.segmenty = tuple(segmenty)

    def przeksztalc(self, m):
        return Kontur([s.przeksztalc(m) for s in self.segmenty])

    def dlugosc(self):
        return sum(s.dlugosc() for s in self.segmenty)

    def lamana(self, zageszczenie=1):
        """Wierzchołki łamanej; do rysunku łuki dzielimy gęściej niż do kontroli."""
        punkty = []
        for s in self.segmenty:
            n = s.liczba_probek() * (zageszczenie if isinstance(s, Luk) else 1)
            punkty.extend(s.punkt(i / n) for i in range(n))
        return punkty

    def zakres(self):
        """Zwraca (u_min, u_max, v_min, v_max) z uwzględnieniem wypukłości łuków."""
        punkty = [p for s in self.segmenty for p in _punkty_skrajne(s)]
        us, vs = [p[0] for p in punkty], [p[1] for p in punkty]
        return min(us), max(us), min(vs), max(vs)

    def momenty(self):
        return _momenty_z_calek(_calki(self.segmenty))


def _sprawdz_ciaglosc(segmenty):
    for s, nastepny in zip(segmenty, segmenty[1:] + segmenty[:1]):
        if math.dist(s.punkt(1), nastepny.punkt(0)) > 1e-5:
            raise BladGeometrii(T("Kontur przekroju nie jest zamknięty."))


def _punkty_skrajne(s):
    punkty = [s.punkt(0), s.punkt(1)]
    if isinstance(s, Odcinek):
        return punkty
    for os in (0, 1):
        k = math.atan2(s.b[os], s.a[os])
        for i in range(-3, 4):
            t = (k + i * math.pi - s.k0) / (s.k1 - s.k0)
            if 0 < t < 1:
                punkty.append(s.punkt(t))
    return punkty


def _calki(segmenty):
    """Twierdzenie Greena: pole, momenty statyczne i bezwładności z całki po brzegu."""
    suma = [0.0] * 6
    for s in segmenty:
        czesci = 1 if isinstance(s, Odcinek) else max(1, math.ceil(abs(s.k1 - s.k0) / (math.pi / 2)))
        for i in range(czesci):
            _dodaj_calke(suma, s, i / czesci, 1 / czesci)
    return suma


def _dodaj_calke(suma, s, t0, dt):
    for x, waga in zip(_WEZLY, _WAGI):
        for znak in (-1, 1):
            t = t0 + dt * (0.5 + 0.5 * znak * x)
            (u, v), (_, dv) = s.punkt(t), s.pochodna(t)
            w = 0.5 * waga * dt * dv
            for i, f in enumerate((u, u * u / 2, u * v, u ** 3 / 3, u * v * v, u * u * v / 2)):
                suma[i] += w * f


def _momenty_z_calek(c):
    pole = c[0]
    if pole < 1e-9:
        raise BladGeometrii(T("Przekrój ma zerowe pole."))
    su, sv = c[1] / pole, c[2] / pole
    return Momenty(pole, su, sv, c[3] - pole * su * su, c[4] - pole * sv * sv, c[5] - pole * su * sv)


@dataclass(frozen=True)
class Wymiar:
    """Linia wymiarowa na rysunku przekroju.

    `rodzaj`: poziomy, pionowy, wzdluz albo promien.
    `odsuniecie`: odległość linii od obiektu w jednostkach rysunku (znak = strona).
    """
    p: tuple
    q: tuple
    opis: str
    rodzaj: str = "poziomy"
    odsuniecie: float = 1.0
    wartosc: float = None  # gdy opis podaje parametr, a nie zmierzoną odległość


@dataclass
class Przekroj:
    """Kompletny przekrój: obrys, komory, wymiary do rysunku i uwagi z budowy."""
    obrys: Kontur
    komory: list = field(default_factory=list)
    wymiary: list = field(default_factory=list)
    uwagi: list = field(default_factory=list)
    docisk: tuple = None  # (punkt, kierunek) na rysunku; None: z góry, (): brak

    def przeksztalc(self, m):
        return Przekroj(self.obrys.przeksztalc(m), [k.przeksztalc(m) for k in self.komory], [], list(self.uwagi))

    def kontury(self):
        return [self.obrys, *self.komory]

    def zakres(self):
        return self.obrys.zakres()

    def wysokosc(self):
        z = self.zakres()
        return z[3] - z[2]

    def szerokosc(self):
        z = self.zakres()
        return z[1] - z[0]

    def momenty(self):
        """Momenty z odjęciem komór; sumujemy surowe całki, nie wyniki."""
        suma = _calki(self.obrys.segmenty)
        for komora in self.komory:
            suma = [a - b for a, b in zip(suma, _calki(komora.segmenty))]
        return _momenty_z_calek(suma)

    def pole(self):
        return self.momenty().pole

    def szerokosc_podstawy(self):
        """Szerokość płaskiego styku z v = 0; zero oznacza styk liniowy."""
        dol = self.zakres()[2]
        plaskie = [s for s in self.obrys.segmenty if isinstance(s, Odcinek)
                   and abs(s.a[1] - dol) < 1e-6 and abs(s.b[1] - dol) < 1e-6]
        return sum(s.dlugosc() for s in plaskie)


# --- Budowanie konturów -----------------------------------------------------

def okrag(srodek, promien):
    return elipsa(srodek, promien, promien)


def elipsa(srodek, pu, pv):
    # Dwie połówki zamiast pełnego obrotu: obrót bryły dostaje wtedy
    # dwie ściany i nie powstaje osobliwy szew na krawędzi roboczej.
    return Kontur([Luk(srodek, (pu, 0.0), (0.0, pv), 0.0, math.pi),
                   Luk(srodek, (pu, 0.0), (0.0, pv), math.pi, 2 * math.pi)])


def luk_przez_punkty(p, posredni, q):
    """Łuk okręgu przez trzy punkty; dla punktów na prostej zwraca odcinek."""
    ax, ay = posredni[0] - p[0], posredni[1] - p[1]
    bx, by = q[0] - p[0], q[1] - p[1]
    d = 2 * (ax * by - ay * bx)
    if abs(d) < 1e-9 * max(1.0, math.hypot(bx, by)):
        return Odcinek(p, q)
    a2, b2 = ax * ax + ay * ay, bx * bx + by * by
    srodek = (p[0] + (by * a2 - ay * b2) / d, p[1] + (ax * b2 - bx * a2) / d)
    r = math.dist(srodek, p)
    k0, k1 = (math.atan2(x[1] - srodek[1], x[0] - srodek[0]) for x in (p, q))
    if d > 0:
        k1 += 2 * math.pi * (k1 <= k0)
    else:
        k1 -= 2 * math.pi * (k1 >= k0)
    return Luk(srodek, (r, 0.0), (0.0, r), k0, k1)


def zaokraglona_lamana(punkty):
    """Wielokąt z promieniami w narożach: lista (u, v, promień).

    Zbyt duże promienie są zmniejszane do największych, które się mieszczą –
    program ma wtedy dalej pracować zamiast zatrzymywać się na drobiazgu.
    Zwraca (kontur, czy_zmniejszono).
    """
    punkty = _bez_powtorzen(punkty)
    n = len(punkty)
    if n < 3:
        raise BladGeometrii(T("Za mało wierzchołków przekroju."))
    styczne = [_dlugosc_stycznej(punkty[i - 1], punkty[i], punkty[(i + 1) % n]) for i in range(n)]
    skale = _skale_promieni(punkty, styczne)
    segmenty = []
    for i in range(n):
        naroze = _naroze(punkty[i - 1], punkty[i], punkty[(i + 1) % n], punkty[i][2] * skale[i])
        if segmenty:
            segmenty.append(Odcinek(segmenty[-1].punkt(1), naroze[0]))
        segmenty.extend(naroze[2])
        if not naroze[2]:
            segmenty.append(Odcinek(naroze[0], naroze[1]))
    segmenty.append(Odcinek(segmenty[-1].punkt(1), segmenty[0].punkt(0)))
    return Kontur(segmenty), min(skale) < 1 - 1e-6


def _bez_powtorzen(punkty):
    wynik = []
    for p in punkty:
        if not wynik or math.dist(p[:2], wynik[-1][:2]) > 1e-6:
            wynik.append(p)
    if len(wynik) > 1 and math.dist(wynik[0][:2], wynik[-1][:2]) <= 1e-6:
        wynik.pop()
    return wynik


def _kat_naroza(p, w, q):
    """Kąt zewnętrzny (zmiana kierunku) w wierzchołku w."""
    k1 = math.atan2(w[1] - p[1], w[0] - p[0])
    k2 = math.atan2(q[1] - w[1], q[0] - w[0])
    return (k2 - k1 + math.pi) % (2 * math.pi) - math.pi


def _dlugosc_stycznej(p, w, q):
    return w[2] * abs(math.tan(_kat_naroza(p, w, q) / 2)) if w[2] > 0 else 0.0


def _skale_promieni(punkty, styczne):
    n = len(punkty)
    skale = [1.0] * n
    for i in range(n):
        j = (i + 1) % n
        suma = styczne[i] + styczne[j]
        bok = math.dist(punkty[i][:2], punkty[j][:2])
        if suma > bok:
            # Mały zapas zostawia krótki odcinek między łukami; bez niego
            # Open CASCADE dostaje krawędzie zerowej długości.
            skala = bok / suma * 0.999
            skale[i], skale[j] = min(skale[i], skala), min(skale[j], skala)
    return skale


def _naroze(p, w, q, promien):
    """Zwraca (początek, koniec, [łuk]) zaokrąglenia naroża w."""
    kat = _kat_naroza(p, w, q)
    if promien < 1e-6 or abs(kat) < 1e-6:
        return w[:2], w[:2], []
    t = promien * math.tan(abs(kat) / 2)
    d1 = _jednostkowy(w, p)
    d2 = _jednostkowy(w, q)
    a = (w[0] + d1[0] * t, w[1] + d1[1] * t)
    b = (w[0] + d2[0] * t, w[1] + d2[1] * t)
    dwusieczna = _jednostkowy((0, 0), (d1[0] + d2[0], d1[1] + d2[1]))
    do_srodka = promien / math.cos(kat / 2)
    srodek = (w[0] + dwusieczna[0] * do_srodka, w[1] + dwusieczna[1] * do_srodka)
    k0 = math.atan2(a[1] - srodek[1], a[0] - srodek[0])
    return a, b, [Luk(srodek, (promien, 0.0), (0.0, promien), k0, k0 + kat)]


def _jednostkowy(p, q):
    d = math.dist(p[:2], q[:2])
    return ((q[0] - p[0]) / d, (q[1] - p[1]) / d)


def gruba_lamana(os, grubosc, promien=0.0, promien_konca=None):
    """Pas stałej grubości wzdłuż łamanej – podstawa profili V, W i mieszków.

    Punkt osi może mieć trzecią współrzędną: własny promień zewnętrzny.
    """
    lewa, prawa = [], []
    for i, p in enumerate(os):
        normalna, wydluzenie, kat = _normalna_lamanej(os, i)
        d = grubosc / 2 * wydluzenie
        # Po zewnętrznej stronie zgięcia promień jest większy o grubość,
        # inaczej ścianka w narożu byłaby cieńsza lub grubsza od zadanej.
        r_zew, r_wew = (p[2] if len(p) > 2 else promien + grubosc), promien
        lewa.append((p[0] + normalna[0] * d, p[1] + normalna[1] * d, r_wew if kat > 0 else r_zew))
        prawa.append((p[0] - normalna[0] * d, p[1] - normalna[1] * d, r_zew if kat > 0 else r_wew))
    r_konca = grubosc * 0.45 if promien_konca is None else promien_konca
    for strona in (lewa, prawa):
        strona[0] = (*strona[0][:2], r_konca)
        strona[-1] = (*strona[-1][:2], r_konca)
    return prawa + lewa[::-1]


def _normalna_lamanej(os, i):
    if i == 0 or i == len(os) - 1:
        p, q = (os[0], os[1]) if i == 0 else (os[-2], os[-1])
        k = _jednostkowy(p, q)
        return (-k[1], k[0]), 1.0, 0.0
    k1, k2 = _jednostkowy(os[i - 1], os[i]), _jednostkowy(os[i], os[i + 1])
    kat = _kat_naroza(os[i - 1], os[i], os[i + 1])
    s = _jednostkowy((0, 0), (k1[0] + k2[0], k1[1] + k2[1]))
    return (-s[1], s[0]), 1 / math.cos(kat / 2), kat


# --- Kontrola geometrii -----------------------------------------------------

def samoprzeciecie(przekroj):
    """Zwraca punkt przecięcia brzegów albo None."""
    krawedzie = []
    for nr, kontur in enumerate(przekroj.kontury()):
        p = kontur.lamana()
        krawedzie.extend((p[i], p[(i + 1) % len(p)], nr, i, len(p)) for i in range(len(p)))
    krawedzie.sort(key=lambda k: min(k[0][0], k[1][0]))
    for i, (a, b, nr1, i1, n1) in enumerate(krawedzie):
        prawy = max(a[0], b[0])
        for c, d, nr2, i2, _ in krawedzie[i + 1:]:
            if min(c[0], d[0]) > prawy:
                break
            if nr1 == nr2 and (abs(i1 - i2) in (0, 1, n1 - 1)):
                continue
            if _przecinaja_sie(a, b, c, d):
                return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    return None


def _przecinaja_sie(a, b, c, d):
    def strona(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    s1, s2, s3, s4 = strona(a, b, c), strona(a, b, d), strona(c, d, a), strona(c, d, b)
    e = 1e-10
    return s1 * s2 < -e * e and s3 * s4 < -e * e


def punkt_wewnatrz(p, kontur):
    wewnatrz = False
    punkty = kontur.lamana()
    for (x1, y1), (x2, y2) in zip(punkty, punkty[1:] + punkty[:1]):
        if (y1 > p[1]) != (y2 > p[1]) and p[0] < (x2 - x1) * (p[1] - y1) / (y2 - y1) + x1:
            wewnatrz = not wewnatrz
    return wewnatrz


@dataclass(frozen=True)
class Grubosc:
    wartosc: float
    punkt: tuple
    naprzeciw: tuple
    kierunek: tuple

    def przewaznie_pozioma(self):
        """Grubość mierzona wzdłuż stołu zależy od szerokości ścieżki,
        a mierzona w pionie – od wysokości warstwy."""
        return abs(self.kierunek[0]) >= abs(self.kierunek[1])

    def w_druku(self):
        """Program tnący mierzy pochyłą ściankę poziomo w warstwie, a nie
        prostopadle, więc widzi ją grubszą."""
        return self.wartosc / max(abs(k) for k in self.kierunek)


def najmniejsza_grubosc(przekroj):
    """Najcieńsze miejsce przekroju mierzone prostopadle do brzegu.

    Promień z brzegu liczymy tylko wtedy, gdy trafia w ścianę zwróconą
    przeciwnie. Bez tego każde ostre naroże dawałoby fałszywe zero.
    """
    probki = [p for nr, k in enumerate(przekroj.kontury()) for p in _probki_brzegu(k, nr > 0)]
    sciany = _sciany(przekroj)
    najlepsza = _najmniejszy_odstep_konturow(przekroj)
    for p, n in probki:
        for a, b, m in sciany:
            if n[0] * m[0] + n[1] * m[1] > -0.8:
                continue
            t = _trafienie(p, (-n[0], -n[1]), a, b)
            if t and (najlepsza is None or t < najlepsza.wartosc - 1e-9):
                najlepsza = Grubosc(t, p, (p[0] - n[0] * t, p[1] - n[1] * t), (-n[0], -n[1]))
    return najlepsza


def _najmniejszy_odstep_konturow(przekroj):
    """Odległość komór od obrysu i od siebie. Liczona osobno, bo ostry szczyt
    komory leży między promieniami z próbek i umknąłby pomiarowi."""
    lamane = [k.lamana() for k in przekroj.kontury()]
    najlepsza = None
    for i, a in enumerate(lamane):
        for j, b in enumerate(lamane):
            if i == j:
                continue
            for p in a:
                for c, d in zip(b, b[1:] + b[:1]):
                    q = _najblizszy_na_odcinku(p, c, d)
                    t = math.dist(p, q)
                    if t > 1e-9 and (najlepsza is None or t < najlepsza.wartosc):
                        najlepsza = Grubosc(t, p, q, ((q[0] - p[0]) / t, (q[1] - p[1]) / t))
    return najlepsza


def _najblizszy_na_odcinku(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    d2 = dx * dx + dy * dy
    t = min(1.0, max(0.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / d2)) if d2 > 0 else 0.0
    return (a[0] + t * dx, a[1] + t * dy)


def _probki_brzegu(kontur, komora):
    znak = -1 if komora else 1
    for s in kontur.segmenty:
        n = max(3, s.liczba_probek()) if isinstance(s, Luk) else max(3, min(12, int(s.dlugosc() / 0.4)))
        for i in range(n):
            t = (i + 0.5) / n
            yield s.punkt(t), _normalna_zewnetrzna(s.pochodna(t), znak)


def _normalna_zewnetrzna(d, znak):
    dl = math.hypot(*d)
    return (znak * d[1] / dl, -znak * d[0] / dl)


def _sciany(przekroj):
    wynik = []
    for nr, kontur in enumerate(przekroj.kontury()):
        p = kontur.lamana()
        for a, b in zip(p, p[1:] + p[:1]):
            if math.dist(a, b) > 1e-9:
                wynik.append((a, b, _normalna_zewnetrzna((b[0] - a[0], b[1] - a[1]), -1 if nr else 1)))
    return wynik


def _trafienie(p, k, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    mian = k[0] * dy - k[1] * dx
    if abs(mian) < 1e-12:
        return None
    wx, wy = a[0] - p[0], a[1] - p[1]
    t = (wx * dy - wy * dx) / mian
    s = (wx * k[1] - wy * k[0]) / mian
    return t if t > 1e-6 and -1e-9 <= s <= 1 + 1e-9 else None
