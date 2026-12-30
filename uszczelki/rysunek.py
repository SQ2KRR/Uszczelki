"""Rysunki SVG: przekrój, zabudowa, położenie na stole i wywijanie.

Ten sam rysunek widać w panelu, w eksporcie SVG i w dokumentacji PDF,
więc wymiary na papierze nigdy nie różnią się od tych na ekranie.
"""

import math
from xml.sax.saxutils import escape

from . import obliczenia as obl
from . import technologia as tech
from . import wywijanie as wyw
from .jezyk import T
from .kontur import Odcinek, Wymiar, przesuniecie
from .projekt import DO_DRUKU, DO_WYWINIECIA, W_ZABUDOWIE
from .uklad import DO_SRODKA, PIONOWE, ustaw_przekroj
from .uwagi import liczba
from .warga_osiowa import ROZCHYLONE

JASNY = {"tlo": "#FFFFFF", "material": "#CFE3EA", "linia": "#16191E", "czesc": "#E4E7EB", "linia_czesci": "#5F6874", "wymiar": "#4B535E",
         "tekst": "#16191E", "akcent": "#0B6E8F", "uwaga": "#BE1E2D", "warstwa": "#9FC3CF", "naklad": "#F2A900"}
CIEMNY = {"tlo": "#121418", "material": "#21505F", "linia": "#E9ECF0", "czesc": "#23272D", "linia_czesci": "#959EAA", "wymiar": "#B3BAC4",
          "tekst": "#E9ECF0", "akcent": "#4DB8DB", "uwaga": "#FF6B6B", "warstwa": "#3B7386", "naklad": "#F2B53C"}
PISMO = "IBM Plex Sans, Segoe UI, DejaVu Sans, sans-serif"
ODSTEP_WYMIARU = 20.0  # px na jednostkę odsunięcia


