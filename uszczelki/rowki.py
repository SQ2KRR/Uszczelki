"""Narzędzia do wycinania rowków i gniazd oraz elementy współpracujące.

Rowek powstaje jako osobna bryła narzędziowa. Odejmuje się ją operacją
Part::Cut, więc oryginał zostaje w dokumencie i można cofnąć zmianę.
"""

import math

import FreeCAD as App
import Part

from .bryly import pierscien, przesunieta, sprawdzona, wzdluz_sciezki
from .jezyk import T
from .kontur import BladGeometrii, Przekroj, Przeksztalcenie, przesuniecie, zaokraglona_lamana
from .kontury import odsun, pas
from .obliczenia import OSIOWA, W_OTWORZE, W_WALKU, dlugosc_fazy
from .parametry import KAT, Parametr, tak_nie, wybor
from .uklad import DO_SRODKA, NA_ZEWNATRZ, ustaw_przekroj

V = App.Vector
PROSTOKATNY, ZAOKRAGLONY, JASKOLCZY, POLJASKOLCZY = ("prostokątny", "z zaokrąglonym dnem", "jaskółczy ogon", "półjaskółczy ogon")
KSZTALTY = (PROSTOKATNY, ZAOKRAGLONY, JASKOLCZY, POLJASKOLCZY)
WYSTAWANIE = 1.0  # mm ponad powierzchnię, żeby odejmowanie nie zostawiło błony

PARAMETRY = (
    wybor("ksztalt_rowka", "Kształt rowka", KSZTALTY, "Jaskółczy ogon ma zwężony wlot i trzyma uszczelkę przy otwartej pokrywie."),
    Parametr("promien_dna", "Promień dna", 0.3, "Zaokrąglenie dolnych naroży rowka.", 0, 20),
    Parametr("faza_krawedzi", "Faza krawędzi wlotu", 0.3, "Ścięcie ostrej krawędzi, która mogłaby przeciąć uszczelkę.", 0, 10),
    Parametr("luz_szerokosci", "Luz szerokości rowka", 0.0, "Naddatek szerokości na niedokładność druku.", -2, 10, zaawansowany=True),
    Parametr("luz_glebokosci", "Luz głębokości rowka", 0.0, "Naddatek głębokości. Zmniejsza zgniot.", -2, 10, zaawansowany=True),
    Parametr("kat_ogona", "Pochylenie ścianek ogona", 24.0, "Kąt ścianek rowka jaskółczego od pionu.", 5, 45, KAT, zaawansowany=True),
    tak_nie("faza_montazowa", "Faza wejściowa na końcu wałka lub otworu", False, "Dodaje do narzędzia stożkowe ścięcie krawędzi, "
            "które nie przytnie uszczelki przy wsuwaniu."),
    Parametr("odleglosc_konca", "Odległość rowka od końca", 8.0, "Od środka rowka do końca wałka albo otworu.", 1, 1000, zaawansowany=True),
)


def przekroj_rowka(ksztalt, szerokosc, glebokosc, promien=0.0, faza=0.0, kat=24.0, wlot=0.0):
    """Przekrój narzędzia: dno na v = 0, powierzchnia na v = głębokość."""
    b, t, f = szerokosc / 2, glebokosc, min(faza, glebokosc * 0.4)
    if t <= 0.05:
        raise BladGeometrii(T("Rowek nie ma głębokości. Zmniejsz zgniot, szczelinę albo wybierz wyższy przekrój."))
    if ksztalt in (JASKOLCZY, POLJASKOLCZY):
        return _przekroj_ogona(ksztalt, b, t, promien, kat, wlot)
    r = min(b, t) * 0.98 if ksztalt == ZAOKRAGLONY else promien
    punkty = [(-b, 0, r), (b, 0, r), (b, t - f, 0), (b + f, t, 0), (b + f, t + WYSTAWANIE, 0),
              (-b - f, t + WYSTAWANIE, 0), (-b - f, t, 0), (-b, t - f, 0)]
    return Przekroj(zaokraglona_lamana(punkty)[0])


