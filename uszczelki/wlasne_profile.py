"""Przekroje użytkownika: ze szkicu, DXF lub SVG, zapisywane w bibliotece."""

import glob
import math
import os

from . import WERSJA_FORMATU
from .jezyk import T
from .kontur import BladGeometrii, Kontur, Luk, Odcinek, Przekroj, luk_przez_punkty, okrag, przesuniecie
from .sciezki import katalog_uzytkownika, nazwa_pliku, wczytaj_json, zapisz_json
from .technologia import sprawdz_geometrie

DOKLADNOSC_LUKOW = 0.005  # mm; tak zamieniamy krzywe B-sklejane na łuki


# --- Zamiana kształtu FreeCAD na przekrój ----------------------------------------

def z_ksztaltu(ksztalt, umiejscowienie=None):
    """Szkic → Przekroj: X szkicu to szerokość, Y to wysokość.

    Najniższy punkt trafia na podstawę, a środek szerokości na zero, więc
    nie trzeba rysować profilu dokładnie w początku układu.
    """
    import Part
    if umiejscowienie is not None:
        ksztalt = ksztalt.copy()
        ksztalt.Placement = umiejscowienie.inverse().multiply(ksztalt.Placement)
    if not ksztalt.Edges:
        raise BladGeometrii(T("Szkic przekroju jest pusty."))
    druty = [Part.Wire(g) for g in Part.sortEdges(ksztalt.Edges)]
    if not all(d.isClosed() for d in druty):
        raise BladGeometrii(T("Przekrój musi być zamknięty. W szkicu jest otwarty kontur."))
    kontury = sorted((_kontur_z_drutu(d) for d in druty), key=lambda k: -k.momenty().pole)
    return wysrodkowany(Przekroj(kontury[0], kontury[1:]))


def wysrodkowany(przekroj):
    u0, u1, v0, _ = przekroj.zakres()
    gotowy = przekroj.przeksztalc(przesuniecie(-(u0 + u1) / 2, -v0))
    sprawdz_geometrie(gotowy)
    return gotowy


def _kontur_z_drutu(drut):
    segmenty = []
    for krawedz in drut.OrderedEdges:
        segmenty.extend(_segmenty(krawedz))
    return Kontur(_w_jednym_kierunku(segmenty))


def _segmenty(krawedz):
    import Part
    krzywa = krawedz.Curve
    if isinstance(krzywa, (Part.Line, Part.LineSegment)):
        return [Odcinek(*(_uv(w.Point) for w in (krawedz.Vertexes[0], krawedz.Vertexes[-1])))]
    if isinstance(krzywa, Part.Circle):
        if krawedz.isClosed():
            return list(okrag(_uv(krzywa.Center), krzywa.Radius).segmenty)
        return [luk_przez_punkty(*(_uv(krawedz.valueAt(_t(krawedz, x))) for x in (0, 0.5, 1)))]
    if isinstance(krzywa, Part.Ellipse):
        return [_luk_elipsy(krawedz, krzywa)]
    luki = krzywa.toBSpline(krawedz.FirstParameter, krawedz.LastParameter).toBiArcs(DOKLADNOSC_LUKOW)
    return [s for luk in luki for s in _segmenty(luk.toShape())]


def _t(krawedz, x):
    return krawedz.FirstParameter + (krawedz.LastParameter - krawedz.FirstParameter) * x


def _uv(p):
    if abs(p.z) > 1e-4:
        raise BladGeometrii(T("Przekrój musi leżeć w płaszczyźnie szkicu."))
    return (p.x, p.y)


def _luk_elipsy(krawedz, krzywa):
    s = _uv(krzywa.Center)
    a, b = (_uv(krzywa.value(t)) for t in (0, math.pi / 2))
    return Luk(s, (a[0] - s[0], a[1] - s[1]), (b[0] - s[0], b[1] - s[1]), krawedz.FirstParameter, krawedz.LastParameter)


def _w_jednym_kierunku(segmenty):
    """Krawędzie szkicu mają dowolny zwrot; ustawia je w jeden obieg."""
    if len(segmenty) < 2:
        return segmenty
    pierwszy, drugi = segmenty[:2]
    konce = (drugi.punkt(0), drugi.punkt(1))
    if min(math.dist(pierwszy.punkt(1), k) for k in konce) > min(math.dist(pierwszy.punkt(0), k) for k in konce):
        pierwszy = pierwszy.odwroc()
    wynik = [pierwszy]
    for s in segmenty[1:]:
        poprzedni = wynik[-1].punkt(1)
        wynik.append(s if math.dist(poprzedni, s.punkt(0)) <= math.dist(poprzedni, s.punkt(1)) else s.odwroc())
    return wynik