class Plotno:
    """Zbiera kształty we współrzędnych modelu i skaluje je do ramki."""

    def __init__(self, szerokosc=460, wysokosc=300, kolory=JASNY, marginesy=(52, 34, 40, 46)):
        self.szer, self.wys, self.k = szerokosc, wysokosc, kolory
        self.lewy, self.gorny, self.prawy, self.dolny = marginesy
        self.punkty, self.polecenia, self.napisy = [], [], []

    def ksztalt(self, punkty_konturow, wypelnienie="none", linia=None, grubosc=1.4, krycie=1.0, przerywana=False, liczony=True):
        if liczony:
            self.punkty += [p for k in punkty_konturow for p in k]
        self.polecenia.append(("ksztalt", punkty_konturow, wypelnienie, linia or "none", grubosc, krycie, przerywana))

    def przekroj(self, przekroj, wypelnienie, linia, grubosc=1.8, krycie=1.0):
        self.ksztalt([k.lamana(4) for k in przekroj.kontury()], wypelnienie, linia, grubosc, krycie)

    def odcinek(self, p, q, kolor, grubosc=1.2, przerywana=False, liczony=True):
        if liczony:
            self.punkty += [p, q]
        self.polecenia.append(("odcinek", p, q, kolor, grubosc, przerywana))

    def strzalka(self, p, kierunek, kolor, dlugosc=26, opis=""):
        """Strzałka o stałej długości na ekranie; grot w punkcie p."""
        self.polecenia.append(("strzalka", p, kierunek, kolor, dlugosc, opis))

    def wymiar(self, wymiar, tekst):
        self.polecenia.append(("wymiar", wymiar, tekst))

    def napis(self, p, tekst, kolor):
        """Napis przy punkcie modelu, trochę w prawo i do góry."""
        self.polecenia.append(("napis", p, tekst, kolor))

    def podpis(self, tekst, y=None, kolor=None, x=None, wyrownanie="start", rozmiar=11, waga=400):
        self.napisy.append((self.lewy if x is None else x, self.wys - 10 if y is None else y, tekst, kolor or self.k["tekst"],
                            wyrownanie, rozmiar, waga))

    def svg(self):
        self._dopasuj()
        srodek = "".join(getattr(self, "_" + p[0])(*p[1:]) for p in self.polecenia)
        napisy = "".join(_tekst(x, y, t, k, w, r, g) for x, y, t, k, w, r, g in self.napisy)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.szer}" height="{self.wys}" viewBox="0 0 {self.szer} {self.wys}">'
                f'<rect width="{self.szer}" height="{self.wys}" fill="{self.k["tlo"]}"/>{srodek}{napisy}</svg>')

    def _dopasuj(self):
        us, vs = [p[0] for p in self.punkty] or [0, 1], [p[1] for p in self.punkty] or [0, 1]
        du, dv = max(max(us) - min(us), 1e-6), max(max(vs) - min(vs), 1e-6)
        pole_x, pole_y = self.szer - self.lewy - self.prawy, self.wys - self.gorny - self.dolny
        self.skala = min(pole_x / du, pole_y / dv)
        self.x0 = self.lewy + (pole_x - du * self.skala) / 2 - min(us) * self.skala
        self.y0 = self.gorny + (pole_y + dv * self.skala) / 2 + min(vs) * self.skala

    def px(self, p):
        return self.x0 + p[0] * self.skala, self.y0 - p[1] * self.skala

    def _ksztalt(self, kontury, wypelnienie, linia, grubosc, krycie, przerywana):
        sciezka = " ".join("M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in map(self.px, k)) + " Z" for k in kontury)
        kreski = ' stroke-dasharray="5,4"' if przerywana else ""
        return (f'<path d="{sciezka}" fill="{wypelnienie}" fill-rule="evenodd" fill-opacity="{krycie}" stroke="{linia}" '
                f'stroke-width="{grubosc}" stroke-linejoin="round"{kreski}/>')

    def _odcinek(self, p, q, kolor, grubosc, przerywana):
        return _linia(self.px(p), self.px(q), kolor, grubosc, przerywana)

    def _napis(self, p, tekst, kolor):
        x, y = self.px(p)
        return _tekst(x + 7, y - 7, tekst, kolor, "start", 12, 600)

    def _strzalka(self, p, kierunek, kolor, dlugosc, opis):
        x, y = self.px(p)
        dx, dy = kierunek[0], -kierunek[1]
        ogon = (x - dx * dlugosc, y - dy * dlugosc)
        napis = _tekst(ogon[0] - dx * 4 + (6 if dx == 0 else 0), ogon[1] - dy * 4 + 4, opis, kolor, "start" if dx <= 0 else "end", 11, 400) if opis else ""
        return _linia(ogon, (x, y), kolor, 1.8) + _grot((x, y), (dx, dy), kolor, 7) + napis

    def _wymiar(self, w, tekst):
        p, q, kolor = self.px(w.p), self.px(w.q), self.k["wymiar"]
        o = w.odsuniecie * ODSTEP_WYMIARU
        if w.rodzaj == "poziomy":
            y = (max(p[1], q[1]) - o) if o < 0 else (min(p[1], q[1]) - o)
            return self._linia_wymiarowa((p[0], y), (q[0], y), p, q, tekst, kolor)
        if w.rodzaj == "pionowy":
            x = (min(p[0], q[0]) + o) if o < 0 else (max(p[0], q[0]) + o)
            return self._linia_wymiarowa((x, p[1]), (x, q[1]), p, q, tekst, kolor)
        return self._linia_wymiarowa(p, q, p, q, tekst, kolor)

    def _linia_wymiarowa(self, a, b, p, q, tekst, kolor):
        pomocnicze = "".join(_linia(s, k, kolor, 0.6) for s, k in ((p, a), (q, b)) if math.dist(s, k) > 1)
        d = math.dist(a, b) or 1
        u = ((b[0] - a[0]) / d, (b[1] - a[1]) / d)
        groty = _grot(a, (-u[0], -u[1]), kolor, 5) + _grot(b, u, kolor, 5)
        # Na krótkim wymiarze napis przykryłby groty, więc idzie za linię.
        s = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if abs(u[1]) > 0.7:
            # Napis stoi po stronie dalszej od przekroju, inaczej wchodzi na materiał.
            na_prawo = a[0] >= max(p[0], q[0]) and a[0] > min(p[0], q[0])
            napis = _tekst(s[0] + (5 if na_prawo else -5), s[1] + 4, tekst, self.k["tekst"], "start" if na_prawo else "end", 11, 500)
        else:
            napis = _tekst(s[0], s[1] - 4, tekst, self.k["tekst"], "middle", 11, 500) if d > 8 * len(tekst) * 0.7 else _tekst(max(a[0], b[0]) + 7, s[1] + 4, tekst, self.k["tekst"], "start", 11, 500)
        return pomocnicze + _linia(a, b, kolor, 0.9) + groty + napis


def _linia(p, q, kolor, grubosc, przerywana=False):
    kreski = ' stroke-dasharray="5,4"' if przerywana else ""
    return (f'<line x1="{p[0]:.2f}" y1="{p[1]:.2f}" x2="{q[0]:.2f}" y2="{q[1]:.2f}" stroke="{kolor}" '
            f'stroke-width="{grubosc}"{kreski}/>')


def _grot(p, kierunek, kolor, r):
    dx, dy = kierunek
    b = (p[0] - dx * r, p[1] - dy * r)
    return (f'<path d="M{p[0]:.2f},{p[1]:.2f} L{b[0] - dy * r * 0.35:.2f},{b[1] + dx * r * 0.35:.2f} '
            f'L{b[0] + dy * r * 0.35:.2f},{b[1] - dx * r * 0.35:.2f} Z" fill="{kolor}"/>')


def _tekst(x, y, tekst, kolor, wyrownanie, rozmiar, waga):
    return (f'<text x="{x:.1f}" y="{y:.1f}" fill="{kolor}" font-family="{PISMO}" font-size="{rozmiar}" font-weight="{waga}" '
            f'text-anchor="{wyrownanie}">{escape(tekst)}</text>')


def _dlugosc_wymiaru(w):
    if w.rodzaj == "poziomy":
        return abs(w.p[0] - w.q[0])
    return abs(w.p[1] - w.q[1]) if w.rodzaj == "pionowy" else math.dist(w.p, w.q)


# --- Rysunki -------------------------------------------------------------------

def przekroj(p, kolory=JASNY, szerokosc=460, wysokosc=300, podpis="", bezstykowy=False):
    """Zwymiarowany przekrój z zaznaczoną podstawą i stroną roboczą."""
    r = Plotno(szerokosc, wysokosc, kolory)
    r.przekroj(p, kolory["material"], kolory["linia"])
    u0, u1, v0, v1 = p.zakres()
    zapas = (u1 - u0) * 0.12
    r.odcinek((u0 - zapas, v0), (u1 + zapas, v0), kolory["linia_czesci"], 1.0, True)
    docisk = ((_miejsce_docisku(p), v1), (0, -1)) if p.docisk is None else p.docisk
    if docisk and not bezstykowy:
        r.strzalka(*docisk, kolory["akcent"], 18, T("docisk"))
    for w in p.wymiary:
        r.wymiar(w, f"{w.opis} {liczba(_dlugosc_wymiaru(w) if w.wartosc is None else w.wartosc)}")
    if podpis:
        r.podpis(podpis, y=wysokosc - 8)
    return r.svg()


def _miejsce_docisku(p):
    """Środek płaskiego wierzchołka albo szczyt najbliższy środka przekroju."""
    szczyt = p.zakres()[3]
    plaskie = [s for s in p.obrys.segmenty if isinstance(s, Odcinek) and min(s.a[1], s.b[1]) > szczyt - 1e-6]
    if plaskie:
        return max(plaskie, key=lambda s: s.dlugosc()).punkt(0.5)[0]
    na_gorze = [u for u, v in p.obrys.lamana(4) if v > szczyt - 2e-3 * (szczyt + 1)]
    return min(na_gorze, key=abs) if na_gorze else 0.0


def zabudowa(projekt, kolory=JASNY, szerokosc=460, wysokosc=300, przekroj_narzedzia=None):
    """Przekrój złożenia: części, rowek, uszczelka bez odkształcenia i strefa zgniotu."""
    z = projekt.zabudowa
    if z.rodzaj == obl.SWOBODNA:
        return przekroj(projekt.przekroj, kolory, szerokosc, wysokosc, T("Uszczelka bez zabudowy"), projekt.bezstykowy)
    r = Plotno(szerokosc, wysokosc, kolory, (62, 26, 66, 34))
    b, t, h, g = z.szerokosc, z.glebokosc, z.wysokosc_wolna, z.szczelina
    zapas = max(b * 0.45, h * 0.8)
    obrot = _obrot_widoku(projekt)
    p = _uszczelka_w_rowku(projekt)
    _rysuj_dolna(r, b, t, zapas, obrot, przekroj_narzedzia, h)
    r.ksztalt([obrot([(-b / 2 - zapas, h), (b / 2 + zapas, h), (b / 2 + zapas, h + h * 0.55), (-b / 2 - zapas, h + h * 0.55)])],
              kolory["czesc"], kolory["linia_czesci"], 1.2)
    r.ksztalt([obrot(k.lamana(4)) for k in p.kontury()], kolory["material"], kolory["linia"], 1.8, 0.85)
    _rysuj_zgniot(r, p, h, obrot)
    _wymiary_rowka(r, b, t, h, g, obrot)
    r.podpis(_opis_pracy(projekt), y=wysokosc - 8)
    if projekt.praca_wargi and projekt.wartosci_przekroju.uklad_warg != ROZCHYLONE:
        # Pierścień założony odwrotnie też wejdzie, ale czapka podwinie wargę.
        r.podpis(T("← wnętrze osłony"), y=16, x=10, kolor=kolory["akcent"])
        r.podpis(T("na zewnątrz →"), y=16, x=szerokosc - 10, kolor=kolory["akcent"], wyrownanie="end")
    return r.svg()


def _opis_pracy(projekt):
    if projekt.praca_wargi:
        return T("Warga ugnie się o {0} mm; żółty czubek położy się na czapce.").format(liczba(projekt.praca_wargi.ugiecie))
    return T("Zgniot {0}%. Strefa żółta: materiał, który musi się odkształcić.").format(liczba(projekt.zabudowa.zgniot, 1))


def _obrot_widoku(projekt):
    """W zabudowie promieniowej oś pionowa rysunku to promień, więc otwór
    wałka jest na dole; dla otworu rysunek odwracamy."""
    if projekt.kierunek == DO_SRODKA:
        return lambda punkty: [(u, -v) for u, v in punkty]
    return lambda punkty: list(punkty)


def _uszczelka_w_rowku(projekt):
    p = projekt.ulozenie(W_ZABUDOWIE)[0]
    u0, u1, *_ = p.zakres()
    return p.przeksztalc(przesuniecie(-(u0 + u1) / 2, 0))


def _rysuj_dolna(r, b, t, zapas, obrot, narzedzie, h):
    k, dno = r.k, -h * 0.6
    rowek = [(b / 2, t), (b / 2, 0), (-b / 2, 0), (-b / 2, t)]
    if narzedzie is not None:
        rowek = [p for p in _gorna_czesc(narzedzie, t)]
    obrys = [(-b / 2 - zapas, dno), (b / 2 + zapas, dno), (b / 2 + zapas, t), *rowek, (-b / 2 - zapas, t)]
    r.ksztalt([obrot(obrys)], k["czesc"], k["linia_czesci"], 1.2)


def _gorna_czesc(narzedzie, t):
    """Kontur narzędzia od prawej krawędzi wlotu przez dno do lewej."""
    punkty = [p for p in narzedzie.obrys.lamana() if p[1] <= t + 1e-6]
    prawe = [p for p in punkty if p[0] >= 0]
    lewe = [p for p in punkty if p[0] < 0]
    return sorted(prawe, key=lambda p: (-p[1], -p[0])) + sorted(lewe, key=lambda p: (p[1], -p[0]))


def _rysuj_zgniot(r, p, h, obrot):
    """Część uszczelki wystająca ponad powierzchnię przeciwną."""
    lamana = p.obrys.lamana(4)
    for odcinek in _obetnij_powyzej(lamana, h):
        r.ksztalt([obrot(odcinek)], r.k["naklad"], None, 0, 0.75, liczony=False)


def _obetnij_powyzej(punkty, h):
    """Sutherland–Hodgman dla jednej poziomej prostej."""
    wynik = []
    for (u1, v1), (u2, v2) in zip(punkty, punkty[1:] + punkty[:1]):
        if v1 > h:
            wynik.append((u1, v1))
        if (v1 > h) != (v2 > h):
            wynik.append((u1 + (u2 - u1) * (h - v1) / (v2 - v1), h))
    return [wynik] if len(wynik) > 2 else []


def _wymiary_rowka(r, b, t, h, g, obrot):
    def pary(p, q):
        return obrot([p, q])
    if t > 0:
        r.wymiar(Wymiar(*pary((-b / 2, 0), (b / 2, 0)), "", "poziomy", -0.9), f"{liczba(b)}")
        r.wymiar(Wymiar(*pary((b / 2, 0), (b / 2, t)), "", "pionowy", 2.4), f"{liczba(t)}")
    if g > 0:
        r.wymiar(Wymiar(*pary((-b / 2, t), (-b / 2, h)), "", "pionowy", -1.6), f"{liczba(g)}")


def druk(projekt, postac, kolory=JASNY, szerokosc=460, wysokosc=300):
    """Przekrój tak, jak leży na stole, z warstwami i nawisami."""
    p = _na_stole(projekt, postac)
    r = Plotno(szerokosc, wysokosc, kolory, (30, 26, 30, 46))
    u0, u1, _, v1 = p.zakres()
    r.przekroj(p, kolory["material"], kolory["linia"])
    _rysuj_warstwy(r, p, projekt.druk)
    r.odcinek((u0 - (u1 - u0) * 0.2, 0), (u1 + (u1 - u0) * 0.2, 0), kolory["linia_czesci"], 3)
    liczba_nawisow = 0
    for n in tech.nawisy(p, projekt.druk):
        liczba_nawisow += not n.mostek
        r.strzalka((_srodek_nawisu(p, n), n.wysokosc), (0, 1), kolory["uwaga"] if not n.mostek else kolory["naklad"], 14)
    styk = tech.szerokosc_styku(p, projekt.druk.warstwa)
    nawisy = T("nawisy zaznaczone strzałką") if liczba_nawisow else T("bez podpór")
    r.podpis(T("Styk ze stołem {0} mm, warstwa {1} mm, {2}").format(liczba(styk), liczba(projekt.druk.warstwa), nawisy), y=wysokosc - 8)
    return r.svg()


def _na_stole(projekt, postac):
    if postac == DO_WYWINIECIA or projekt.kierunek in PIONOWE:
        p = projekt.przekroj if postac == DO_WYWINIECIA else tech.przekroj_do_druku(projekt.przekroj)
        return p
    ustawiony = ustaw_przekroj(projekt.przekroj, projekt.kierunek, 0.0)
    u0, u1, *_ = ustawiony.zakres()
    return tech.przekroj_do_druku(ustawiony.przeksztalc(przesuniecie(-(u0 + u1) / 2, 0)))


def _rysuj_warstwy(r, p, d):
    """Linie co warstwę, a przy bardzo cienkich co kilka – dla czytelności."""
    v1 = p.zakres()[3]
    co = max(1, math.ceil(v1 / d.warstwa / 40))
    for i in range(co, int(v1 / d.warstwa) + 1, co):
        for a, b in _przeciecia_poziome(p, i * d.warstwa):
            r.odcinek((a, i * d.warstwa), (b, i * d.warstwa), r.k["warstwa"], 0.7)


def _przeciecia_poziome(p, v):
    us = []
    for kontur in p.kontury():
        k = kontur.lamana()
        for a, b in zip(k, k[1:] + k[:1]):
            if (a[1] > v) != (b[1] > v):
                us.append(a[0] + (b[0] - a[0]) * (v - a[1]) / (b[1] - a[1]))
    us.sort()
    return list(zip(us[::2], us[1::2]))


def _srodek_nawisu(p, n):
    blisko = [u for k in p.kontury() for u, v in k.lamana() if abs(v - n.wysokosc) < 1e-6]
    return sum(blisko) / len(blisko) if blisko else 0.0


def wywijanie(projekt, kolory=JASNY, szerokosc=460, wysokosc=300):
    """Przekrój przed i po wywinięciu; kolor brzegu pokazuje odkształcenie."""
    w = projekt.wywiniecie
    if w is None:
        return przekroj(projekt.przekroj, kolory, szerokosc, wysokosc, T("Ta uszczelka nie wymaga wywijania"))
    r = Plotno(szerokosc, wysokosc, kolory, (30, 40, 30, 60))
    m = projekt.przekroj.momenty()
    przed = projekt.przekroj.przeksztalc(przesuniecie(-m.su, -m.sv))
    po = wyw.przekroj_po_wywinieciu(projekt.przekroj, w.kierunek)
    d = max(projekt.przekroj.szerokosc(), projekt.przekroj.wysokosc())
    for p, dx in ((przed, -0.95 * d), (po, 0.95 * d)):
        przesuniety = p.przeksztalc(przesuniecie(dx, 0))
        r.przekroj(przesuniety, kolory["material"], "none")
        _brzeg_z_odksztalceniem(r, przesuniety, w)
    r.strzalka((0.18 * d, 0), (1, 0), kolory["akcent"], 40)
    _podpisy_wywijania(r, w, szerokosc, wysokosc)
    return r.svg()


def _brzeg_z_odksztalceniem(r, p, w):
    """Wierzchołki przed i po obrocie odpowiadają sobie kolejnością."""
    punkty, skala = p.obrys.lamana(), max(abs(w.odksztalcenie_maks), abs(w.odksztalcenie_min), 1e-6)
    if len(punkty) != len(w.punkty):
        return
    for i, a in enumerate(punkty):
        b = punkty[(i + 1) % len(punkty)]
        r.odcinek(a, b, _barwa(w.punkty[i][2] / skala, r.k), 3.2)


def _barwa(x, kolory):
    """Od niebieskiego (ściskanie) przez szary do czerwonego (rozciąganie)."""
    cel = (214, 72, 47) if x > 0 else (47, 110, 214)
    zero = (150, 156, 164)
    s = min(1.0, abs(x)) ** 0.7
    return "#{:02X}{:02X}{:02X}".format(*(round(z + (c - z) * s) for z, c in zip(zero, cel)))


def _podpisy_wywijania(r, w, szerokosc, wysokosc):
    r.podpis(T("Na stole"), y=22, x=szerokosc * 0.27, wyrownanie="middle", waga=600)
    r.podpis(T("Po wywinięciu"), y=22, x=szerokosc * 0.73, wyrownanie="middle", waga=600)
    strona = T("← oś pierścienia i wałek") if w.kierunek == wyw.DO_WALKA else T("otwór na zewnątrz →")
    r.podpis(strona, y=wysokosc - 42, x=szerokosc * 0.73,
             wyrownanie="middle")
    r.podpis(T("czerwony: rozciąganie do {0}%; niebieski: ściskanie do {1}%").format(
        liczba(max(0, w.odksztalcenie_maks), 1), liczba(max(0, -w.odksztalcenie_min), 1)), y=wysokosc - 22, x=szerokosc / 2, wyrownanie="middle")
    r.podpis(T("Model geometryczny, nie symulacja"), y=wysokosc - 7, x=szerokosc / 2, wyrownanie="middle", rozmiar=10)


def dla_postaci(projekt, postac, kolory=JASNY, szerokosc=460, wysokosc=300):
    """Rysunek pasujący do wybranej postaci geometrii (podgląd w panelu)."""
    if postac == DO_WYWINIECIA:
        return wywijanie(projekt, kolory, szerokosc, wysokosc)
    if postac == DO_DRUKU:
        return druk(projekt, postac, kolory, szerokosc, wysokosc)
    if postac == W_ZABUDOWIE:
        return zabudowa(projekt, kolory, szerokosc, wysokosc)
    return przekroj(projekt.przekroj, kolory, szerokosc, wysokosc, "", projekt.bezstykowy)


__all__ = ["CIEMNY", "JASNY", "dla_postaci", "druk", "przekroj", "wywijanie", "zabudowa"]
