"""Druk FDM: dysza, ścieżka, struktura wnętrza i kontrola drukowalności.

Progi liczymy ze szerokości ścieżki i wysokości warstwy, a nie z jednej
stałej: warga 0,8 mm to dwie ścieżki z dyszy 0,4, ale tylko jedna z 0,8.
Progi oznaczone jako wytyczne dodatku nie pochodzą z normy; służą
za punkt startowy i mają swoje próbki w generatorze próbek.
"""

import math
from dataclasses import dataclass

from .jezyk import T
from .kontur import BladGeometrii, najmniejsza_grubosc, przesuniecie, samoprzeciecie, skalowanie
from .materialy import czy_za_twardy, dysza_dozwolona
from .uwagi import blad, informacja, liczba, ostrzezenie

# dysza: (szerokość ścieżki, typowa warstwa, najmniejsza, największa warstwa) – profile X2D z Bambu Studio 02.09.02
DYSZE = {0.2: (0.22, 0.10, 0.08, 0.12), 0.4: (0.42, 0.20, 0.08, 0.28), 0.6: (0.62, 0.30, 0.18, 0.42),
         0.8: (0.82, 0.40, 0.24, 0.56)}

SZCZELNA, GABCZASTA, KOMOROWA, WZMOCNIONA, HYBRYDOWA = ("szczelna", "miękka z wypełnieniem", "komorowa", "wzmocniona",
                                                        "hybrydowa")
ODWROCONY = "Do druku przekrój jest odwrócony: strona robocza leży na stole."
DLUGI_MOSTEK = 3.0  # mm, wytyczna dodatku dla elastycznych filamentów
STRUKTURY = (SZCZELNA, GABCZASTA, KOMOROWA, WZMOCNIONA, HYBRYDOWA)
OPISY_STRUKTUR = {
    SZCZELNA: "Pełny materiał z ciągłych obrysów biegnących wzdłuż uszczelki. Najmniej pustek i najmniej dróg przecieku.",
    GABCZASTA: "Zamknięta powłoka i rzadkie wypełnienie w środku. Mięknie, ale to nie jest pianka: pustki są duże i połączone.",
    KOMOROWA: "Puste komory zapisane w geometrii; ścianki drukowane jak w strukturze szczelnej.",
    WZMOCNIONA: "Jak szczelna, z cieńszą warstwą i temperaturą bliżej górnej granicy, żeby warstwy lepiej się zgrzały.",
    HYBRYDOWA: "Pełna podstawa i miękka reszta przekroju. W pliku 3MF podstawę wydziela osobny obszar z własnymi ustawieniami.",
}


@dataclass(frozen=True)
class Druk:
    """Komplet ustawień technologicznych jednej uszczelki."""
    dysza: float = 0.4
    warstwa: float = 0.2
    struktura: str = SZCZELNA
    obrysy: int = 2            # dla struktur z wypełnieniem
    wypelnienie: float = 15.0  # % dla struktur z wypełnieniem
    kat_nawisu: float = 50.0   # od pionu

    @property
    def sciezka(self):
        return DYSZE[self.dysza][0]


def najblizsza_dysza(srednica):
    return min(DYSZE, key=lambda d: abs(d - srednica))


def dobierz_warstwe(dysza, warstwa):
    """Sprowadza warstwę do zakresu dyszy; zero oznacza wartość typową."""
    _, typowa, najmniejsza, najwieksza = DYSZE[dysza]
    return min(max(warstwa, najmniejsza), najwieksza) if warstwa > 0 else typowa


def minimalna_grubosc(druk, pozioma, zalecana=False):
    """Najmniejsza (lub zalecana) grubość elementu.

    Element pionowy, np. warga, składa się ze ścieżek obok siebie,
    a poziomy, np. dno komory, z warstw jedna na drugiej.
    """
    if pozioma:
        return druk.sciezka * (2 if zalecana else 1)
    return druk.warstwa * (5 if zalecana else 2)


