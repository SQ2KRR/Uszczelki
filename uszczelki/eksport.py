"""Zapis uszczelek do plików: STEP, STL, 3MF, profile i karta ustawień."""

import math
import os

import MeshPart
import Part

from . import bambu, plik_3mf
from . import technologia as tech
from .jezyk import T, przecinek
from .kontur import BladGeometrii
from .uwagi import liczba

# Odchyłka 0,01 mm jest dużo poniżej dokładności druku. Kąt 12° pilnuje
# małych promieni na wargach; mniejszy dawał setki tysięcy trójkątów.
DOKLADNOSCI = ((0.01, math.radians(12)), (0.02, math.radians(12)), (0.005, math.radians(8)))


def siatka(bryla):
    """Zamknięta siatka bryły; próbuje kilku dokładności, bo pojedyncza
    potrafi zostawić szparę na stycznych powierzchniach."""
    for odchylka, kat in DOKLADNOSCI:
        s = MeshPart.meshFromShape(Shape=bryla, LinearDeflection=odchylka, AngularDeflection=kat, Relative=False)
        if s.isSolid() and not s.hasNonManifolds():
            return s
    raise BladGeometrii(T("Nie udało się utworzyć szczelnej siatki. Zapisz bryłę jako STEP."))


def czesc(nazwa, bryla, ustawienia=None):
    s = siatka(bryla)
    wierzcholki, trojkaty = s.Topology
    return plik_3mf.Czesc(nazwa, [tuple(w) for w in wierzcholki], [tuple(t) for t in trojkaty], dict(ustawienia or {}))


def zapisz_step(sciezka, bryly):
    Part.makeCompound(bryly).exportStep(sciezka)
    return sciezka


def zapisz_stl(sciezka, bryly):
    import Mesh
    razem = Mesh.Mesh()
    for bryla in bryly:
        razem.addMesh(siatka(bryla))
    razem.write(sciezka)
    return sciezka


def rozstaw(obiekty, szerokosc=256.0, glebokosc=256.0, odstep=5.0):
    """Układa obiekty rzędami na stole, największe z tyłu."""
    kolejnosc = sorted(obiekty, key=lambda o: -_gabaryt(o)[3])
    x, y, rzad, zajete = odstep, odstep, 0.0, []
    for o in kolejnosc:
        x0, y0, szer, gleb = _gabaryt(o)
        if x + szer > szerokosc - odstep and x > odstep:
            x, y, rzad = odstep, y + rzad + odstep, 0.0
        zajete.append((o, x - x0, y - y0))
        x, rzad = x + szer + odstep, max(rzad, gleb)
    wysokosc = y + rzad
    if wysokosc > glebokosc or max(_gabaryt(o)[2] for o in obiekty) > szerokosc:
        raise BladGeometrii(T("Obiekty nie mieszczą się na stole {0:.0f} × {1:.0f} mm.").format(szerokosc, glebokosc))
    _wysrodkuj(zajete, szerokosc, glebokosc)
    return obiekty


def _gabaryt(o):
    xs, ys = [w[0] for w in o.czesc.wierzcholki], [w[1] for w in o.czesc.wierzcholki]
    return min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)


def _wysrodkuj(zajete, szerokosc, glebokosc):
    prawy = max(x + sum(_gabaryt(o)[::2]) for o, x, _ in zajete)
    lewy = min(x + _gabaryt(o)[0] for o, x, _ in zajete)
    gora = max(y + _gabaryt(o)[1] + _gabaryt(o)[3] for o, _, y in zajete)
    dol = min(y + _gabaryt(o)[1] for o, _, y in zajete)
    dx, dy = (szerokosc - lewy - prawy) / 2, (glebokosc - dol - gora) / 2
    for o, x, y in zajete:
        o.x, o.y = x + dx, y + dy


def zapisz_3mf(sciezka, obiekty):
    return plik_3mf.zapisz(sciezka, rozstaw(obiekty))


def zapisz_projekt_bambu(sciezka, obiekty, druk, material, ustawienia_procesu, katalog=None):
    """Projekt z ustawieniami; wymaga profili zainstalowanego Bambu Studio."""
    ustawienia = bambu.ustawienia_projektu(druk, material, ustawienia_procesu, tech.ustawienia_filamentu(druk, material), katalog)
    return plik_3mf.zapisz(sciezka, rozstaw(obiekty), ustawienia)


