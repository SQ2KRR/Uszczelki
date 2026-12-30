"""Ustawienia dla Bambu Studio i OrcaSlicer.

Dodatek nie kopiuje profili drukarek do siebie. Czyta je z zainstalowanego
Bambu Studio, dlatego są zgodne z wersją programu, w którym otworzysz
projekt. Bez instalacji nadal powstają profile do importu i lista ustawień.
"""

import os
import sys

from .jezyk import T
from .sciezki import nazwa_pliku, wczytaj_json, zapisz_json

DRUKARKA = "Bambu Lab X2D"
_POMIN = {"type", "name", "from", "instantiation", "inherits", "include", "setting_id", "filament_id", "description",
          "compatible_printers", "compatible_prints", "renamed_from", "is_custom_defined", "version"}
# Typowy profil procesu producenta dla dyszy; na nim opierają się nasze zmiany.
_PROCESY = {0.2: "0.10mm Standard @BBL X2D 0.2 nozzle", 0.4: "0.20mm Standard @BBL X2D",
            0.6: "0.30mm Standard @BBL X2D 0.6 nozzle", 0.8: "0.40mm Standard @BBL X2D 0.8 nozzle"}


class BrakProfili(RuntimeError):
    """Nie znaleziono profili Bambu Studio albo nie ma w nich tej drukarki."""


def mozliwe_katalogi():
    dom = os.path.expanduser("~")
    ustawienia = os.environ.get("USZCZELKI_PROFILE_BBL")
    baza = {"win32": os.environ.get("APPDATA", ""), "darwin": os.path.join(dom, "Library", "Application Support")}
    glowny = baza.get(sys.platform, os.path.join(dom, ".config"))
    katalogi = [ustawienia] if ustawienia else []
    katalogi += [os.path.join(glowny, program, "system", "BBL") for program in ("BambuStudio", "BambuStudioBeta", "OrcaSlicer")]
    # Flatpak trzyma konfigurację w osobnym drzewie.
    katalogi += [os.path.join(dom, ".var", "app", *c) for c in
                 (("com.bambulab.BambuStudio", "config", "BambuStudio", "system", "BBL"),
                  ("io.github.softfever.OrcaSlicer", "config", "OrcaSlicer", "system", "BBL"))]
    return katalogi


def katalog_profili():
    """Pierwszy katalog, w którym jest profil wybranej drukarki."""
    for katalog in mozliwe_katalogi():
        if os.path.isfile(os.path.join(katalog, "machine", f"{DRUKARKA}.json")):
            return katalog
    return None


def _wczytaj(katalog, rodzaj, nazwa):
    """Profil z dziedziczeniem: najpierw rodzic, potem dołączone, na końcu własne."""
    sciezka = os.path.join(katalog, rodzaj, nazwa + ".json")
    if not os.path.isfile(sciezka):
        raise BrakProfili(T("W Bambu Studio nie ma profilu „{0}”.").format(nazwa))
    dane = wczytaj_json(sciezka)
    wynik = _wczytaj(katalog, rodzaj, dane["inherits"]) if dane.get("inherits") else {}
    for dolaczony in dane.get("include", []):
        wynik.update(_wczytaj(katalog, rodzaj, dolaczony))
    wynik.update(dane)
    return wynik


def nazwa_filamentu(profil_bambu, dysza, katalog=None):
    """Wariant profilu filamentu dla dyszy. Producent pomija dopisek dla
    dyszy domyślnej danego materiału, więc trzeba sprawdzić zgodność w pliku."""
    podstawa = f"{profil_bambu} @BBL X2D"
    dokladna = f"{podstawa} {dysza:g} nozzle"
    if not katalog:
        return dokladna
    for nazwa in (dokladna, podstawa):
        try:
            dane = _wczytaj(katalog, "filament", nazwa)
        except BrakProfili:
            continue
        if f"{DRUKARKA} {dysza:g} nozzle" in dane.get("compatible_printers", []):
            return nazwa
    raise BrakProfili(T("Bambu Studio nie ma profilu „{0}” dla X2D z dyszą {1:g} mm.").format(profil_bambu, dysza))