def smuklosc_graniczna(material):
    """Wytyczna dodatku: jak wysoka może być cienka ścianka, zanim zacznie
    się giąć pod dyszą. Miększy filament ugina się wcześniej."""
    cyfry = "".join(z for z in str((material or {}).get("twardosc", "")) if z.isdigit())
    twardosc = int(cyfry) if cyfry else 95
    return 8.0 if twardosc >= 95 else 6.0 if twardosc >= 85 else 4.0


# --- Położenie do druku ------------------------------------------------------

def odwroc_do_druku(przekroj):
    """Czy przekrój lepiej wydrukować stroną roboczą do stołu.

    Decyduje szerokość płaskiego styku: bez niego trzeba podpór,
    a na powierzchni uszczelniającej zostają ich ślady. Przekrój, który stoi
    sam, zostaje jak jest, jeżeli po odwróceniu zacząłby zwisać.
    """
    odbity = _odbity(przekroj)
    if odbity.szerokosc_podstawy() <= przekroj.szerokosc_podstawy() + 1e-6:
        return False
    return not _stoi_bez_podpor(przekroj) or _stoi_bez_podpor(odbity)


def _stoi_bez_podpor(przekroj):
    druk = Druk()
    return szerokosc_styku(przekroj, druk.warstwa) >= 3 * druk.sciezka and all(n.mostek for n in nawisy(przekroj, druk))


def _odbity(przekroj):
    return przekroj.przeksztalc(skalowanie(1, -1)).przeksztalc(przesuniecie(0, przekroj.zakres()[3]))


def przekroj_do_druku(przekroj):
    return _odbity(przekroj) if odwroc_do_druku(przekroj) else przekroj


@dataclass(frozen=True)
class Nawis:
    rozpietosc: float
    wysokosc: float
    kat: float      # od pionu
    mostek: bool    # podparty z obu stron, więc drukuje się bez podpory


def nawisy(przekroj, druk):
    """Fragmenty zwrócone w dół bardziej stromo, niż pozwala kąt nawisu."""
    wynik = []
    for nr, kontur in enumerate(przekroj.kontury()):
        krawedzie = list(_krawedzie(kontur, nr > 0))
        ciag = []
        for i, (a, b) in enumerate(krawedzie):
            kat = _kat_od_pionu(a, b)
            if kat > druk.kat_nawisu and max(a[1], b[1]) > druk.warstwa:
                ciag.append((i, a, b, kat))
            elif ciag:
                wynik.append(_zbierz_nawis(ciag, krawedzie))
                ciag = []
        if ciag:
            wynik.append(_zbierz_nawis(ciag, krawedzie))
    # Występ niewiele szerszy od ścieżki utrzyma się na poprzedniej warstwie.
    return [n for n in wynik if n.rozpietosc > 1.25 * druk.sciezka]


def _krawedzie(kontur, komora):
    """Krawędzie obiegane tak, by materiał był po lewej stronie.

    Zaczynamy od najwyższego punktu, żeby żaden nawis nie został
    podzielony na początek i koniec listy.
    """
    punkty = kontur.lamana()
    if komora:
        punkty = punkty[::-1]
    start = max(range(len(punkty)), key=lambda i: punkty[i][1] if not komora else -punkty[i][1])
    punkty = punkty[start:] + punkty[:start]
    return zip(punkty, punkty[1:] + punkty[:1])


def _kat_od_pionu(a, b):
    """Kąt nawisu; 0 dla ściany pionowej, 90 dla poziomego spodu, ujemny dla wierzchu."""
    dl = math.dist(a, b)
    return math.degrees(math.asin(max(-1.0, min(1.0, (b[0] - a[0]) / dl)))) if dl > 1e-9 else 0.0


def _zbierz_nawis(ciag, krawedzie):
    us = [p[0] for _, a, b, _ in ciag for p in (a, b)]
    vs = [p[1] for _, a, b, _ in ciag for p in (a, b)]
    przed = krawedzie[ciag[0][0] - 1]
    po = krawedzie[(ciag[-1][0] + 1) % len(krawedzie)]
    # Mostek ma po obu stronach ściankę schodzącą w dół.
    mostek = przed[0][1] < przed[1][1] - 1e-9 and po[1][1] < po[0][1] - 1e-9
    return Nawis(max(us) - min(us), min(vs), max(k for *_, k in ciag), mostek)


