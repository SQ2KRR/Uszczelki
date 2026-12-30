"""Bryły przyssawek, których nie da się obrócić wokół osi: ucho, uchwyt na
rurkę, języczek oraz sztywne części mechanizmu napinającego.

Każda część jest zbudowana w położeniu roboczym, a `do_druku` kładzie
sztywne części tak, żeby nie potrzebowały podpór.
"""

import math
from dataclasses import dataclass

import FreeCAD as App
import Part

from . import bryly_regulacji
from . import przyssawki as ps
from .bryly import drut, przesunieta, sprawdzona
from .bryly_raczek import raczka
from .bryly_regulacji import bryla_obrotowa, ucho_obudowy
from .elementy_przekroju import kropla
from .jezyk import T
from .kontur import BladGeometrii, Kontur, Luk, Odcinek

V = App.Vector
CIEGNO, OBUDOWA, PIERSCIEN, POKRETLO, DZWIGNIA, SWORZEN = "cięgno", "obudowa", "pierścień", "pokrętło", "dźwignia", "sworzeń"
CZESCI = (CIEGNO, OBUDOWA, PIERSCIEN, POKRETLO, DZWIGNIA, SWORZEN)
LUZ_SWORZNIA = 0.3     # mm na średnicy w sztywnej dźwigni
CIASNO = 0.1           # mm na średnicy pod wciskany pręt; otwory z drukarki i tak wychodzą ciaśniejsze
WYBIJAK = 1.5          # mm; otworek, przez który wypchniesz pręt
ZAGLEBIENIE = 1.5      # mm; zakończenie wchodzi w szyjkę, żeby bryły na pewno się zrosły


def dodatki(bryla, w):
    """Dokłada do obróconej czaszy to, co nie jest osiowe."""
    if w.zakonczenie == ps.UCHO:
        bryla = bryla.fuse(_ucho(w))
    if w.zakonczenie == ps.UCHWYT:
        bryla = bryla.fuse(_uchwyt(w))
    if w.zakonczenie == ps.DZWIGNIA and not ps.ma_ciegno(w):
        bryla = bryla.cut(_otwor_trzpienia(w))
    if w.zakonczenie == ps.PRZYLACZE and w.ksztalt_czaszy == ps.PLASKA and _kanaly(w):
        bryla = bryla.cut(_kanaly(w))
    if w.zakonczenie == ps.BOCZNE:
        return bryla.fuse(_garb(w)).cut([*_kanal_boczny(w), *_kanaly(w)]).removeSplitter()
    if w.jezyczek:
        bryla = bryla.fuse(_jezyczek(w))
    return bryla.removeSplitter()


def _plyta(kontur, grubosc):
    """Kontur w płaszczyźnie XZ pogrubiony symetrycznie wzdłuż Y."""
    sciana = Part.Face(drut(kontur, lambda x, z: V(x, -grubosc / 2, z)))
    return sciana.extrude(V(0, grubosc, 0))


def _wielokat(punkty):
    return Kontur([Odcinek(p, q) for p, q in zip(punkty, punkty[1:] + punkty[:1])])


@dataclass(frozen=True)
class _Oko:
    """Okrągłe oko na szyjce: ucho albo uchwyt. Bok wychodzi z szyjki pod 45°
    stycznie do koła, więc nic nie wisi."""
    z: float         # wierzch szyjki
    os: float        # wysokość środka otworu
    otwor: float     # promień
    zewnetrzny: float
    polowa: float    # połowa szerokości przy szyjce

    @property
    def bok(self):
        return self.zewnetrzny / math.sqrt(2)

    def prawy_bok(self):
        """Od szyjki do punktu styczności; przy małym oku najpierw prosto w górę."""
        styk = self.os - self.bok
        return [(self.polowa, self.z - ZAGLEBIENIE), (self.polowa, styk - self.bok + self.polowa), (self.bok, styk)]


def _oko(w, srednica, scianka, grubosc, pod_otworem):
    z, otwor = ps.podstawa_zakonczenia(w), srednica / 2
    zewnetrzny = otwor + scianka
    cieciwa = math.sqrt(ps.promien_szyjki(w) ** 2 - (grubosc / 2) ** 2) - 0.05
    polowa = min(cieciwa, zewnetrzny / math.sqrt(2))
    return _Oko(z, max(z + zewnetrzny * math.sqrt(2) - polowa, z + otwor + pod_otworem), otwor, zewnetrzny, polowa)


def oko_ucha(w):
    return _oko(w, w.otwor_ucha, max(4.0, 0.2 * w.otwor_ucha), w.grubosc_ucha, 3.0)


def oko_uchwytu(w):
    return _oko(w, w.srednica_rurki, max(1.8, 0.3 * w.srednica_rurki), w.dlugosc_uchwytu, 1.6)


