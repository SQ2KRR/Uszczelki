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