def szerokosc_styku(przekroj, warstwa):
    """Szerokość pierwszej warstwy: płaskie dno albo cięciwa łuku na jej wysokości."""
    dol = przekroj.zakres()[2] + warstwa * 0.5
    przeciecia = []
    p = przekroj.obrys.lamana()
    for a, b in zip(p, p[1:] + p[:1]):
        if (a[1] > dol) != (b[1] > dol):
            przeciecia.append(a[0] + (b[0] - a[0]) * (dol - a[1]) / (b[1] - a[1]))
    przeciecia.sort()
    return sum(q - r for r, q in zip(przeciecia[::2], przeciecia[1::2]))


def liczba_ciaglych_obrysow(przekroj, druk):
    """Ile ścieżek mieści się w najszerszym miejscu przekroju."""
    return max(1, int(przekroj.szerokosc() / druk.sciezka))


# --- Kontrola ----------------------------------------------------------------

def sprawdz_geometrie(przekroj):
    """Błędy, z którymi nie wolno budować bryły."""
    punkt = samoprzeciecie(przekroj)
    if punkt:
        raise BladGeometrii(T("Kontur przecina sam siebie w pobliżu ({0}; {1}) mm. Zmniejsz pochylenie, promienie albo liczbę elementów.").format(
            liczba(punkt[0]), liczba(punkt[1])))
    grubosc = najmniejsza_grubosc(przekroj)
    if grubosc and grubosc.wartosc < 0.05:
        raise BladGeometrii(T("Ścianka ma praktycznie zerową grubość."))
    return grubosc


def kontrola_druku(przekroj, druk, material=None, warga=None, warga_osiowa=False):
    """Ostrzeżenia technologiczne dla przekroju w położeniu do druku.

    `warga_osiowa`: warga z jednej ścieżki to zamysł, a nie przeoczenie.
    """
    p = przekroj_do_druku(przekroj)
    uwagi = (_kontrola_wargi_osiowej(warga, druk) if warga_osiowa else _kontrola_grubosci(p, druk)) + _kontrola_wargi(warga, druk, material) + _kontrola_nawisow(p, druk)
    uwagi += _kontrola_styku(p, druk) + _kontrola_materialu(material, druk) + _kontrola_struktury(p, druk)
    if odwroc_do_druku(przekroj):
        uwagi.append(informacja(T(ODWROCONY)))
    return uwagi


def _kontrola_grubosci(p, druk):
    g = najmniejsza_grubosc(p)
    if not g:
        return []
    pozioma, grubosc = g.przewaznie_pozioma(), g.w_druku()
    minimum, zalecana = minimalna_grubosc(druk, pozioma), minimalna_grubosc(druk, pozioma, True)
    miara = T("ścieżki {0} mm").format(liczba(druk.sciezka)) if pozioma else T("warstwy {0} mm").format(liczba(druk.warstwa))
    if grubosc < minimum - 0.005:
        return [blad(T("Najcieńsze miejsce ma {0} mm, mniej niż {1} mm wynikające ze {2}. Program tnący je pominie. Pogrub je albo wybierz "
                       "mniejszą dyszę.").format(liczba(grubosc), liczba(minimum), miara))]
    if grubosc < zalecana - 0.02:
        return [ostrzezenie(T("Najcieńsze miejsce ma {0} mm. Przy tej dyszy lepiej co najmniej {1} mm: pojedyncza ścieżka lub warstwa łatwo "
                              "przecieka i pęka.").format(liczba(grubosc), liczba(zalecana)))]
    return []