def zapisz_profile(katalog, nazwa, druk, material, ustawienia_procesu):
    """Profile do importu w Bambu Studio/OrcaSlicer i zestaw dla PrusaSlicera."""
    filament = tech.ustawienia_filamentu(druk, material)
    pliki = [bambu.zapisz_profil(katalog, bambu.profil_procesu(f"{nazwa} proces", druk, ustawienia_procesu)),
             bambu.zapisz_profil(katalog, bambu.profil_filamentu(f"{nazwa} filament", druk, material, filament))]
    pliki.append(_zapisz_ini(os.path.join(katalog, f"{nazwa} PrusaSlicer.ini"), druk, {**ustawienia_procesu, **filament}))
    return pliki


def _zapisz_ini(sciezka, druk, ustawienia):
    wartosci = {**tech.ustawienia_prusa(ustawienia), "nozzle_diameter": f"{druk.dysza:g}"}
    with open(sciezka, "w", encoding="utf-8") as plik:
        plik.write(T("# Uszczelki: wczytaj przez Plik → Importuj → Importuj konfigurację") + "\n")
        plik.writelines(f"{k} = {v}\n" for k, v in sorted(wartosci.items()))
    return sciezka


NAZWY_USTAWIEN = {
    "layer_height": "Wysokość warstwy [mm]", "line_width": "Szerokość ścieżki [mm]", "wall_generator": "Generator obrysów",
    "wall_loops": "Liczba obrysów", "sparse_infill_density": "Gęstość wypełnienia", "sparse_infill_pattern": "Wzór wypełnienia",
    "internal_solid_infill_pattern": "Wzór wypełnienia pełnego", "top_surface_pattern": "Wzór górnej powierzchni",
    "bottom_surface_pattern": "Wzór dolnej powierzchni", "infill_wall_overlap": "Nakładanie wypełnienia na obrys",
    "top_shell_layers": "Warstwy pełne u góry", "bottom_shell_layers": "Warstwy pełne u dołu",
    "outer_wall_speed": "Prędkość obrysu zewnętrznego [mm/s]", "inner_wall_speed": "Prędkość obrysów wewnętrznych [mm/s]",
    "initial_layer_speed": "Prędkość pierwszej warstwy [mm/s]", "seam_position": "Położenie szwu", "seam_slope_type": "Szew skośny",
    "seam_slope_min_length": "Długość szwu skośnego [mm]", "reduce_crossing_wall": "Omijanie obrysów przy przejazdach",
    "brim_type": "Obrzeże", "brim_width": "Szerokość obrzeża [mm]", "enable_support": "Podpory",
    "nozzle_temperature": "Temperatura dyszy [°C]", "filament_max_volumetric_speed": "Maksymalny przepływ [mm³/s]",
    "filament_density": "Gęstość [g/cm³]",
}
_NAZWY_WARTOSCI = {"arachne": "Arachne", "concentric": "koncentryczny", "gyroid": "gyroid", "aligned": "wyrównany", "random": "losowe", "all": "obrysy zewnętrzne i wewnętrzne",
                   "outer_and_inner": "zewnętrzne i wewnętrzne"}
_TAK_NIE = {"reduce_crossing_wall", "enable_support"}


def lista_ustawien(ustawienia):
    """[(nazwa, wartość, klucz)] do przepisania ręcznie w programie tnącym."""
    wynik = []
    for klucz, nazwa in NAZWY_USTAWIEN.items():
        if klucz not in ustawienia:
            continue
        wartosc = str(ustawienia[klucz])
        if klucz in _TAK_NIE:
            wartosc = "tak" if wartosc == "1" else "nie"
        wynik.append((T(nazwa), T(_NAZWY_WARTOSCI.get(wartosc)) or T(przecinek(wartosc)), klucz))
    return wynik


def opis_masy(bryla, material, struktura):
    """Masa z objętości; dla rzadkiego wnętrza tylko górna granica."""
    gestosc = (material or {}).get("gestosc")
    if not gestosc:
        return T("brak gęstości w profilu materiału")
    masa = bryla.Volume * gestosc / 1000
    wzor = T("najwyżej {0} g") if struktura in (tech.GABCZASTA, tech.HYBRYDOWA) else T("{0} g")
    return wzor.format(liczba(masa, 2))