def _lamana(punkty):
    return [Odcinek(p, q) for p, q in zip(punkty, punkty[1:]) if math.dist(p, q) > 1e-6]


def _symetryczny(prawa, prawy_luk, szczyt):
    """Kontur z prawej połowy: bok, łuk i punkty szczytu odbite na lewo."""
    lewa = Luk((-prawy_luk.srodek[0], prawy_luk.srodek[1]), prawy_luk.a, prawy_luk.b, math.pi - prawy_luk.k1, math.pi - prawy_luk.k0)
    odbite = [(-x, z) for x, z in reversed(szczyt)]
    return Kontur([Odcinek((-prawa[0][0], prawa[0][1]), prawa[0]), *_lamana(prawa), prawy_luk, *_lamana([prawy_luk.punkt(1), *szczyt, *odbite, lewa.punkt(0)]),
                   lewa, *_lamana([(-x, z) for x, z in reversed(prawa)])])


def _ucho(w):
    """Spiczaste jak kropla od środka i z zewnątrz, więc ścianka jest wszędzie tak samo gruba."""
    o, sciecie = oko_ucha(w), 3.0
    luk = Luk((0.0, o.os), (o.zewnetrzny, 0.0), (0.0, o.zewnetrzny), -math.pi / 4, math.pi / 4)
    czubek = o.os + o.zewnetrzny * math.sqrt(2) - sciecie
    return _plyta(_symetryczny(o.prawy_bok(), luk, [(sciecie, czubek)]), w.grubosc_ucha).cut(
        _plyta(kropla((0.0, o.os), o.otwor), w.grubosc_ucha + 2))


def _uchwyt(w):
    o = oko_uchwytu(w)
    # Wlot ma 78% średnicy: rurka wskakuje, a ramiona pochylają się najwyżej o 39°.
    wlot = 0.78 * o.otwor
    gardlo, warga = o.os + math.sqrt(o.otwor ** 2 - wlot ** 2), o.zewnetrzny - 0.8
    szczyt = gardlo + warga - wlot
    luk = Luk((0.0, o.os), (o.zewnetrzny, 0.0), (0.0, o.zewnetrzny), -math.pi / 4, 0.0)
    obrys = _symetryczny(o.prawy_bok(), luk, [(o.zewnetrzny, szczyt)])
    lejek = _wielokat([(-wlot, o.os), (wlot, o.os), (wlot, gardlo), (warga, szczyt), (warga, szczyt + 1), (-warga, szczyt + 1), (-warga, szczyt),
                       (-wlot, gardlo)])
    dlugosc = w.dlugosc_uchwytu
    rurka = Part.makeCylinder(o.otwor, dlugosc + 2, V(0, -dlugosc / 2 - 1, o.os), V(0, 1, 0))
    return _plyta(obrys, dlugosc).cut([rurka, _plyta(lejek, dlugosc + 2)])


def _otwor_trzpienia(w):
    m = ps.mechanizm(w)
    return _plyta(kropla((0.0, m.os_sworznia), w.srednica_sworznia / 2 + 0.1), 2 * ps.promien_szyjki(w) + 2)


def _kanaly(w):
    """Rowki V rozprowadzają podciśnienie; płaski strop by się zapadł."""
    r, g = ps.rowek_podcisnienia(w)
    if g <= 0.2:
        return []
    n = w.naddatek_szlifowania
    trojkat = Part.Face(Part.makePolygon([V(0, -g, 0), V(0, g, 0), V(0, g, n), V(0, 0, n + g), V(0, -g, n), V(0, -g, 0)]
                                         if n else [V(0, -g, 0), V(0, g, 0), V(0, 0, g), V(0, -g, 0)]))
    kanal = trojkat.extrude(V(r, 0, 0))
    wynik = []
    for i in range(4):
        k = kanal.copy()
        k.rotate(V(), V(0, 0, 1), 90 * i + 45)
        wynik.append(k)
    return wynik


def _garb(w):
    """Obudowa bocznego gniazda. Jej spód wchodzi w tarczę, ale nie sięga rowka podciśnienia."""
    g = ps.gniazdo_boczne(w)

    def wewnatrz(x):
        return x, ps.wierzch_tarczy(w, math.hypot(x, g.polowa)) - 0.2
    return _plyta(_wielokat([wewnatrz(g.poczatek), wewnatrz(g.koniec), (g.koniec, g.szczyt), (g.poczatek, g.szczyt)]), 2 * g.polowa)


def _kanal_boczny(w):
    """Wąski kanał od pionu pod tarczą, próg dla rurki, gniazdo i ścięta krawędź na wejściu."""
    g, os = ps.gniazdo_boczne(w), V(1, 0, 0)
    return [Part.makeCylinder(ps.promien_otworu(w), g.koniec, V(0, 0, g.os), os),
            Part.makeCylinder(g.promien, g.koniec - g.poczatek + 1, V(g.poczatek, 0, g.os), os),
            Part.makeCone(g.promien, g.promien + 0.6, 0.6, V(g.koniec - 0.6, 0, g.os), os)]