def _kontrola_wargi_osiowej(warga, druk):
    """Grubości znamy z parametrów. Pomiar z konturu trafiałby
    w zaokrąglony czubek i zgłaszał błąd, którego nie ma."""
    grubosc, _, podstawa = warga
    najcienszy, minimum = min(grubosc, podstawa), minimalna_grubosc(druk, True)
    if najcienszy < minimum - 0.005:
        return [blad(T("Warga albo podstawa ma {0} mm, a ścieżka dyszy {1} mm ma {2} mm. Program tnący ją pominie. Pogrub ją albo wybierz mniejszą "
                       "dyszę.").format(liczba(najcienszy), liczba(druk.dysza), liczba(minimum)))]
    if grubosc >= minimalna_grubosc(druk, True, True) - 0.02:
        return []
    return [informacja(T("Warga ma {0} mm, czyli jedną ścieżkę dookoła, i dlatego jest miękka. Drukuj z suchego filamentu i obejrzyj ją pod "
                         "światło: nie może mieć dziur.").format(liczba(grubosc)))]


def _kontrola_wargi(warga, druk, material):
    if not warga:
        return []
    smuklosc, granica = warga[1] / warga[0], smuklosc_graniczna(material)
    if smuklosc <= granica:
        return []
    return [ostrzezenie(T("Warga jest {0} raza dłuższa niż grubsza (wytyczna dodatku: do {1} dla tego materiału). Może się giąć pod dyszą – pogrub "
                          "ją, skróć albo drukuj wolniej.").format(liczba(smuklosc, 1), liczba(granica)))]


def _kontrola_nawisow(p, druk):
    znalezione = nawisy(p, druk)
    return _uwagi_o_mostkach([n for n in znalezione if n.mostek]) + _uwagi_o_nawisach([n for n in znalezione if not n.mostek])


def _uwagi_o_mostkach(mostki):
    if not mostki:
        return []
    najdluzszy = max(n.rozpietosc for n in mostki)
    opis = T("Strop bez podparcia w środku ma {0} mm szerokości").format(liczba(najdluzszy, 1))
    if najdluzszy <= DLUGI_MOSTEK:
        return [informacja(T("{0} – krótki mostek, drukuje się bez podpory.").format(opis))]
    return [ostrzezenie(T("{0}. Elastyczny filament na takim mostku opada; kształt „kropla” albo dach dwuspadowy zamyka się bez "
                          "mostkowania.").format(opis))]


def _uwagi_o_nawisach(nawisy_wolne):
    if not nawisy_wolne:
        return []
    n = max(nawisy_wolne, key=lambda x: x.rozpietosc)
    return [ostrzezenie(T("Nawis {0} mm o nachyleniu {1}° od pionu, na wysokości {2} mm. Potrzebna podpora, spłaszczenie spodu albo inny przekrój.").format(
        liczba(n.rozpietosc, 1), liczba(n.kat, 0), liczba(n.wysokosc, 1)))]


def _kontrola_styku(p, druk):
    styk = szerokosc_styku(p, druk.warstwa)
    if styk >= 3 * druk.sciezka:
        return []
    return [ostrzezenie(T("Pierwsza warstwa ma tylko {0} mm szerokości. Użyj obrzeża albo spłaszczenia spodu, żeby pierścień nie odkleił się od "
                          "stołu.").format(liczba(styk)))]


def _kontrola_materialu(material, druk):
    if not material:
        return []
    uwagi = []
    if czy_za_twardy(material):
        uwagi.append(ostrzezenie(T("„{0}” ma twardość w skali D i prawie się nie ściska. Nadaje się na ograniczniki i osłony, nie na uszczelkę.").format(
            material['nazwa'])))
    if not dysza_dozwolona(material, druk.dysza):
        uwagi.append(blad(T("Producent nie dopuszcza dyszy {0} mm dla „{1}” (dozwolone: {2} mm).").format(
            liczba(druk.dysza), material['nazwa'], material['dysze'].replace(';', ', ').replace('.', ','))))
    return uwagi


def _kontrola_struktury(p, druk):
    if druk.struktura not in (GABCZASTA, HYBRYDOWA):
        return []
    wnetrze = min(p.szerokosc(), p.wysokosc()) - 2 * druk.obrysy * druk.sciezka
    if wnetrze < 3 * druk.sciezka:
        return [ostrzezenie(T("Między obrysami prawie nie ma miejsca na wypełnienie, więc wydruk i tak będzie pełny. Zmniejsz liczbę obrysów, "
                              "dyszę albo użyj profilu komorowego."))]
    return []