def _przekroj_ogona(ksztalt, b, t, promien, kat, wlot):
    """Szerokość wlotu jest zadana, a dno rozszerza się pod zadanym kątem."""
    przyrost, w = t * math.tan(math.radians(kat)), (wlot or 1.6 * b) / 2
    prawa = w + przyrost
    lewa = -w if ksztalt == POLJASKOLCZY else -prawa
    punkty = [(lewa, 0, promien), (prawa, 0, promien), (w, t, 0), (w, t + WYSTAWANIE, 0), (-w, t + WYSTAWANIE, 0), (-w, t, 0)]
    return Przekroj(zaokraglona_lamana(punkty)[0])


def narzedzie(projekt, w, sciezka=None):
    """Bryła do odjęcia dla uszczelki opisanej w `projekt`."""
    z = projekt.zabudowa
    if projekt.bezstykowy:
        return negatyw_labiryntu(projekt, sciezka)
    if z.rodzaj not in (OSIOWA, W_WALKU, W_OTWORZE):
        raise BladGeometrii(T("Uszczelka bez zabudowy nie ma rowka. Wybierz zabudowę czołową, na wałku albo w otworze."))
    glebokosc = z.glebokosc + w.luz_glebokosci
    # Wlot ogona o 8% węższy od uszczelki: trzyma ją, a miękki przekrój jeszcze przejdzie.
    wlot = projekt.przekroj.szerokosc() * 0.92
    p = przekroj_rowka(w.ksztalt_rowka, z.szerokosc + w.luz_szerokosci, glebokosc, w.promien_dna, w.faza_krawedzi, w.kat_ogona, wlot)
    if z.rodzaj == OSIOWA:
        return _rowek_czolowy(p, projekt, sciezka, glebokosc)
    return _rowek_promieniowy(p, projekt, w, glebokosc)


def _rowek_czolowy(p, projekt, sciezka, glebokosc):
    if sciezka is None:
        sciezka = Part.Wire(Part.makeCircle(projekt.promien + sum(projekt.przekroj.zakres()[:2]) / 2))
    return przesunieta(wzdluz_sciezki(p, sciezka), V(0, 0, -glebokosc))


def _rowek_promieniowy(p, projekt, w, glebokosc):
    z = projekt.zabudowa
    na_walku = z.rodzaj == W_WALKU
    promien = z.promien_dna + (w.luz_glebokosci * (-1 if na_walku else 1))
    ustawiony = ustaw_przekroj(p, NA_ZEWNATRZ if na_walku else DO_SRODKA, promien)
    polowa = (ustawiony.zakres()[3] - ustawiony.zakres()[2]) / 2
    bryla = przesunieta(pierscien(ustawiony), V(0, 0, -polowa))
    if not w.faza_montazowa:
        return bryla
    return Part.makeCompound([bryla, faza_wejsciowa(projekt, w.odleglosc_konca)])


def faza_wejsciowa(projekt, odleglosc):
    """Stożkowe ścięcie 15° na końcu wałka albo otworu (Trelleborg B.2.7)."""
    z, grubosc = projekt.zabudowa, projekt.przekroj.wysokosc()
    dlugosc = dlugosc_fazy(grubosc, 15)
    skos = dlugosc * math.tan(math.radians(15))
    dol, gora = odleglosc - dlugosc, odleglosc + 0.01
    if z.rodzaj == W_WALKU:
        r = projekt.w.srednica_walka / 2
        punkty = [(r, dol, 0), (r + 1, dol, 0), (r + 1, gora, 0), (r - skos, gora, 0)]
    else:
        r = projekt.w.srednica_otworu / 2
        punkty = [(r, dol, 0), (r + skos, gora, 0), (max(r - 1, 0.1), gora, 0), (max(r - 1, 0.1), dol, 0)]
    return pierscien(Przekroj(zaokraglona_lamana(punkty)[0]))


# --- Labirynt ----------------------------------------------------------------