def z_pliku(sciezka):
    """Import DXF lub SVG modułami FreeCAD przez ukryty dokument tymczasowy."""
    import FreeCAD as App
    import Part
    rozszerzenie = os.path.splitext(sciezka)[1].lower()
    if rozszerzenie not in (".dxf", ".svg"):
        raise BladGeometrii(T("Obsługiwane są pliki DXF i SVG."))
    czynny = App.ActiveDocument
    dokument = App.newDocument("UszczelkiImport", hidden=True, temp=True)
    # Importer DXF zakłada warstwy w dokumencie czynnym, a nie we wskazanym.
    App.setActiveDocument(dokument.Name)
    try:
        _wstaw(rozszerzenie, sciezka, dokument.Name)
        krawedzie = [k for o in dokument.Objects if hasattr(o, "Shape") and not o.Shape.isNull() for k in o.Shape.Edges]
        if not krawedzie:
            raise BladGeometrii(T("W pliku nie ma linii ani łuków."))
        return z_ksztaltu(Part.makeCompound(_bez_podwojnych(krawedzie)))
    finally:
        App.closeDocument(dokument.Name)
        if czynny:
            App.setActiveDocument(czynny.Name)


def _wstaw(rozszerzenie, sciezka, nazwa_dokumentu):
    if rozszerzenie == ".svg":
        import importSVG
        importSVG.insert(sciezka, nazwa_dokumentu)
        return
    import Import
    Import.readDXF(sciezka, nazwa_dokumentu)


def _bez_podwojnych(krawedzie):
    """Ściana i jej kontur niosą te same krawędzie – zostaje jedna."""
    widziane, wynik = set(), []
    for k in krawedzie:
        p = [k.valueAt(_t(k, x)) for x in (0, 0.5, 1)]
        skrajne = sorted((round(q.x, 4), round(q.y, 4)) for q in (p[0], p[2]))
        klucz = (*skrajne, round(p[1].x, 4), round(p[1].y, 4))
        if klucz not in widziane:
            widziane.add(klucz)
            wynik.append(k)
    return wynik


# --- Zapis w bibliotece ------------------------------------------------------------

def na_slownik(przekroj):
    return {"obrys": _zapisz_kontur(przekroj.obrys), "komory": [_zapisz_kontur(k) for k in przekroj.komory]}


def ze_slownika(dane):
    return Przekroj(_odczytaj_kontur(dane["obrys"]), [_odczytaj_kontur(k) for k in dane.get("komory", [])])


def _zapisz_kontur(kontur):
    return [{"odcinek": [*s.a, *s.b]} if isinstance(s, Odcinek) else {"luk": [*s.srodek, *s.a, *s.b, s.k0, s.k1]}
            for s in kontur.segmenty]


def _odczytaj_kontur(dane):
    segmenty = []
    for wpis in dane:
        if "odcinek" in wpis:
            x = wpis["odcinek"]
            segmenty.append(Odcinek(tuple(x[:2]), tuple(x[2:])))
        else:
            x = wpis["luk"]
            segmenty.append(Luk(tuple(x[:2]), tuple(x[2:4]), tuple(x[4:6]), x[6], x[7]))
    return Kontur(segmenty)


def katalog():
    return katalog_uzytkownika("przekroje")


def zapisz(nazwa, przekroj, opis=""):
    if not nazwa.strip():
        raise BladGeometrii(T("Podaj nazwę przekroju."))
    sciezka = os.path.join(katalog(), nazwa_pliku(nazwa) + ".json")
    zapisz_json(sciezka, {"format": WERSJA_FORMATU, "nazwa": nazwa, "opis": opis, **na_slownik(przekroj)})
    return sciezka


def wczytaj(nazwa):
    sciezka = os.path.join(katalog(), nazwa_pliku(nazwa) + ".json")
    if not os.path.isfile(sciezka):
        raise BladGeometrii(T("W bibliotece nie ma przekroju „{0}”.").format(nazwa))
    return ze_slownika(wczytaj_json(sciezka))


def lista():
    nazwy = []
    for sciezka in sorted(glob.glob(os.path.join(katalog(), "*.json"))):
        try:
            nazwy.append(wczytaj_json(sciezka)["nazwa"])
        except (ValueError, KeyError, OSError):
            continue
    return nazwy


def usun(nazwa):
    sciezka = os.path.join(katalog(), nazwa_pliku(nazwa) + ".json")
    if os.path.exists(sciezka):
        os.remove(sciezka)