# --- Ustawienia programu tnącego ----------------------------------------------

def predkosc_zewnetrzna(material):
    """Ostrożna prędkość obrysu: karta materiału albo 40 mm/s (wytyczna dodatku)."""
    return int(min((material or {}).get("predkosc") or 40, 40))


def ustawienia_procesu(druk, przekroj, material=None, obrzeze=False):
    """Ustawienia w nazwach Bambu Studio i OrcaSlicer (jednostki: mm, mm/s, %).

    `obrzeze`: wysoki i wąski wydruk potrafi się przewrócić pod dyszą, choć
    jego przekrój stoi na dość szerokiej podstawie.
    """
    pelna = druk.struktura in (SZCZELNA, KOMOROWA, WZMOCNIONA)
    warstwa = _warstwa_struktury(druk)
    ustawienia = _wspolne_ustawienia(druk, warstwa, predkosc_zewnetrzna(material))
    if pelna:
        ustawienia.update(_pelne_wnetrze(druk, przekroj))
    else:
        ustawienia.update(_rzadkie_wnetrze(druk, warstwa))
    if obrzeze or szerokosc_styku(przekroj_do_druku(przekroj), warstwa) < 3 * druk.sciezka:
        ustawienia.update(brim_type="outer_and_inner", brim_width="3")
    return ustawienia


def _warstwa_struktury(druk):
    if druk.struktura != WZMOCNIONA:
        return druk.warstwa
    return max(DYSZE[druk.dysza][2], round(druk.warstwa * 0.75, 2))


def _wspolne_ustawienia(druk, warstwa, predkosc):
    sciezka = liczba_ustawienia(druk.sciezka)
    return {
        "layer_height": liczba_ustawienia(warstwa), "line_width": sciezka, "outer_wall_line_width": sciezka,
        "inner_wall_line_width": sciezka, "sparse_infill_line_width": sciezka, "internal_solid_infill_line_width": sciezka,
        "top_surface_line_width": sciezka,
        # Arachne zmienia szerokość ścieżek i domyka je w pętle; tryb klasyczny
        # wypełnia resztki krótkimi kreskami, a każda kreska to dwa końce.
        "wall_generator": "arachne",
        "outer_wall_speed": str(predkosc), "inner_wall_speed": str(predkosc), "sparse_infill_speed": str(predkosc),
        "internal_solid_infill_speed": str(predkosc), "top_surface_speed": str(predkosc), "gap_infill_speed": str(predkosc),
        "initial_layer_speed": "20", "initial_layer_infill_speed": "20",
        # Szew skośny rozkłada początek i koniec pętli na 10 mm, zamiast
        # zostawiać jeden rowek przez całą wysokość uszczelki.
        "seam_position": "aligned", "seam_slope_type": "all", "seam_slope_min_length": "10",
        "reduce_crossing_wall": "1", "enable_support": "0", "enable_prime_tower": "0",
        "top_surface_pattern": "concentric", "bottom_surface_pattern": "concentric",
        "internal_solid_infill_pattern": "concentric",
        # Wszystkie obrysy także na górze; jeden obrys oddałby stronę roboczą
        # wypełnieniu. Bambu Studio i OrcaSlicer nazywają to różnie.
        "top_one_wall_type": "not apply", "only_one_wall_top": "0",
    }


def _pelne_wnetrze(druk, przekroj):
    # Tyle pętli, by wypełniły przekrój bez osobnego wypełnienia.
    obrysy = math.ceil(przekroj.szerokosc() / 2 / druk.sciezka) + 1
    return {"wall_loops": str(obrysy), "sparse_infill_density": "100%", "sparse_infill_pattern": "concentric",
            "infill_wall_overlap": "25%", "top_shell_layers": "5", "bottom_shell_layers": "4"}


