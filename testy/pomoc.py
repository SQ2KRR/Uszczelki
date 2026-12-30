"""Wspólne narzędzia testów."""

import os
import random
import sys
import tempfile
import unittest

KATALOG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if KATALOG not in sys.path:
    sys.path.insert(0, KATALOG)
# Testy zapisują profile, więc nie mogą trafić do folderu użytkownika.
os.environ["USZCZELKI_DANE"] = tempfile.mkdtemp(prefix="uszczelki_testy_")

# Testy porównują polskie komunikaty, a FreeCAD bez ustawień bierze język z systemu.
os.environ["SQ2KRR_JEZYK"] = "pl"
from uszczelki import jezyk  # noqa: E402 – dopiero gdy pakiet jest na ścieżce

# FreeCAD z oknem wczytał dodatek wcześniej i zapamiętał już język.
jezyk.jezyk.cache_clear()

try:
    import FreeCAD
    import Part  # noqa: F401 – sprawdzamy, czy jest jądro geometrii
    JEST_FREECAD = True
except ImportError:
    FreeCAD, JEST_FREECAD = None, False

wymaga_freecad = unittest.skipUnless(JEST_FREECAD, "wymaga FreeCAD")


def losowe(parametry, los, rozrzut=0.6):
    """Wartości wokół domyślnych: większość sensowna, część skrajna."""
    wynik = {}
    for p in parametry:
        if p.jednostka == "wybór":
            wynik[p.nazwa] = los.choice(p.opcje)
        elif p.jednostka == "tak/nie":
            wynik[p.nazwa] = los.random() < 0.5
        elif p.jednostka == "tekst":
            wynik[p.nazwa] = p.domyslna
        else:
            baza = p.domyslna or min(1.0, p.maksimum)
            wynik[p.nazwa] = p.przytnij(baza * los.uniform(1 - rozrzut, 1 + 2 * rozrzut))
    return wynik


def generator(ziarno=20261227):
    return random.Random(ziarno)


def zwisajace(bryla, kat=51.0, sciezka=0.42, mostek=3.0):
    """Miejsca gotowej bryły, które potrzebują podpór: [(szerokość, wysokość nad stołem)].

    Liczymy na siatce, a nie na parametrach, żeby test złapał także to,
    czego nie przewidział autor kształtu. Pomijamy występy węższe niż jedna
    ścieżka i krótkie mostki oparte po obu stronach.
    """
    import math

    from uszczelki.eksport import siatka
    punkty, trojkaty = siatka(bryla).Topology
    dno = min(p.z for p in punkty)
    prog, sasiedzi, zle = -math.sin(math.radians(kat)), {}, set()
    for nr, t in enumerate(trojkaty):
        a, b, c = (punkty[i] for i in t)
        n = (b - a).cross(c - a)
        if n.Length > 1e-12 and n.z / n.Length < prog and max(a.z, b.z, c.z) > dno + 0.25:
            zle.add(nr)
        for i in range(3):
            sasiedzi.setdefault(frozenset((t[i], t[(i + 1) % 3])), []).append(nr)
    wynik = []
    while zle:
        plat, kolejka = set(), [zle.pop()]
        while kolejka:
            nr = kolejka.pop()
            plat.add(nr)
            for i in range(3):
                for obok in sasiedzi[frozenset((trojkaty[nr][i], trojkaty[nr][(i + 1) % 3]))]:
                    if obok in zle:
                        zle.discard(obok)
                        kolejka.append(obok)
        ocena = _ocen_plat(plat, punkty, trojkaty, sasiedzi)
        if ocena[0] > 1.25 * sciezka and not (ocena[0] <= mostek and ocena[2] > 0.5):
            wynik.append((round(ocena[0], 2), round(ocena[1] - dno, 2)))
    return wynik


def _ocen_plat(plat, punkty, trojkaty, sasiedzi):
    """(średnia szerokość, wysokość, jaka część brzegu opiera się na ścianie)."""
    pole = sum((punkty[t[1]] - punkty[t[0]]).cross(punkty[t[2]] - punkty[t[0]]).Length / 2 for t in (trojkaty[i] for i in plat))
    obwod = oparty = 0.0
    for nr in plat:
        t = trojkaty[nr]
        for i in range(3):
            krawedz = (t[i], t[(i + 1) % 3])
            obok = [x for x in sasiedzi[frozenset(krawedz)] if x not in plat]
            if not obok:
                continue
            p, q = (punkty[k] for k in krawedz)
            obwod += (p - q).Length
            trzeci = next(k for k in trojkaty[obok[0]] if k not in krawedz)
            oparty += (p - q).Length * (punkty[trzeci].z < (p.z + q.z) / 2 - 1e-6)
    return 2 * pole / max(obwod, 1e-9), min(punkty[k].z for nr in plat for k in trojkaty[nr]), oparty / max(obwod, 1e-9)