def negatyw_labiryntu(projekt, sciezka=None):
    """Rowki w części nad pierścieniem, w które z luzem wchodzą jego zęby."""
    w = projekt.wartosci_przekroju
    luz = w.luz_labiryntu
    podzialka, glebokosc = 2 * (w.grubosc_zeba + luz), w.wysokosc - w.grubosc_podstawy
    p = przekroj_rowka(PROSTOKATNY, w.grubosc_zeba + 2 * luz, glebokosc)
    # Zęby patrzą w górę, więc dno rowka jest u góry: odbijamy przekrój.
    p = p.przeksztalc(Przeksztalcenie(m22=-1, t2=w.wysokosc + luz))
    bryly = []
    for i in range(w.liczba_zebow):
        u = (i - (w.liczba_zebow - 1) / 2) * podzialka
        droga = Part.Wire(Part.makeCircle(projekt.promien + u)) if sciezka is None else _odsunieta(sciezka, u)
        dol = p.zakres()[2]
        # `wzdluz_sciezki` kładzie spód przekroju na zerze ścieżki, stąd powrót na wysokość.
        bryly.append(przesunieta(wzdluz_sciezki(p.przeksztalc(przesuniecie(0, -dol)), droga), V(0, 0, dol)))
    return Part.makeCompound(bryly)


def _odsunieta(sciezka, u):
    return odsun(sciezka, u) if u else sciezka


# --- Elementy współpracujące ---------------------------------------------------

def gniazdo_przepustu(srednica_otworu, grubosc_scianki, faza=0.4):
    """Otwór pod przepust z załamaną krawędzią po obu stronach."""
    r, g = srednica_otworu / 2, grubosc_scianki
    punkty = [(0, -1, 0), (r + faza, -1, 0), (r + faza, 0, 0), (r, faza, 0), (r, g - faza, 0), (r + faza, g, 0), (r + faza, g + 1, 0), (0, g + 1, 0)]
    d = Part.makePolygon([V(x, 0, y) for x, y, _ in punkty + punkty[:1]])
    bryla = Part.Face(d).revolve(V(), V(0, 0, 1), 360)
    return sprawdzona(bryla if bryla.Volume > 0 else bryla.reversed())


def czesci_pokazowe(projekt, w, sciezka=None):
    """Wycinki części współpracujących do podglądu złożenia: (dolna, górna)."""
    z = projekt.zabudowa
    if projekt.bezstykowy:
        return _pokaz_labiryntu(projekt, sciezka)
    if z.rodzaj == OSIOWA:
        return _pokaz_czolowy(projekt, w, sciezka)
    zapas, wys = max(4.0, z.szerokosc), max(3 * z.szerokosc, 10.0)
    r_w, r_o = projekt.w.srednica_walka / 2, projekt.w.srednica_otworu / 2
    walek = Part.makeCylinder(r_w, wys, V(0, 0, -wys / 2))
    tuleja = Part.makeCylinder(r_o + zapas, wys, V(0, 0, -wys / 2)).cut(Part.makeCylinder(r_o, wys, V(0, 0, -wys / 2)))
    rowek = narzedzie(projekt, w, sciezka)
    return (walek.cut(rowek), tuleja) if z.rodzaj == W_WALKU else (walek, tuleja.cut(rowek))


def _pokaz_labiryntu(projekt, sciezka):
    w = projekt.wartosci_przekroju
    obrys = _obrys_pokazu(projekt, sciezka, projekt.przekroj.szerokosc() / 2 + 2)
    dolna = obrys.extrude(V(0, 0, -3))
    gorna = obrys.extrude(V(0, 0, w.wysokosc - w.grubosc_podstawy + 3)).translated(V(0, 0, w.grubosc_podstawy + w.luz_labiryntu))
    return dolna, gorna.cut(negatyw_labiryntu(projekt, sciezka))


def _obrys_pokazu(projekt, sciezka, zapas):
    if sciezka is None:
        sciezka = Part.Wire(Part.makeCircle(projekt.promien + sum(projekt.przekroj.zakres()[:2]) / 2))
    return pas(sciezka, zapas)


def _pokaz_czolowy(projekt, w, sciezka):
    z = projekt.zabudowa
    obrys = _obrys_pokazu(projekt, sciezka, z.szerokosc / 2 + 4)
    dolna = obrys.extrude(V(0, 0, -(z.glebokosc + 3))).cut(narzedzie(projekt, w, sciezka))
    gorna = obrys.extrude(V(0, 0, 3)).translated(V(0, 0, z.szczelina))
    return dolna, gorna