def _jezyczek(w):
    promien, polowa = w.srednica_przyssawki / 2, min(6.0, w.srednica_przyssawki / 8)
    cofniecie = min(1.0, w.grubosc_brzegu)
    h = ps.wierzch_brzegu(w)
    dlugosc = 8.0
    plytka = Part.makeBox(dlugosc + cofniecie, 2 * polowa, h, V(promien - cofniecie, -polowa, 0))
    return plytka.fuse(Part.makeCylinder(polowa, h, V(promien + dlugosc, 0, 0)))


# --- Sztywne części mechanizmu napinającego -------------------------------------------------

def potrzebne_czesci(w):
    """Obudowa ze stałym skokiem jest jedną częścią, a regulowana składa się z pierścienia i pokrętła."""
    zbedne = {PIERSCIEN, POKRETLO} if not ps.ma_regulacje(w) else {OBUDOWA}
    if not ps.ma_ciegno(w):
        zbedne.add(CIEGNO)
    return tuple(c for c in CZESCI if c not in zbedne)


def czesc_dzwigni(nazwa, w, zamknieta=False, z_moletem=True):
    """Część w położeniu roboczym: rączka stoi (otwarta) albo leży (zamknięta).
    Rysunek w panelu pomija moletowanie, bo go nie widać, a trwa najdłużej."""
    if w.zakonczenie != ps.DZWIGNIA:
        raise BladGeometrii(T("Ta przyssawka nie ma trzpienia pod dźwignię. Zmień zakończenie na „dźwignia”."))
    if nazwa in (OBUDOWA, PIERSCIEN, POKRETLO):
        return _SZTYWNE[nazwa](w)
    m = ps.mechanizm(w)
    os = V(0, 0, m.os_sworznia + (w.skok if zamknieta else 0))
    if nazwa == CIEGNO:
        return przesunieta(ciegno(w), os)
    bryla = sworzen(w) if nazwa == SWORZEN else dzwignia(w, z_moletem)
    if nazwa == DZWIGNIA and not zamknieta:
        bryla = _obrocona(bryla, -90)
    return przesunieta(bryla, os)


def _obrocona(bryla, kat):
    m = App.Matrix()
    m.rotateY(math.radians(kat))
    kopia = bryla.copy()
    kopia.transformShape(m, True)
    return kopia


def _otwor_podluzny(r, dlugosc, szerokosc):
    """Kropla przedłużona do góry. Bez regulacji ma długość zero i zostaje zwykłą kroplą."""
    if not dlugosc:
        return _plyta(kropla((0.0, 0.0), r), szerokosc)
    dolny = Part.makeCylinder(r, szerokosc, V(0, -szerokosc / 2, 0), V(0, 1, 0))
    return _plyta(kropla((0.0, dlugosc), r), szerokosc).fuse([dolny, Part.makeBox(2 * r, szerokosc, dlugosc, V(-r, -szerokosc / 2, 0))])


def ciegno(w):
    """Sztywny trzpień z osią dźwigni w początku układu.

    Główka tarczy wsuwa się z boku, więc nic nie trzeba rozciągać ani kleić.
    Po nałożeniu obudowy nie wysunie się, bo zasłania ją otwór w stropie.
    """
    if not ps.ma_ciegno(w):
        raise BladGeometrii(T("Ta przyssawka ma trzpień w jednym kawałku z tarczą, więc nie potrzebuje cięgna."))
    g, m = ps.glowka(w), ps.mechanizm(w)
    n, h, sciecie = g.promien_ciegna, m.szczyt_trzpienia, ps.SCIECIE_TRZPIENIA
    trzon = bryla_obrotowa([(0, g.wlot), (n, g.wlot), (n, h - sciecie), (n - sciecie, h), (0, h)])
    szyjka, glowka = w.srednica_szyjki / 2 + ps.LUZ_GLOWKI, g.promien + ps.LUZ_GLOWKI
    polowa = [(szyjka, g.wlot - 1), (szyjka, g.pod_glowka), (glowka, g.bok), (glowka, g.dno_gniazda)]
    gniazdo = bryla_obrotowa([(0, g.wlot - 1), *polowa, (0, g.dno_gniazda)])
    obrys = [V(r, 0, z) for r, z in [*polowa, *((-r, z) for r, z in reversed(polowa)), polowa[0]]]
    wjazd = Part.Face(Part.makePolygon(obrys)).extrude(V(0, n + 1, 0))
    # Kropla ostrzem w dół, bo cięgno drukuje się do góry nogami. Oś naciska na jej okrągłą stronę.
    otwor = _obrocona(_otwor_podluzny((w.srednica_sworznia + LUZ_SWORZNIA) / 2, ps.schodki(w).zakres if ps.ma_regulacje(w) else 0.0, 2 * n + 2), 180)
    return sprawdzona(przesunieta(trzon.cut(gniazdo.fuse(wjazd)), V(0, 0, -m.os_sworznia)).cut(otwor).removeSplitter())


