"""Położenie danych dodatku i plików użytkownika."""

import json
import os

KATALOG_DODATKU = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DANE = os.path.join(KATALOG_DODATKU, "dane")
IKONY = os.path.join(KATALOG_DODATKU, "ikony")


def katalog_uzytkownika(*podkatalogi):
    """Folder na profile użytkownika; tworzony przy pierwszym użyciu.

    Leży poza folderem dodatku, więc aktualizacja nie kasuje profili.
    Położenie podaje FreeCAD: Flatpak, AppImage i Windows mają różne.
    """
    sciezka = os.path.join(_dane_freecad(), "Uszczelki", *podkatalogi)
    os.makedirs(sciezka, exist_ok=True)
    return sciezka


def _dane_freecad():
    if os.environ.get("USZCZELKI_DANE"):
        return os.environ["USZCZELKI_DANE"]  # testy nie mogą ruszać profili użytkownika
    import FreeCAD
    return FreeCAD.getUserAppDataDir()


def ikona(nazwa):
    return os.path.join(IKONY, nazwa + ".svg")


def wczytaj_json(sciezka):
    with open(sciezka, encoding="utf-8") as plik:
        return json.load(plik)


def zapisz_json(sciezka, dane):
    """Zapis przez plik tymczasowy: przerwany nie zniszczy istniejącego profilu."""
    tymczasowy = sciezka + ".tmp"
    with open(tymczasowy, "w", encoding="utf-8") as plik:
        json.dump(dane, plik, ensure_ascii=False, indent=2)
        plik.write("\n")
    os.replace(tymczasowy, sciezka)


def nazwa_pliku(tekst):
    """Bezpieczna nazwa pliku; polskie litery zostają, znaki zabronione znikają."""
    czysta = "".join(z if z.isalnum() or z in " ._-" else "_" for z in tekst.replace("–", "-")).strip(" .")
    return czysta or "bez_nazwy"