def ustawienia_projektu(druk, material, proces, filament, katalog=None):
    """Pełna konfiguracja projektu: profile producenta z naszymi zmianami."""
    katalog = katalog or katalog_profili()
    if not katalog:
        raise BrakProfili(T("Nie znaleziono profili Bambu Studio dla X2D. Uruchom Bambu Studio 02.09 lub nowsze choć raz na tym komputerze i dodaj "
                            "w nim drukarkę X2D."))
    maszyna = _wczytaj(katalog, "machine", f"{DRUKARKA} {druk.dysza:g} nozzle")
    profil_procesu = _wczytaj(katalog, "process", _PROCESY[druk.dysza])
    nazwa_f = nazwa_filamentu((material or {}).get("profil_bambu") or "Generic TPU", druk.dysza, katalog)
    profil_f = _wczytaj(katalog, "filament", nazwa_f)
    zmiany_p, zmiany_f = _dopasuj_ksztalt(proces, profil_procesu), _dopasuj_ksztalt(filament, profil_f)
    projekt = {**_bez_opisu(maszyna), **_bez_opisu(profil_f), **zmiany_f, **_bez_opisu(profil_procesu), **zmiany_p}
    projekt.update(_opis_projektu(maszyna, profil_procesu, profil_f, nazwa_f, zmiany_p, zmiany_f))
    return projekt


def _bez_opisu(profil):
    return {k: v for k, v in profil.items() if k not in _POMIN}


def _dopasuj_ksztalt(zmiany, profil):
    """X2D ma dwie głowice i kilka typów dysz, więc część ustawień to listy.
    Jedną wartość powielamy na całą listę i zapisujemy tylko prawdziwe różnice."""
    wynik = {}
    for klucz, wartosc in zmiany.items():
        obecna = profil.get(klucz)
        nowa = [wartosc] * len(obecna) if isinstance(obecna, list) else wartosc
        if nowa != obecna:
            wynik[klucz] = nowa
    return wynik


def _opis_projektu(maszyna, proces, filament, nazwa_filamentu_, zmiany_p, zmiany_f):
    warianty = filament.get("filament_extruder_variant", ["Direct Drive Standard"])
    return {
        "name": "project_settings", "from": "project", "version": "02.09.02.62",
        "printer_settings_id": maszyna["name"], "print_settings_id": proces["name"], "filament_settings_id": [nazwa_filamentu_],
        "filament_ids": [filament.get("filament_id", "")], "filament_colour": ["#2B2B2B"],
        "inherits_group": ["", "", ""],
        "different_settings_to_system": [";".join(sorted(zmiany_p)), ";".join(sorted(zmiany_f)), ""],
        "filament_self_index": ["1"] * len(warianty),
        # Elastyczny filament podaje się do lewej dyszy głównej (napęd bezpośredni).
        "filament_map": ["1"], "filament_map_mode": "Manual", "nozzle_volume_type": ["Standard", "Standard"],
        "extruder_nozzle_stats": ["Standard#1", "Standard#1"],
        "curr_bed_type": "Textured PEI Plate",
    }


def profil_procesu(nazwa, druk, ustawienia):
    """Plik do „Importuj konfigurację” – zawiera tylko różnice od profilu producenta."""
    return {"type": "process", "name": nazwa, "from": "User", "inherits": _PROCESY[druk.dysza],
            "print_settings_id": nazwa, "version": "2.9.2.62", **{k: _do_listy(k, v) for k, v in ustawienia.items()}}


def profil_filamentu(nazwa, druk, material, ustawienia, katalog=None):
    bazowy = (material or {}).get("profil_bambu") or "Generic TPU"
    try:
        dziedziczy = nazwa_filamentu(bazowy, druk.dysza, katalog or katalog_profili())
    except BrakProfili:
        dziedziczy = f"{bazowy} @BBL X2D"
    return {"type": "filament", "name": nazwa, "from": "User", "inherits": dziedziczy, "filament_settings_id": [nazwa],
            "version": "2.9.2.62", **{k: [v] for k, v in ustawienia.items()}}


_LISTY_PROCESU = {"outer_wall_speed", "inner_wall_speed", "sparse_infill_speed", "internal_solid_infill_speed",
                  "top_surface_speed", "gap_infill_speed", "initial_layer_speed", "initial_layer_infill_speed"}


def _do_listy(klucz, wartosc):
    return [wartosc] * 6 if klucz in _LISTY_PROCESU else wartosc


def zapisz_profil(katalog, profil):
    sciezka = os.path.join(katalog, nazwa_pliku(profil["name"]) + ".json")
    zapisz_json(sciezka, profil)
    return sciezka