def _rzadkie_wnetrze(druk, warstwa):
    # Zamknięta powłoka góra–dół co najmniej 0,8 mm, inaczej wypełnienie prześwituje i cieknie.
    warstwy = str(max(4, math.ceil(0.8 / warstwa)))
    return {"wall_loops": str(druk.obrysy), "sparse_infill_density": f"{round(druk.wypelnienie)}%",
            "sparse_infill_pattern": "gyroid", "infill_wall_overlap": "25%", "top_shell_layers": warstwy,
            "bottom_shell_layers": warstwy}


def ustawienia_strefy_podstawy(druk, przekroj):
    """Nadpisania dla obszaru podstawy w strukturze hybrydowej."""
    pelne = _pelne_wnetrze(druk, przekroj)
    return {k: pelne[k] for k in ("wall_loops", "sparse_infill_density", "sparse_infill_pattern")}


def ustawienia_filamentu(druk, material):
    """Tylko to, co wiadomo z karty; reszta zostaje z profilu programu tnącego."""
    material = material or {}
    wynik = {}
    temperatura = _temperatura(druk, material)
    if temperatura:
        wynik.update(nozzle_temperature=str(round(temperatura)), nozzle_temperature_initial_layer=str(round(temperatura)))
    if material.get("przeplyw"):
        wynik["filament_max_volumetric_speed"] = liczba_ustawienia(material["przeplyw"])
    if material.get("gestosc"):
        wynik["filament_density"] = liczba_ustawienia(material["gestosc"])
    return wynik


def _temperatura(druk, material):
    zalecana, gora = material.get("temperatura_dyszy"), material.get("temperatura_maks")
    if druk.struktura == WZMOCNIONA and zalecana and gora:
        return min(zalecana + 5, gora)
    return zalecana


def liczba_ustawienia(x):
    return f"{x:.3f}".rstrip("0").rstrip(".")


# Nazwy ustawień PrusaSlicera; wartości przeliczamy tylko tam, gdzie zapis jest inny.
_PRUSA = {
    "layer_height": "layer_height", "line_width": "extrusion_width", "outer_wall_line_width": "external_perimeter_extrusion_width",
    "inner_wall_line_width": "perimeter_extrusion_width", "sparse_infill_line_width": "infill_extrusion_width",
    "internal_solid_infill_line_width": "solid_infill_extrusion_width", "top_surface_line_width": "top_infill_extrusion_width",
    "wall_generator": "perimeter_generator", "outer_wall_speed": "external_perimeter_speed", "inner_wall_speed": "perimeter_speed",
    "sparse_infill_speed": "infill_speed", "internal_solid_infill_speed": "solid_infill_speed", "top_surface_speed": "top_solid_infill_speed",
    "gap_infill_speed": "gap_fill_speed", "initial_layer_speed": "first_layer_speed", "seam_position": "seam_position",
    "reduce_crossing_wall": "avoid_crossing_perimeters", "top_surface_pattern": "top_fill_pattern",
    "bottom_surface_pattern": "bottom_fill_pattern", "wall_loops": "perimeters", "sparse_infill_density": "fill_density",
    "sparse_infill_pattern": "fill_pattern", "infill_wall_overlap": "infill_overlap", "top_shell_layers": "top_solid_layers",
    "bottom_shell_layers": "bottom_solid_layers", "brim_width": "brim_width", "nozzle_temperature": "temperature",
    "nozzle_temperature_initial_layer": "first_layer_temperature", "filament_max_volumetric_speed": "filament_max_volumetric_speed",
    "filament_density": "filament_density",
}


def ustawienia_prusa(ustawienia):
    wynik = {_PRUSA[k]: v for k, v in ustawienia.items() if k in _PRUSA}
    if "layer_height" in wynik:
        # Bez tego PrusaSlicer daje pierwszej warstwie 0,35 mm i niski pierścień wychodzi za wysoki.
        wynik["first_layer_height"] = liczba_ustawienia(max(0.2, float(wynik["layer_height"])))
    if ustawienia.get("brim_type") == "outer_and_inner":
        wynik["brim_type"] = "outer_and_inner"
    if wynik.get("fill_density") == "100%":
        # PrusaSlicer przyjmuje przy 100% tylko wybrane wzory; koncentryczny do nich należy.
        wynik["fill_pattern"] = "concentric"
    return wynik
