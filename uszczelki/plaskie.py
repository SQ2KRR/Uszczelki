"""Uszczelki płaskie: obrys, otwory, wypukłe linie, strefy i kołki."""

import math

import FreeCAD as App
import Part

from . import kontury as kon
from .bryly import sprawdzona, wzdluz_sciezki
from .jezyk import T
from .kontur import BladGeometrii, Kontur, Luk, Odcinek, Przekroj
from .plaskie_opis import NA_OKREGU, PARAMETRY, RODZAJE, W_NAROZACH, WLASNE, czytaj_liste
from .uwagi import blad, informacja, liczba, ostrzezenie

V = App.Vector
ZACHODZENIE = 0.2  # mm; wypukłość wchodzi w płytkę, żeby połączenie miało wspólną objętość


def zbuduj(w, obrys=None, otwory_z_modelu=()):
    """Zwraca (bryła, uwagi). `obrys`: gotowy Part.Wire dla konturu z modelu."""
    zewnetrzny = kon.odsun(obrys, -w.cofniecie) if obrys else kon.kontur(w.ksztalt_obrysu, w.dlugosc, w.szerokosc,
                                                                       w.promien_narozy, w.liczba_bokow)
    if obrys and w.promien_narozy > 0:
        zewnetrzny = kon.zaokraglij_naroza(zewnetrzny, w.promien_narozy)
    wewnetrzny = kon.odsun(zewnetrzny, -w.szerokosc_pasa) if w.szerokosc_pasa > 0 else None
    otwory = [(x, y, d + w.naddatek_otworow) for x, y, d in [*otwory_z_ukladu(w), *otwory_z_modelu]]
    bryla = _plytka(zewnetrzny, wewnetrzny, w.grubosc)
    dodatki = _strefa(w, wewnetrzny) + _linie(w, zewnetrzny, wewnetrzny) + _pierscienie_otworow(w, otwory) + _kolki(w, zewnetrzny)
    if dodatki:
        bryla = bryla.fuse(dodatki).removeSplitter()
    uwagi = kontrola_otworow(otwory, zewnetrzny, wewnetrzny)
    if otwory:
        wysoko = bryla.BoundBox.ZMax + 2
        bryla = bryla.cut([Part.makeCylinder(d / 2, wysoko, V(x, y, -1)) for x, y, d in otwory])
    return sprawdzona(bryla), uwagi


def _plytka(zewnetrzny, wewnetrzny, grubosc):
    druty = [zewnetrzny] + ([wewnetrzny] if wewnetrzny else [])
    return Part.Face(druty, "Part::FaceMakerBullseye").extrude(V(0, 0, grubosc))


