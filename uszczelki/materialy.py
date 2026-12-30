"""Biblioteka materiałów: profile wbudowane i własne, zapisane w JSON.

Brak danej to `None`. Program jej nie zgaduje i nie wylicza z twardości:
karty TPU o tej samej twardości 95A podają moduł od 9 do 34 MPa.
"""

import copy
import glob
import os
from datetime import date

from . import WERSJA_FORMATU
from .jezyk import T
from .sciezki import DANE, katalog_uzytkownika, nazwa_pliku, wczytaj_json, zapisz_json

# (klucz, etykieta, jednostka, podpowiedź). Kolejność obowiązuje też w edytorze.
POLA = (
    ("nazwa", "Nazwa", "", "Nazwa widoczna na liście materiałów."),
    ("producent", "Producent", "", "Producent filamentu."),
    ("rodzaj", "Rodzaj", "", "TPU, TPE, TPU spieniane albo inny."),
    ("twardosc", "Twardość", "", "Twardość z karty, np. 95A albo 68D."),
    ("gestosc", "Gęstość", "g/cm³", "Potrzebna do obliczenia masy."),
    ("temperatura_dyszy", "Temperatura dyszy", "°C", "Zalecana temperatura druku."),
    ("temperatura_min", "Temperatura od", "°C", "Dolna granica z karty lub profilu."),
    ("temperatura_maks", "Temperatura do", "°C", "Górna granica z karty lub profilu."),
    ("temperatura_stolu", "Temperatura stołu", "°C", "Zalecana temperatura stołu."),
    ("predkosc", "Prędkość druku", "mm/s", "Górna granica prędkości; o czasie druku i tak decyduje przepływ."),
    ("przeplyw", "Maksymalny przepływ", "mm³/s", "Najwięcej materiału, jaki dysza stopi w sekundę."),
    ("chlodzenie", "Chłodzenie", "%", "Obroty wentylatora wydruku."),
    ("skurcz_xy", "Skurcz w poziomie", "%", "Z własnego pomiaru próbki kalibracyjnej."),
    ("skurcz_z", "Skurcz w pionie", "%", "Z własnego pomiaru próbki kalibracyjnej."),
    ("modul", "Moduł sprężystości", "MPa", "Z karty producenta (kierunek XY). Zostaw puste, gdy nie jest znany."),
    ("odksztalcenie_dop", "Dopuszczalne odkształcenie", "%", "Granica używana w ostrzeżeniach o wywijaniu."),
    ("wydluzenie_zerwania", "Wydłużenie przy zerwaniu", "%", "Z karty producenta."),
    ("odpornosc_temp", "Odporność na temperaturę", "°C", "Najwyższa temperatura pracy podana przez producenta."),
    ("odpornosc_uv", "Odporność na UV", "", "Opis z karty albo własna obserwacja."),
    ("odpornosc_chemiczna", "Odporność chemiczna", "", "Opis z karty albo własna obserwacja."),
    ("dysze", "Dozwolone dysze", "mm", "Średnice dysz dopuszczone przez producenta, oddzielone średnikiem, np. 0.4;0.6."),
    ("profil_bambu", "Profil w Bambu Studio", "", "Nazwa profilu filamentu bez części „@BBL …”."),
    ("uwagi", "Uwagi", "", "Suszenie, przyczepność i inne wskazówki."),
    ("zrodlo", "Źródło danych", "", "Skąd pochodzą liczby w tym profilu."),
)
TEKSTOWE = {"nazwa", "producent", "rodzaj", "twardosc", "odpornosc_uv", "odpornosc_chemiczna", "dysze",
            "profil_bambu", "uwagi", "zrodlo"}


class BladProfilu(ValueError):
    """Plik profilu jest uszkodzony albo pochodzi z nowszego programu."""


def pusty_profil(nazwa="Nowy materiał"):
    profil = {klucz: ("" if klucz in TEKSTOWE else None) for klucz, *_ in POLA}
    profil.update(nazwa=nazwa, wyniki_prob=[], format=WERSJA_FORMATU)
    return profil


def katalog():
    return katalog_uzytkownika("materialy")


def wbudowane():
    return [_uzupelnij(p) for p in wczytaj_json(os.path.join(DANE, "materialy", "wbudowane.json"))["materialy"]]


def wlasne():
    """Własne profile; uszkodzony plik jest pomijany, żeby nie blokował reszty."""
    wynik = []
    for sciezka in sorted(glob.glob(os.path.join(katalog(), "*.json"))):
        try:
            wynik.append(wczytaj(sciezka))
        except (BladProfilu, OSError):
            continue
    return wynik


def wszystkie():
    """Własny profil o tej samej nazwie zastępuje wbudowany."""
    zebrane = {p["nazwa"]: p for p in wbudowane()}
    zebrane.update({p["nazwa"]: p for p in wlasne()})
    return list(zebrane.values())


def znajdz(nazwa):
    return next((p for p in wszystkie() if p["nazwa"] == nazwa), None)


def jest_wlasny(nazwa):
    return any(p["nazwa"] == nazwa for p in wlasne())


def _uzupelnij(dane):
    profil = pusty_profil(dane["nazwa"])
    profil.update(dane)
    return profil


def zapisz(profil):
    if not profil.get("nazwa", "").strip():
        raise BladProfilu(T("Profil musi mieć nazwę."))
    sciezka = os.path.join(katalog(), nazwa_pliku(profil["nazwa"]) + ".json")
    zapisz_json(sciezka, {**profil, "format": WERSJA_FORMATU})
    return sciezka


def usun(nazwa):
    sciezka = os.path.join(katalog(), nazwa_pliku(nazwa) + ".json")
    if os.path.exists(sciezka):
        os.remove(sciezka)


def kopiuj(profil, nowa_nazwa):
    kopia = copy.deepcopy(profil)
    kopia["nazwa"] = nowa_nazwa
    return kopia


def eksportuj(profil, sciezka):
    zapisz_json(sciezka, {**profil, "format": WERSJA_FORMATU})


def wczytaj(sciezka):
    try:
        dane = wczytaj_json(sciezka)
        nazwa = dane["nazwa"]
    except (ValueError, KeyError, TypeError) as blad:
        raise BladProfilu(T("To nie jest profil materiału: {0}.").format(os.path.basename(sciezka))) from blad
    if dane.get("format", 1) > WERSJA_FORMATU:
        raise BladProfilu(T("Profil „{0}” zapisała nowsza wersja dodatku.").format(nazwa))
    return _uzupelnij(dane)


def dodaj_wynik(nazwa, probka, wartosci, uwagi="", dzien=None):
    """Dopisuje wynik próby; profil wbudowany jest najpierw kopiowany do własnych."""
    profil = znajdz(nazwa) or pusty_profil(nazwa)
    profil["wyniki_prob"].append({"data": dzien or date.today().isoformat(), "probka": probka,
                                  "wartosci": wartosci, "uwagi": uwagi})
    zapisz(profil)
    return profil


def czy_za_twardy(profil):
    """Skala D to materiał na zawiasy i osłony, nie na uszczelki."""
    return str(profil.get("twardosc", "")).strip().upper().endswith("D")


def dysza_dozwolona(profil, dysza):
    dozwolone = [float(d.replace(",", ".")) for d in str(profil.get("dysze") or "").split(";") if d.strip()]
    return not dozwolone or any(abs(d - dysza) < 1e-6 for d in dozwolone)
