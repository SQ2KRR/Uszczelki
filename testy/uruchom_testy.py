"""Uruchamia wszystkie testy i zapisuje wynik.

Bez FreeCAD (sama geometria i obliczenia):
    python3 testy/uruchom_testy.py

W FreeCAD bez okna:
    freecadcmd testy/uruchom_testy.py

W FreeCAD z oknem (także testy panelu): Makro → Wykonaj, albo
    freecad testy/uruchom_testy.py

Zmienna USZCZELKI_WYNIK wskazuje plik na wynik; bez niej trafia na ekran.
Testy pracują we własnym, tymczasowym katalogu danych użytkownika.
"""

import os
import sys
import unittest

KATALOG_TESTOW = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KATALOG_TESTOW)


def uruchom(strumien):
    zestaw = unittest.defaultTestLoader.discover(KATALOG_TESTOW, "test_*.py", KATALOG_TESTOW)
    return unittest.TextTestRunner(stream=strumien, verbosity=1).run(zestaw)


def glowna():
    sciezka = os.environ.get("USZCZELKI_WYNIK")
    if not sciezka:
        return uruchom(sys.stdout)
    with open(sciezka, "w", encoding="utf-8") as plik:
        return uruchom(plik)


wynik = glowna()
if os.environ.get("USZCZELKI_ZAMKNIJ"):
    os._exit(0 if wynik.wasSuccessful() else 1)