def otwory_z_ukladu(w):
    if w.uklad_otworow == W_NAROZACH:
        return [(sx * w.rozstaw_x / 2, sy * w.rozstaw_y / 2, w.srednica_otworow)
                for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    if w.uklad_otworow == NA_OKREGU:
        r = w.srednica_rozstawu / 2
        katy = [math.radians(w.kat_otworow + 360 * i / w.liczba_otworow) for i in range(w.liczba_otworow)]
        return [(r * math.cos(k), r * math.sin(k), w.srednica_otworow) for k in katy]
    return czytaj_liste(w.lista_otworow) if w.uklad_otworow == WLASNE else []


def _strefa(w, wewnetrzny):
    if not wewnetrzny or w.szerokosc_strefy <= 0:
        return []
    if w.szerokosc_strefy >= w.szerokosc_pasa:
        raise BladGeometrii(T("Grubsza strefa musi być węższa niż pas uszczelki."))
    return [_plytka(kon.odsun(wewnetrzny, w.szerokosc_strefy), wewnetrzny, w.grubosc + w.dodatek_strefy)]


def _linie(w, zewnetrzny, wewnetrzny):
    if w.liczba_linii < 1:
        return []
    wolne = w.szerokosc_pasa if wewnetrzny else min(kon.gabaryt(zewnetrzny)) / 2
    if w.liczba_linii * w.szerokosc_linii > wolne:
        raise BladGeometrii(T("Wypukłe linie nie mieszczą się na pasie uszczelki."))
    przekroj = _przekroj_linii(w)
    return [wzdluz_sciezki(przekroj, _droga_linii(w, zewnetrzny, o)).translated(V(0, 0, w.grubosc - ZACHODZENIE))
            for o in _odleglosci_linii(w, wolne)]


def _droga_linii(w, zewnetrzny, odleglosc):
    # Odsunięcie większe od promienia naroża daje ostry róg, a linia
    # prowadzona po ostrym rogu przecina samą siebie.
    return kon.zaokraglij_naroza(kon.odsun(zewnetrzny, -odleglosc), w.szerokosc_linii / 2 + 0.4)


def _odleglosci_linii(w, wolne):
    """Odległości linii od krawędzi zewnętrznej."""
    if w.polozenie_linii > 0:
        # Linie przy otworze środkowym omijają śruby leżące bliżej brzegu.
        return [wolne - w.polozenie_linii - i * w.szerokosc_linii * 1.6 for i in range(w.liczba_linii)]
    return [wolne * (i + 0.5) / w.liczba_linii for i in range(w.liczba_linii)]


def _przekroj_linii(w):
    b, z, h = w.szerokosc_linii / 2, ZACHODZENIE, w.wysokosc_linii
    return Przekroj(Kontur([Odcinek((-b, 0.0), (b, 0.0)), Odcinek((b, 0.0), (b, z)),
                            Luk((0.0, z), (b, 0.0), (0.0, h), 0.0, math.pi), Odcinek((-b, z), (-b, 0.0))]))


def _pierscienie_otworow(w, otwory):
    if not w.linie_wokol_otworow:
        return []
    przekroj = _przekroj_linii(w)
    wynik = []
    for x, y, d in otwory:
        sciezka = Part.Wire(Part.makeCircle(d / 2 + w.szerokosc_linii * 0.9, V(x, y, 0), V(0, 0, 1)))
        wynik.append(wzdluz_sciezki(przekroj, sciezka).translated(V(0, 0, w.grubosc - ZACHODZENIE)))
    return wynik


def _kolki(w, zewnetrzny):
    if w.liczba_kolkow < 1:
        return []
    from .bryly import punkty_na_sciezce
    odsuniecie = w.szerokosc_pasa / 2 if w.szerokosc_pasa > 0 else w.srednica_kolka * 1.5
    linia = kon.odsun(zewnetrzny, -odsuniecie)
    r, h = w.srednica_kolka / 2, w.wysokosc_kolka
    # Stożkowy czubek ułatwia trafienie w otwór pokrywy.
    return [Part.makeCylinder(r, w.grubosc + h * 0.6, p).fuse(Part.makeCone(r, r * 0.7, h * 0.4, p + V(0, 0, w.grubosc + h * 0.6)))
            for p, _ in punkty_na_sciezce(linia, w.liczba_kolkow)]


def kontrola_otworow(otwory, zewnetrzny, wewnetrzny):
    """Mierzy materiał między otworami i krawędziami."""
    uwagi = []
    for x, y, d in otwory:
        krawedz = Part.makeCircle(d / 2, V(x, y, 0), V(0, 0, 1))
        if not _calkiem_w_materiale(x, y, d, zewnetrzny, wewnetrzny):
            uwagi.append(blad(T("Otwór {0} mm w ({1}; {2}) wychodzi poza materiał uszczelki.").format(liczba(d), liczba(x), liczba(y))))
            continue
        mostek = min(krawedz.distToShape(dr)[0] for dr in (zewnetrzny, wewnetrzny) if dr)
        if mostek < 1.2:
            uwagi.append(ostrzezenie(T("Przy otworze w ({0}; {1}) zostaje tylko {2} mm materiału.").format(liczba(x), liczba(y), liczba(mostek))))
    if len(otwory) > 1:
        uwagi += _kontrola_par(otwory)
    return uwagi


def _calkiem_w_materiale(x, y, d, zewnetrzny, wewnetrzny):
    krawedz = Part.makeCircle(d / 2, V(x, y, 0), V(0, 0, 1))
    druty = [zewnetrzny] + ([wewnetrzny] if wewnetrzny else [])
    material = Part.Face(druty, "Part::FaceMakerBullseye")
    return material.isInside(V(x, y, 0), 1e-6, True) and all(krawedz.distToShape(dr)[0] > 1e-6 for dr in druty)


def _kontrola_par(otwory):
    for i, (x1, y1, d1) in enumerate(otwory):
        for x2, y2, d2 in otwory[i + 1:]:
            if math.hypot(x1 - x2, y1 - y2) < (d1 + d2) / 2:
                return [blad(T("Dwa otwory nachodzą na siebie."))]
    return []


def tuleje(w, otwory, zgniot):
    """Sztywne tuleje dystansowe: po ściśnięciu uszczelki śruba opiera się na nich."""
    if w.naddatek_otworow < 1.6:
        raise BladGeometrii(T("Tuleja potrzebuje naddatku otworów co najmniej 1,6 mm (ścianka 0,6 mm i luz)."))
    wysokosc = w.grubosc * (1 - zgniot / 100)
    bryly = []
    for x, y, d in otwory:
        zewn, wewn = (d + w.naddatek_otworow - 0.4) / 2, d / 2
        bryly.append(Part.makeCylinder(zewn, wysokosc, V(x, y, 0)).cut(Part.makeCylinder(wewn, wysokosc, V(x, y, 0))))
    return bryly


def uwaga_o_docisku(w):
    if w.liczba_linii == 0 and w.szerokosc_pasa > 5:
        return [informacja(T("Szeroka, płaska uszczelka z TPU wymaga dużej siły śrub. Wypukła linia albo węższy pas zmniejszą ją."))]
    return []


__all__ = ["NA_OKREGU", "PARAMETRY", "RODZAJE", "WLASNE", "W_NAROZACH", "czytaj_liste", "kontrola_otworow", "otwory_z_ukladu", "tuleje",
           "uwaga_o_docisku", "zbuduj"]