def obudowa(w):
    """Dzwonek, który dociska brzeg tarczy, gdy dźwignia ciągnie jej środek."""
    m = ps.mechanizm(w)
    zew, wew = m.promien_obudowy, m.promien_obudowy - ps.SCIANKA_OBUDOWY
    trzpien = ps.promien_trzpienia(w) + ps.LUZ_TRZPIENIA
    punkty = [(zew, ps.wierzch_tarczy(w, zew)), (zew, m.szczyt_obudowy), (trzpien, m.szczyt_obudowy), (trzpien, m.spod_stropu),
              (wew, m.spod_stropu), (wew, ps.wierzch_tarczy(w, wew))]
    dzwonek = bryla_obrotowa(punkty)
    return sprawdzona(dzwonek.fuse(ucho_obudowy(w, m)).removeSplitter() if w.otwor_zaczepu > 0 else dzwonek)


def dzwignia(w, z_moletem=True):
    """Dźwignia w położeniu zamkniętym, z osią sworznia w początku układu."""
    m, n, grubosc = ps.mechanizm(w), ps.promien_trzpienia(w) + 0.4, ps.policzek(w)
    r, h1, h2, gora = m.promien_krzywki, m.otwarta, m.zamknieta, m.pod_raczka
    koniec = max(h2, 8.0)
    luk = Luk((r - h1, r - h2), (r, 0.0), (0.0, r), math.pi, 1.5 * math.pi)
    obrys = Kontur([luk, *_lamana([luk.punkt(1), (koniec, -h2), (koniec, gora + 0.5), (-h1, gora + 0.5), luk.punkt(0)])])
    policzki = [przesunieta(_plyta(obrys, grubosc), V(0, znak * (n + grubosc / 2), 0)) for znak in (-1, 1)]
    return sprawdzona(raczka(w, z_moletem).fuse(policzki).cut(_otwor_osi(w)).removeSplitter())


def _otwor_osi(w):
    """Pod śrubę na wylot, pod pręt ślepy z otworkiem do wybicia."""
    polowa, y = ps.mechanizm(w).szerokosc / 2, V(0, 1, 0)
    if w.rodzaj_osi == ps.SRUBA:
        return Part.makeCylinder((w.srednica_sworznia + LUZ_SWORZNIA) / 2, 2 * polowa + 2, V(0, -polowa - 1, 0), y)
    slepy = Part.makeCylinder((w.srednica_sworznia + CIASNO) / 2, 2 * polowa + 1 - ps.ODBOJ_PRETA, V(0, -polowa - 1, 0), y)
    return slepy.fuse(Part.makeCylinder(WYBIJAK / 2, 2 * polowa + 2, V(0, -polowa - 1, 0), y))


def sworzen(w):
    """Metalowa oś: śruba na całą szerokość albo pręt ucięty równo z policzkiem."""
    szerokosc = ps.mechanizm(w).szerokosc
    dlugosc = szerokosc if w.rodzaj_osi == ps.SRUBA else ps.dlugosc_preta(w)
    # Pręt dochodzi do dna ślepego otworu, a nie do środka dźwigni.
    poczatek = -szerokosc / 2 if w.rodzaj_osi == ps.SRUBA else szerokosc / 2 - ps.ODBOJ_PRETA - dlugosc
    return Part.makeCylinder(w.srednica_sworznia / 2, dlugosc, V(0, poczatek, 0), V(0, 1, 0))


def do_druku(nazwa, w):
    """Sztywna część odwrócona wierzchem na stół: tak żadna ściana nie wisi."""
    if nazwa == SWORZEN:
        raise BladGeometrii(T("Sworzeń to śruba albo stalowy pręt, a nie wydruk."))
    bryla = _SZTYWNE[nazwa](w)
    if nazwa == PIERSCIEN:
        return przesunieta(bryla, V(0, 0, -bryla.BoundBox.ZMin))    # Schodki muszą być na górze, a spód jest płaski.
    odwrocona = _obrocona(bryla, 180)
    return przesunieta(odwrocona, V(0, 0, -odwrocona.BoundBox.ZMin))


_SZTYWNE = {CIEGNO: ciegno, OBUDOWA: obudowa, PIERSCIEN: bryly_regulacji.pierscien, POKRETLO: bryly_regulacji.pokretlo, DZWIGNIA: dzwignia}
