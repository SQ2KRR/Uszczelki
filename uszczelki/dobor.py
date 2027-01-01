"""Dobór uszczelki z pomiarów suwmiarką.

Użytkownik zna wymiary swojej części, a nie wymiary przekroju. Każdy
przypadek zamienia kilka pomiarów na rodzaj uszczelki i komplet jej
parametrów. Dalej obiekt zachowuje się jak każdy inny i można go poprawić.
"""

import math
from dataclasses import dataclass, field, replace

from . import korek_gwintowany, nakladki, pierscienie, przyssawki
from . import obliczenia as obl
from . import technologia as tech
from . import warga_osiowa as warga
from .jezyk import T
from .kontur import BladGeometrii
from .parametry import Parametr, wartosci, wybor
from .przekroje import rodzaj
from .uklad import ODCINEK, OKRAG, PROSTOKAT, W_GORE
from .uwagi import liczba

LEKKI, NORMALNY, MOCNY = "lekki", "normalny", "mocny"
MIEKKA, O_RING, PROFIL_D, KOMOROWY = "warga (miękka)", "O-ring drukowany (twardy)", "profil D", "komorowy (miękki)"
DOBIERZ = "dobierz"
LUZ_BOCZNY = 0.2      # mm między pierścieniem a ściankami rowka
WCISK = 0.35          # mm ugięcia wargi przy docisku normalnym
MIEKKA_DLUGOSC = 1.35  # mm; krótsza warga z jednej ścieżki rozciąga się u nasady o ponad 15%
_MNOZNIK = {LEKKI: 0.7, NORMALNY: 1.0, MOCNY: 1.35}
_ZGNIOT = {LEKKI: 13.0, NORMALNY: 18.0, MOCNY: 25.0}
# Sznury O-ringów, które zwykle są w sklepach, mm.
SZNURY = (1.0, 1.5, 1.78, 2.0, 2.5, 2.62, 3.0, 3.5, 3.53, 4.0, 5.0, 5.33, 6.0, 6.99, 8.0)


@dataclass
class Dobor:
    kod: str
    parametry: dict
    opis: list = field(default_factory=list)


@dataclass(frozen=True)
class Przypadek:
    kod: str
    nazwa: str
    opis: str
    parametry: tuple
    funkcja: object


def dobierz(kod, pomiary=None, dysza=0.4):
    """Zwraca `Dobor` dla pomiarów w słowniku; braki uzupełnia przykładowymi."""
    if kod not in PRZYPADKI:
        raise BladGeometrii(T("Nieznany przypadek doboru: {0}. Dostępne: {1}.").format(kod, ', '.join(PRZYPADKI)))
    przypadek, dysza = PRZYPADKI[kod], tech.najblizsza_dysza(dysza)
    wynik = przypadek.funkcja(wartosci(przypadek.parametry, pomiary), tech.Druk(dysza))
    wynik.parametry["dysza"] = f"{dysza:g}".replace(".", ",")
    return wynik


# --- Pierścień w rowku między dwiema powierzchniami walcowymi ----------------------

@dataclass(frozen=True)
class _Miejsce:
    """Rowek i szczelina, liczone na promieniu."""
    glebokosc: float
    szerokosc: float
    szczelina: float

    @property
    def wolne(self):
        return self.glebokosc + self.szczelina


def _na_szyjce(w, druk):
    if not w.dno_rowka < w.srednica_szyjki < w.srednica_czapki:
        raise BladGeometrii(T("Średnice muszą rosnąć: dno rowka, szyjka, wnętrze czapki. Sprawdź, czy nie są zamienione."))
    m = _Miejsce((w.srednica_szyjki - w.dno_rowka) / 2, w.szerokosc_rowka, (w.srednica_czapki - w.srednica_szyjki) / 2)
    return _promieniowa(m, w, druk, w.dno_rowka, {
        "zabudowa": obl.W_WALKU, "srednica_walka": w.srednica_szyjki, "srednica_otworu": w.srednica_czapki, "naciag": 1.5})


def _w_otworze(w, druk):
    if not w.srednica_walka < w.srednica_otworu < w.dno_rowka_otworu:
        raise BladGeometrii(T("Średnice muszą rosnąć: wałek, otwór, dno rowka. Sprawdź, czy nie są zamienione."))
    m = _Miejsce((w.dno_rowka_otworu - w.srednica_otworu) / 2, w.szerokosc_rowka, (w.srednica_otworu - w.srednica_walka) / 2)
    return _promieniowa(m, w, druk, w.srednica_walka, {
        "zabudowa": obl.W_OTWORZE, "srednica_walka": w.srednica_walka, "srednica_otworu": w.srednica_otworu, "naciag": 0.5})


def _promieniowa(m, w, druk, srednica_wewnetrzna, wspolne):
    budowa = _wymiary_wargi if w.rodzaj_pierscienia == MIEKKA else _wymiary_o_ringu
    kod, wymiary, opis = budowa(m, w, druk)
    kupny = _kupny_o_ring(m, srednica_wewnetrzna)
    return Dobor(kod, {**wspolne, "ksztalt_drogi": "okrąg", "glebokosc_rowka": round(m.glebokosc, 4), "szerokosc_rowka": m.szerokosc,
                       "bez_rowka": False, **wymiary}, opis + ([kupny] if kupny else []))


def _wymiary_wargi(m, w, druk):
    warstwa = _warstwa(druk, m.szerokosc)
    szerokosc = _w_warstwach(m.szerokosc - LUZ_BOCZNY, warstwa)
    nasada = max(0.45, 2 * warstwa)
    uklad = _uklad_warg(szerokosc, nasada) if w.uklad_warg == DOBIERZ else w.uklad_warg
    if szerokosc < _szerokosc_na(uklad, warga.NAJKROTSZA, nasada) - 1e-6:
        raise BladGeometrii(T("Układ „{0}” potrzebuje rowka o szerokości co najmniej {1} mm, a rowek ma {2} mm.").format(
            T(uklad), liczba(_szerokosc_na(uklad, warga.NAJKROTSZA, nasada) + LUZ_BOCZNY, 1), liczba(m.szerokosc)))
    grubosc = _grubosc_wargi(szerokosc, nasada, uklad, druk)
    obrysy = _obrysy_podstawy(m.wolne - grubosc, druk)
    # Czapka przesunięta w bok o cały luz nadal ma dotykać wargi z drugiej strony.
    wcisk = max(WCISK, m.szczelina + 0.05) * _MNOZNIK[w.docisk]
    wymiary = {"szerokosc": szerokosc, "wysokosc": round(m.wolne + wcisk, 2), "uklad_warg": uklad, "grubosc_wargi": grubosc,
               "grubosc_podstawy": round(obrysy * druk.sciezka, 2), "grubosc_nasady": round(nasada, 2),
               "szczelina_wargi": round(0.6 * druk.sciezka, 2), "warstwa": warstwa}
    opis = [T("Miejsce na uszczelkę: {0} × {1} mm. Podstawa: {2} × ścieżka dyszy, warga {3} mm, ugięcie około {4} mm.").format(
        liczba(m.wolne), liczba(m.szerokosc), obrysy, liczba(grubosc), liczba(wcisk)),
            T("Wydruk ma {0} warstw po {1} mm i nie potrzebuje podpór.").format(
            round(szerokosc / warstwa), liczba(warstwa))]
    if uklad == warga.JEDNA:
        opis.append(T("Dwie miękkie wargi zmieszczą się w rowku od {0} mm.").format(
            liczba(_szerokosc_na(warga.DWIE, MIEKKA_DLUGOSC, nasada) + LUZ_BOCZNY, 1)))
    return "wargowy_osiowy", wymiary, opis


def _warstwa(druk, szerokosc):
    """Niski pierścień drukujemy cieńszą warstwą: pochyła warga jest gładsza."""
    return _cienka_warstwa(druk) if szerokosc < 4 else tech.DYSZE[druk.dysza][1]


def _cienka_warstwa(druk):
    _, typowa, najmniejsza, _ = tech.DYSZE[druk.dysza]
    return max(najmniejsza, round(typowa * 0.75, 2))


def _w_warstwach(wymiar, warstwa):
    return round(math.floor(wymiar / warstwa + 1e-6) * warstwa, 3)


def _szerokosc_na(uklad, dlugosc, nasada):
    """Szerokość pierścienia, w której zmieszczą się wargi o danej długości."""
    n = warga.LICZBA[uklad]
    if uklad == warga.ROZCHYLONE:
        return 2 * dlugosc + nasada
    return n * (dlugosc + nasada) + (n - 1) * warga.ODSTEP_WARG


def _uklad_warg(szerokosc, nasada):
    return warga.DWIE if szerokosc >= _szerokosc_na(warga.DWIE, MIEKKA_DLUGOSC, nasada) - 1e-6 else warga.JEDNA


def _grubosc_wargi(szerokosc, nasada, uklad, druk):
    """Tyle ścieżek, żeby długa warga nie była wiotka: najwyżej 6 razy dłuższa niż grubsza."""
    n = warga.LICZBA[uklad]
    dlugosc = (szerokosc - nasada) / 2 if uklad == warga.ROZCHYLONE else (szerokosc - (n - 1) * warga.ODSTEP_WARG) / n - nasada
    pojedyncza = druk.sciezka * 1.07
    return round(pojedyncza * max(1, math.ceil(dlugosc / (6 * pojedyncza))), 2)


def _obrysy_podstawy(miejsce, druk):
    """Podstawa z całych ścieżek; pod wargą zostaje 0,5 mm, a w ciasnym rowku 0,3 mm."""
    for zapas in (0.5, 0.3):
        obrysy = math.floor((miejsce - zapas) / druk.sciezka + 1e-6)
        if obrysy >= 1:
            return obrysy
    raise BladGeometrii(T("Od dna rowka do drugiej części jest za ciasno na wargę z dyszy {0} mm: brakuje {1} mm. Weź mniejszą dyszę, pogłęb rowek "
                          "albo wybierz O-ring.").format(liczba(druk.dysza), liczba(druk.sciezka + 0.3 - miejsce)))


def _splaszczony(sznur):
    """O tyle ścięty spód daje pierwszą warstwę szerokości 0,6 sznura, a O-ring zostaje okrągły tam, gdzie uszczelnia."""
    return round(0.1 * sznur, 2)


def _o_ring(w, _druk):
    """Zwykły O-ring podany tak, jak w sklepie: średnica × grubość sznura."""
    d, sznur = w.srednica_oringu, w.grubosc_sznura
    wewnetrzna = d if w.mierzona_srednica == WEWNATRZ else d - 2 * sznur
    if wewnetrzna < sznur / 2:
        raise BladGeometrii(T("Sznur jest za gruby na tak mały pierścień. Zmniejsz grubość albo zwiększ średnicę."))
    parametry = {"srednica_przekroju": sznur, "splaszczenie": _splaszczony(sznur) if w.spod_oringu == SCIETY else 0.0}
    rowek = obl.dobierz_zabudowe(obl.OSIOWA, rodzaj("o_ring").buduj(parametry), _ZGNIOT[NORMALNY], 80, 0, 0)
    return Dobor("o_ring", {**parametry, "zabudowa": obl.SWOBODNA, "kierunek_swobodny": W_GORE, "ksztalt_drogi": OKRAG,
                            "wymiar_nadrzedny": "średnica wewnętrzna", "srednica": wewnetrzna}, [
        T("O-ring {0} × {1} mm, na zewnątrz {2} mm.").format(liczba(wewnetrzna), liczba(sznur), liczba(wewnetrzna + 2 * sznur)),
        T("Pasuje do niego rowek głęboki na {0} mm i szeroki na {1} mm.").format(liczba(rowek.glebokosc, 1), liczba(rowek.szerokosc, 1)),
        T("TPU jest dużo twardsze niż guma. Jeśli części schodzą się za ciężko, wybierz niżej przypadek ze swoim rowkiem i miękką uszczelkę.")])


def _wymiary_o_ringu(m, w, _druk, sciety=False):
    """`sciety`: spód leży na dnie rowka i na stole, więc można go spłaszczyć. Zgniot liczymy od wysokości, która zostaje."""
    zgniot, zostaje = _ZGNIOT[w.docisk], 0.9 if sciety else 1.0
    # Producenci każą zostawić w rowku co najmniej 15% wolnego miejsca.
    najwiekszy = min(math.sqrt(4 / math.pi * 0.84 * m.wolne * m.szerokosc), m.szerokosc - 0.1)
    sznur = round(min(m.wolne / (1 - zgniot / 100) / zostaje, najwiekszy), 2)
    faktyczny = (1 - m.wolne / (sznur * zostaje)) * 100
    if faktyczny < 8:
        raise BladGeometrii(T("Rowek {0} × {1} mm jest za wąski na O-ring: zgniot wyszedłby {2}%. Wybierz inny rodzaj.").format(
            liczba(m.szerokosc), liczba(m.wolne), liczba(max(0, faktyczny), 0)))
    return "o_ring", {"srednica_przekroju": sznur, "splaszczenie": _splaszczony(sznur) if sciety else 0.0}, [
        T("Sznur {0} mm, zgniot {1}%. Lity pierścień z TPU jest dużo twardszy niż gumowy. Jeśli części schodzą się za ciężko, wybierz rodzaj miękki.").format(
            liczba(sznur), liczba(faktyczny, 0))]


def _kupny_o_ring(m, srednica):
    """Gumowy O-ring, który pasuje do tego samego rowka, albo pusty napis."""
    pasuje = [d for d in SZNURY if 0.0999 <= 1 - m.wolne / d <= 0.30 and math.pi * d * d / 4 <= 0.85 * m.wolne * m.szerokosc]
    if not pasuje:
        return ""
    d = min(pasuje, key=lambda x: abs(1 - m.wolne / x - 0.18))
    return T("Do tego rowka pasuje też kupny O-ring NBR lub EPDM około {0} × {1} mm.").format(round(srednica / 1.01), liczba(d))


# --- Rowek w płaskiej powierzchni ------------------------------------------------

def _sciety_o_ring(m, w, druk):
    return _wymiary_o_ringu(m, w, druk, sciety=True)


def _czolowa(w, druk):
    if w.srednica_zewn_rowka - w.srednica_wewn_rowka < 1:
        raise BladGeometrii(T("Zewnętrzna średnica rowka musi być co najmniej o 1 mm większa od wewnętrznej."))
    m = _Miejsce(w.glebokosc_rowka_pokrywy, (w.srednica_zewn_rowka - w.srednica_wewn_rowka) / 2, w.szczelina_pokrywy)
    kod, wymiary, opis = {O_RING: _sciety_o_ring, PROFIL_D: _wymiary_d, KOMOROWY: _wymiary_komorowego}[w.rodzaj_czolowej](m, w, druk)
    return Dobor(kod, {"zabudowa": obl.OSIOWA, "ksztalt_drogi": "okrąg", "wymiar_nadrzedny": "średnica podziałowa",
                       "srednica": (w.srednica_wewn_rowka + w.srednica_zewn_rowka) / 2, "glebokosc_rowka": m.glebokosc,
                       "szerokosc_rowka": m.szerokosc, "szczelina": m.szczelina, "bez_rowka": False, **wymiary}, opis)


def _obwodowa(w, druk):
    """Rowek dookoła prostokątnej pokrywy. Uszczelka biegnie jego środkiem."""
    m = _Miejsce(w.glebokosc_rowka_pokrywy, w.szerokosc_rowka, w.szczelina_pokrywy)
    dlugosc, szerokosc = w.dlugosc_rowka - m.szerokosc, w.szerokosc_pokrywy - m.szerokosc
    kod, wymiary, opis = {PROFIL_D: _wymiary_d, O_RING: _sciety_o_ring, KOMOROWY: _wymiary_komorowego}[w.rodzaj_czolowej](m, w, druk)
    promien = w.promien_rowka - m.szerokosc / 2
    if promien < m.szerokosc / 2 + 0.1:
        raise BladGeometrii(T("Naroże rowka jest za ostre. Jego zewnętrzny promień musi mieć co najmniej {0} mm.").format(
            liczba(m.szerokosc + 0.1, 1)))
    if 2 * promien > min(dlugosc, szerokosc):
        raise BladGeometrii(T("Promień naroża jest większy niż połowa boku rowka. Zmniejsz promień."))
    return Dobor(kod, {"zabudowa": obl.OSIOWA, "ksztalt_drogi": PROSTOKAT, "dlugosc_konturu": dlugosc, "szerokosc_konturu": szerokosc,
                       "promien_konturu": round(promien, 2), "glebokosc_rowka": m.glebokosc, "szerokosc_rowka": m.szerokosc, "szczelina": m.szczelina,
                       "bez_rowka": False, **wymiary}, opis)


def _podkladka(w, _druk):
    if w.srednica_podkladki - w.otwor_podkladki < 2:
        raise BladGeometrii(T("Średnica zewnętrzna musi być większa od otworu co najmniej o 2 mm."))
    pas = (w.srednica_podkladki - w.otwor_podkladki) / 2
    linia = 1 if w.wypukla_linia == LINIA and pas >= 3 else 0
    return Dobor("plaska_okragla", {"ksztalt_obrysu": OKRAG, "dlugosc": w.srednica_podkladki, "szerokosc_pasa": round(pas, 3),
                                    "grubosc": w.grubosc_podkladki, "liczba_linii": linia}, [
        T("Podkładka {0} × {1} × {2} mm").format(liczba(w.otwor_podkladki), liczba(w.srednica_podkladki), liczba(w.grubosc_podkladki))
        + (T(" z wypukłą linią, która skupia nacisk.") if linia else T(". Pas jest za wąski na wypukłą linię.") if w.wypukla_linia == LINIA else ".")])


def _wymiary_d(m, w, _druk):
    wysokosc = m.wolne / (1 - _ZGNIOT[w.docisk] / 100)
    scianka = 0.25 * wysokosc
    srednia = scianka + math.pi / 4 * (wysokosc - scianka)  # pole profilu D podzielone przez szerokość
    szerokosc = min(0.8 * m.szerokosc * m.wolne / srednia, m.szerokosc - LUZ_BOCZNY)
    return "profil_d", {"szerokosc": round(szerokosc, 2), "wysokosc": round(wysokosc, 2), "wysokosc_scianki": round(scianka, 2)}, [
        T("Profil D {0} × {1} mm, zgniot {2}%, wypełnienie rowka do 80%.").format(liczba(szerokosc), liczba(wysokosc), liczba(_ZGNIOT[w.docisk], 0))]


def _wymiary_komorowego(m, w, druk):
    wysokosc, scianka = m.wolne / (1 - 1.3 * _ZGNIOT[w.docisk] / 100), _scianka_komory(druk)
    wymiary = {"wysokosc": round(wysokosc, 2), "grubosc_scianki": scianka, "grubosc_dna": scianka, "wysokosc_scianki": round(0.25 * wysokosc, 2)}
    najwezszy, szerokosc = 2 * scianka + 1, m.szerokosc - 2 * LUZ_BOCZNY
    if min(szerokosc, wysokosc) < najwezszy:
        raise BladGeometrii(T("Rowek jest za mały na profil z komorą: potrzeba co najmniej {0} mm w każdym kierunku. Wybierz profil D.").format(
            liczba(najwezszy)))
    komorowy = rodzaj("komorowy")
    while szerokosc - 0.1 >= najwezszy and komorowy.buduj({**wymiary, "szerokosc": szerokosc}).pole() > 0.83 * m.szerokosc * m.wolne:
        szerokosc -= 0.1
    return "komorowy", {**wymiary, "szerokosc": round(szerokosc, 2)}, [
        T("Pusty profil {0} × {1} mm ze ścianką {2} mm: duże ugięcie przy małym docisku.").format(
            liczba(szerokosc), liczba(wysokosc), liczba(scianka))]


def _scianka_komory(druk):
    """Dwie ścieżki w poziomie i pięć warstw w stropie; cieńszy strop przecieka."""
    return round(max(2 * druk.sciezka, 5 * druk.warstwa), 2)


# --- Krawędź blachy i przewód --------------------------------------------------------

def _krawedz(w, druk):
    scianka = round(max(3 * druk.sciezka, 0.5 * w.grubosc_blachy), 2)
    garb = w.dodatek_nakladki in (nakladki.GARB_GORA, nakladki.GARB_BOK)
    miekka = _scianka_komory(druk) if garb else round(2 * druk.sciezka, 2)
    parametry = {"zabudowa": obl.SWOBODNA, "kierunek_swobodny": "w górę", "ksztalt_drogi": ODCINEK, "dlugosc_konturu": w.dlugosc_tasmy,
                 # Lakier i pogrubiony pierwszy obrys zabierają z każdej strony po kilka setnych.
                 "grubosc_krawedzi_panelu": round(w.grubosc_blachy + 0.1, 2), "glebokosc_osadzenia": w.osadzenie, "grubosc_scianki": scianka,
                 "liczba_zadziorow": max(1, round(w.osadzenie / 3.5)), "dlugosc_zadzioru": round(min(0.6, 0.25 + 0.2 * w.grubosc_blachy), 2),
                 "dodatek_nakladki": w.dodatek_nakladki, "grubosc_garbu": miekka}
    if w.dodatek_nakladki != nakladki.BEZ:
        parametry["srednica_garbu"] = w.wielkosc_dodatku
    return Dobor("krawedziowy", parametry, [
        T("Szczelina {0} mm, ramiona {1} mm, część uszczelniająca {2} mm.").format(liczba(w.grubosc_blachy + 0.1), liczba(scianka), liczba(miekka)),
        T("Taśmę drukujesz prosto i wyginasz na krawędzi. Dla zamkniętego obwodu zmień „Kształt uszczelki” na prostokąt albo kontur z modelu.")])


def _przewod(w, _druk):
    kolnierz = round(w.otwor_sciany * 1.4 + 1, 1)
    parametry = {"srednica_otworu": w.otwor_sciany, "grubosc_scianki": w.grubosc_sciany, "srednica_kolnierza": kolnierz}
    if w.rodzaj_przepustu == ZASLEPKA:
        return Dobor("zaslepka", parametry, [T("Zaślepka otworu {0} mm z kołnierzem {1} mm.").format(liczba(w.otwor_sciany), liczba(kolnierz))])
    if w.rodzaj_przepustu == STOPNIOWANY:
        najwiekszy = round(min(w.srednica_kabla + 1, w.otwor_sciany - 2.4), 1)
        najmniejszy = round(max(1.5, w.srednica_kabla * 0.5), 1)
        if najwiekszy <= najmniejszy:
            raise BladGeometrii(T("Otwór w ścianie jest za mały na stożek dla tego przewodu. Potrzeba co najmniej 2,4 mm więcej niż ma przewód."))
        return Dobor("przepust_stopniowany", {**parametry, "srednica_najwieksza": najwiekszy, "srednica_najmniejsza": najmniejszy}, [
            T("Stożek na przewody od {0} do {1} mm. Utnij go nożem na stopniu trochę mniejszym od przewodu.").format(
                liczba(najmniejszy), liczba(najwiekszy))])
    if w.srednica_kabla > w.otwor_sciany - 1.6:
        raise BladGeometrii(T("Między przewodem i otworem musi zostać co najmniej 0,8 mm na stronę. Powiększ otwór."))
    return Dobor("przepust", {**parametry, "srednica_przewodu": w.srednica_kabla}, [
        T("Przepust obejmuje przewód z zaciskiem 10%. Kołnierz {0} mm.").format(liczba(kolnierz))])


# --- Otwór po dławiku ---------------------------------------------------------------------

_POLA_KORKA = ("gwint_korka", "srednica_gwintu", "skok_gwintu", "wersja_korka", "srednica_przewodu", "wyjscie_przewodu", "ksztalt_lba", "dlugosc_gwintu")
_LUZ_GWINTU = {LEKKI: 0.2, NORMALNY: 0.0, MOCNY: -0.2}


def _korek_dlawika(w, druk):
    zbedne = korek_gwintowany.niepotrzebne(vars(w))
    parametry = {nazwa: getattr(w, nazwa) for nazwa in _POLA_KORKA if nazwa not in zbedne}
    parametry.update(luz_gwintu=_LUZ_GWINTU[w.docisk], warstwa=_cienka_warstwa(druk))
    d = wartosci(korek_gwintowany.PARAMETRY, parametry)
    opis, skok = [_ile_wystaje(d)], korek_gwintowany.wymiary(d).gwint.skok
    if druk.sciezka > 0.45 * skok:
        opis.append(T("Zwoje co {0} mm są drobne dla dyszy {1} mm i mogą wyjść niepełne.").format(liczba(skok), liczba(druk.dysza)))
    return Dobor("korek_gwintowany", parametry, opis)


def _ile_wystaje(d):
    m, miejsce = korek_gwintowany.wymiary(d), korek_gwintowany.miejsce_na_przewod(d)
    if miejsce > m.leb:
        return T("Łeb wystaje ze ścianki {0} mm, a przewód potrzebuje przed nią {1} mm na łuk.").format(liczba(m.leb, 1), liczba(miejsce, 1))
    wzor = T("Wystaje ze ścianki {0} mm, razem z przewodem.") if m.kanal else T("Wystaje ze ścianki {0} mm.")
    return wzor.format(liczba(m.leb, 1))


# --- Rurki, wałki i przyssawki ------------------------------------------------------------

WLASNA = "inna (wpisz niżej)"
TYPOWE_RURKI = {"przewód hamulcowy 4,75 mm": 4.75, WLASNA: 0.0, "wężyk 4 mm": 4.0, "wężyk 6 mm": 6.0, "wężyk 8 mm": 8.0, "wężyk 10 mm": 10.0,
                "rurka 15 mm": 15.0}
KAPTUREK, KOREK = "kapturek na zewnątrz", "korek do środka"
SZLIFOWANY, Z_PLYTY = "szlifowany papierem", "prosto z gładkiej płyty"
NADDATEK = 0.2          # mm; jedna warstwa wystarcza, żeby zetrzeć fakturę płyty
GLADKA, WYPUKLA, SKOKOWA = "gładka i płaska", "lekko wypukła lub nierówna", "różna wysokość"
DO_SREDNICY, OSIE = "dobrana do przyssawki", {"3 mm": 3.0, "4 mm": 4.0, "5 mm": 5.0}
_W_PLYTCE = (przyssawki.PRZYLACZE, przyssawki.BOCZNE)
_NA_RURKE = (przyssawki.UCHWYT, przyssawki.PRZYLACZE, przyssawki.BOCZNE)
_CZASZE = {GLADKA: przyssawki.PLASKA, WYPUKLA: przyssawki.DZWONOWA, SKOKOWA: przyssawki.MIESZKOWA}


def srednica_rurki(w):
    """Średnica z listy typowych albo wpisana ręcznie."""
    return TYPOWE_RURKI[w.typowa_rurka] or w.srednica_rurki


def _koniec_rurki(w, _druk):
    d = srednica_rurki(w)
    if w.sposob_zamkniecia == KAPTUREK:
        dlugosc = round(max(10.0, 1.5 * d), 1)
        return Dobor("kapturek", {"srednica_rurki": d, "dlugosc": dlugosc}, [
            T("Kapturek na rurkę {0} mm, nasuwany na {1} mm. Chroni przed brudem; nie trzyma ciśnienia.").format(liczba(d), liczba(dlugosc))])
    wnetrze = d - 2 * w.scianka_rurki
    if wnetrze < 3:
        raise BladGeometrii(T("Wnętrze rurki ma mniej niż 3 mm. Taki korek się nie wydrukuje; wybierz kapturek."))
    return Dobor("korek", {"srednica_wewnetrzna": wnetrze, "srednica_kolnierza": round(d + 2, 1), "dlugosc": round(max(10.0, 0.7 * wnetrze), 1),
                           "wcisk": round(min(0.5, 0.2 + 0.015 * wnetrze), 2)}, [
        T("Korek do wnętrza {0} mm z trzema miękkimi żebrami.").format(liczba(wnetrze))])


def _osloniety_walek(w, _druk):
    b = round(min(max(2.4, 0.14 * w.srednica_walka + 1.4), 8), 1)
    return Dobor("v_ring", {"srednica_walka": w.srednica_walka, "szerokosc_korpusu": b, "wysokosc_korpusu": round(1.2 * b, 1),
                            "wysieg_wargi": round(b, 1)}, [
        T("Pierścień naciągasz na wałek {0} mm, a warga opiera się o ściankę obok łożyska.").format(liczba(w.srednica_walka)),
        T("Na czas druku stoi na korpusie; warga rośnie pod 45° i nie potrzebuje podpór.")])


def _przyssawka(w, _druk):
    parametry = {**przyssawki.proporcje(w.srednica_przyssawki), "srednica_przyssawki": w.srednica_przyssawki,
                 "ksztalt_czaszy": _CZASZE[w.powierzchnia], "zakonczenie": w.zakonczenie,
                 "naddatek_szlifowania": NADDATEK if w.wykonczenie_spodu == SZLIFOWANY else 0.0}
    if w.zakonczenie in _NA_RURKE:
        parametry["srednica_rurki"] = srednica_rurki(w)
    if w.zakonczenie == przyssawki.BOCZNE:
        parametry["dlugosc_uchwytu"] = przyssawki.dlugosc_gniazda(w.srednica_przyssawki, parametry["srednica_rurki"])
    if w.zakonczenie == przyssawki.DZWIGNIA:
        parametry.update(_dzwignia(w))
    if w.zakonczenie in _W_PLYTCE:
        parametry["mocowanie"] = w.mocowanie
    if w.zakonczenie == przyssawki.GRZYBEK or w.zakonczenie in _W_PLYTCE and w.mocowanie != pierscienie.BEZ:
        parametry["grubosc_plytki"] = w.grubosc_plytki
    if w.zakonczenie in przyssawki.TYLKO_PLASKA:
        parametry["ksztalt_czaszy"] = przyssawki.PLASKA
    d = wartosci(przyssawki.PARAMETRY, parametry)
    opis = [T("Czasza {0}, brzeg {1} mm. Przy podciśnieniu {2} kPa teoretycznie {3} N; na próbę wieszaj najwyżej połowę.").format(
        T(d.ksztalt_czaszy), liczba(d.grubosc_brzegu), liczba(d.podcisnienie, 0), liczba(przyssawki.sila_teoretyczna(d), 0))]
    if w.zakonczenie == przyssawki.BOCZNE:
        opis.append(T("Do płytki chwytaka przyssawka zajmuje {0} mm wysokości. Rurka wchodzi z boku na {1} mm.").format(
            liczba(przyssawki.gniazdo_boczne(d).szczyt, 1), liczba(d.dlugosc_uchwytu, 1)))
    if przyssawki.pierscien(d):
        opis.append(T("Otwór w płytce {0} mm, pierścień {1}. Szyjka wystaje {2} mm nad płytkę.").format(
            liczba(przyssawki.otwor_w_plytce(d), 1), przyssawki.pierscien(d).nazwa, liczba(przyssawki.nad_plytka(d), 1)))
    if w.zakonczenie == przyssawki.DZWIGNIA:
        opis.append(T("Oś dźwigni: {0}.").format(przyssawki.opis_osi(d)))
        if przyssawki.ma_regulacje(d):
            n = przyssawki.nastawy(d)
            opis.append(T("Skok od {0} do {1} mm, co {2} mm.").format(liczba(n[0]), liczba(n[-1]), liczba(n[1] - n[0])))
        if d.trzpien != w.trzpien:
            opis.append(T("Sztywne cięgno się tu nie mieści, więc trzpień jest z TPU, w jednym kawałku z tarczą."))
    if w.zakonczenie in przyssawki.TYLKO_PLASKA and w.powierzchnia != GLADKA:
        opis.append(T("To zakończenie działa tylko z płaską tarczą, więc powierzchnia też musi być płaska."))
    return Dobor("przyssawka", parametry, opis)


def _dzwignia(w):
    parametry = _os_i_raczka(w)
    z_ciegnem = {**parametry, **przyssawki.proporcje_ciegna(w.srednica_przyssawki), "trzpien": przyssawki.CIEGNO}
    if w.trzpien == przyssawki.CIEGNO and w.regulacja == przyssawki.POKRETLO:
        return {**z_ciegnem, "regulacja": przyssawki.POKRETLO, "skok": przyssawki.skok_regulowany(w.srednica_przyssawki)}
    if w.trzpien == przyssawki.CIEGNO and _miesci_sie(w, z_ciegnem):
        return z_ciegnem
    return {**parametry, "trzpien": przyssawki.Z_TARCZA}


def _miesci_sie(w, parametry):
    """Cięgno jest grubsze od trzpienia z TPU, więc na najmniejszej obudowie ze stałym skokiem brakuje miejsca na policzki dźwigni."""
    wspolne = {**przyssawki.proporcje(w.srednica_przyssawki), "srednica_przyssawki": w.srednica_przyssawki, "zakonczenie": w.zakonczenie}
    try:
        przyssawki.czasza(wartosci(przyssawki.PARAMETRY, {**wspolne, **parametry}))
        return True
    except BladGeometrii:
        return False


def _os_i_raczka(w):
    parametry = {**przyssawki.proporcje_dzwigni(w.srednica_przyssawki), "ksztalt_raczki": w.ksztalt_raczki, "chwyt_raczki": w.chwyt_raczki,
                 "rodzaj_osi": w.rodzaj_osi}
    if w.srednica_osi != DO_SREDNICY:
        parametry["srednica_sworznia"] = OSIE[w.srednica_osi]
    return parametry


# --- Pomiary ---------------------------------------------------------------------------

LINIA, BEZ_LINII = "tak", "nie"
WEWNATRZ, NA_ZEWNATRZ = "wewnętrzna", "zewnętrzna"
SCIETY, OKRAGLY = "lekko ścięty", "w pełni okrągły"
_CZOLOWA = wybor("rodzaj_czolowej", "Rodzaj uszczelki", (PROFIL_D, O_RING, KOMOROWY), "Profil D drukuje się najpewniej. Komorowy jest "
                 "najmiększy, ale potrzebuje większego rowka.")
_GLEBOKOSC = Parametr("glebokosc_rowka_pokrywy", "Głębokość rowka", 2.4, "Od powierzchni do dna rowka.", 0.5, 50)
_SZCZELINA = Parametr("szczelina_pokrywy", "Szczelina między częściami", 0.0, "Zero, gdy pokrywa siada na obudowie.", 0, 10)
_TYPOWA = wybor("typowa_rurka", "Rurka lub wężyk", tuple(TYPOWE_RURKI), "Typowe średnice zewnętrzne. Przed drukiem i tak zmierz swoją.")
_RURKA = Parametr("srednica_rurki", "Średnica zewnętrzna", 5.0, "Używana, gdy na liście wyżej jest „inna”.", 2, 40)
ZWYKLY, STOPNIOWANY, ZASLEPKA = "na jeden przewód", "stopniowany, do przycięcia", "zaślepka bez przewodu"
_DOCISK = wybor("docisk", "Docisk", (NORMALNY, LEKKI, MOCNY), "Lekki, gdy część ma wchodzić bez oporu. Mocny, gdy wydruki są mało okrągłe "
                "albo części mają duży luz.")
_RODZAJ = wybor("rodzaj_pierscienia", "Rodzaj pierścienia", (MIEKKA, O_RING), "Warga tylko się ugina, więc czapka wchodzi lekko. O-ring z TPU "
                "trzeba zgnieść w całości.")
_UKLAD = wybor("uklad_warg", "Wargi", (DOBIERZ, *warga.UKLADY), "Program dobiera dwie wargi, gdy rowek jest dość szeroki. Rozchylone "
               "uszczelniają w obie strony.")
_SZEROKOSC = Parametr("szerokosc_rowka", "Szerokość rowka", 2.3, "Wymiar rowka wzdłuż osi.", 1.0, 60)


def _z_zaawansowanego(parametry, nazwa, **zmiany):
    """Ten sam parametr co w trybie zaawansowanym, żeby podpowiedź i zakres były zawsze takie same."""
    return replace(next(p for p in parametry if p.nazwa == nazwa), zaawansowany=False, **zmiany)


def _z_przyssawki(nazwa, **zmiany):
    return _z_zaawansowanego(przyssawki.PARAMETRY, nazwa, **zmiany)


PRZYPADKI = {p.kod: p for p in (
    Przypadek("o_ring", "O-ring – zwykły okrągły pierścień", "Podaj wymiary tak, jak na opakowaniu, na przykład 40 × 3. Jeśli znasz tylko rowek, wybierz "
              "z listy przypadek z rowkiem.", (
                  Parametr("srednica_oringu", "Średnica O-ringu", 40.0, "W oznaczeniu 40 × 3 to pierwsza liczba, czyli średnica wewnętrzna.", 2, 2000),
                  wybor("mierzona_srednica", "Podana średnica", (WEWNATRZ, NA_ZEWNATRZ), "Zużyty O-ring łatwiej zmierzyć suwmiarką z zewnątrz."),
                  Parametr("grubosc_sznura", "Grubość sznura", 3.0, "W oznaczeniu 40 × 3 to druga liczba.", 0.8, 40),
                  wybor("spod_oringu", "Spód", (SCIETY, OKRAGLY), "Ścięty o jedną dziesiątą grubości trzyma się stołu. W pełni okrągły dotyka go "
                        "tylko linią i lubi się odkleić.")), _o_ring),
    Przypadek("czapka", "Czapka lub osłona na szyjce z rowkiem", "Osłona anteny, pokrywka albo rura nasuwana na część, która ma rowek na "
              "zewnątrz.", (
                  Parametr("dno_rowka", "Średnica dna rowka", 58.4, "Średnica szyjki zmierzona w rowku.", 3, 2000),
                  Parametr("srednica_szyjki", "Średnica szyjki", 61.3, "Średnica zewnętrzna obok rowka.", 3, 2000),
                  Parametr("srednica_czapki", "Średnica wewnętrzna czapki", 62.0, "Wnętrze części, która nasuwa się na szyjkę.", 3, 2000),
                  _SZEROKOSC, _RODZAJ, _DOCISK, _UKLAD), _na_szyjce),
    Przypadek("otwor", "Wałek lub rura w otworze z rowkiem", "Rowek jest wewnątrz otworu, a wsuwana część jest gładka.", (
        Parametr("srednica_walka", "Średnica wałka", 40.0, "Średnica części wsuwanej.", 2, 2000),
        Parametr("srednica_otworu", "Średnica otworu", 40.6, "Średnica otworu obok rowka.", 2, 2000),
        Parametr("dno_rowka_otworu", "Średnica dna rowka", 43.6, "Średnica otworu zmierzona w rowku.", 2, 2000),
        _SZEROKOSC, _RODZAJ, _DOCISK, _UKLAD), _w_otworze),
    Przypadek("pokrywa", "Okrągły rowek w płaskiej pokrywie", "Uszczelka leży w rowku i dociska ją płaska część.", (
        Parametr("srednica_wewn_rowka", "Średnica wewnętrzna rowka", 60.0, "Mniejsza średnica pierścieniowego rowka.", 2, 2000),
        Parametr("srednica_zewn_rowka", "Średnica zewnętrzna rowka", 68.0, "Większa średnica rowka.", 3, 2000),
        _GLEBOKOSC, _SZCZELINA, _CZOLOWA, _DOCISK), _czolowa),
    Przypadek("pokrywa_prostokatna", "Prostokątny rowek w pokrywie", "Rowek dookoła pokrywy obudowy.", (
        Parametr("dlugosc_rowka", "Długość rowka", 100.0, "Między zewnętrznymi ściankami rowka.", 10, 2000),
        Parametr("szerokosc_pokrywy", "Szerokość rowka z boku na bok", 70.0, "Między zewnętrznymi ściankami, w drugim kierunku.", 10, 2000),
        Parametr("promien_rowka", "Promień naroża", 8.0, "Zewnętrzny promień rowka w narożu.", 1, 500),
        Parametr("szerokosc_rowka", "Szerokość rowka", 4.0, "Od ścianki do ścianki, w poprzek rowka.", 1, 60),
        _GLEBOKOSC, _SZCZELINA, _CZOLOWA, _DOCISK), _obwodowa),
    Przypadek("podkladka", "Płaska podkładka pod śrubę lub złącze", "Kołnierz złącza antenowego, śruba, kranik.", (
        Parametr("otwor_podkladki", "Średnica otworu", 6.5, "Średnica gwintu albo rury z małym luzem.", 1, 500),
        Parametr("srednica_podkladki", "Średnica zewnętrzna", 14.0, "Nie większa od części, która ją dociska.", 3, 600),
        Parametr("grubosc_podkladki", "Grubość", 1.6, "Cienka podkładka mniej się wyciska na boki.", 0.4, 20),
        wybor("wypukla_linia", "Wypukła linia", (LINIA, BEZ_LINII), "Wąska linia skupia nacisk śruby, więc wystarczy słabsze dokręcenie.")), _podkladka),
    Przypadek("blacha", "Nakładka na krawędź blachy", "Profil wciskany na krawędź blachy, płyty albo ścianki.", (
        Parametr("grubosc_blachy", "Grubość blachy", 1.5, "Zmierz razem z lakierem.", 0.4, 30),
        Parametr("osadzenie", "Głębokość osadzenia", 8.0, "Jak głęboko blacha wchodzi w profil.", 2, 60),
        wybor("dodatek_nakladki", "Część uszczelniająca", nakladki.DODATKI, "Garb na górze: docisk z góry. Garb z boku: drzwiczki obok "
              "krawędzi. Warga: najmniejszy docisk. Bez dodatku: tylko osłona krawędzi."),
        Parametr("wielkosc_dodatku", "Wielkość garbu lub wargi", 6.0, "Średnica rurki albo wysięg wargi.", 2, 40),
        Parametr("dlugosc_tasmy", "Długość taśmy", 200.0, "Długość prostego odcinka. Na stole X2D mieści się do około 245 mm.", 5, 2000)), _krawedz),
    Przypadek("przewod", "Przewód przez ściankę", "Przepust, stożek do przycięcia albo zaślepka otworu.", (
        Parametr("otwor_sciany", "Otwór w ściance", 12.0, "Średnica otworu.", 4, 200),
        Parametr("grubosc_sciany", "Grubość ścianki", 2.5, "Grubość ścianki, którą obejmuje przepust.", 0.5, 30),
        Parametr("srednica_kabla", "Średnica przewodu", 5.0, "Zmierzona średnica zewnętrzna przewodu.", 0.5, 150),
        wybor("rodzaj_przepustu", "Rodzaj", (ZWYKLY, STOPNIOWANY, ZASLEPKA), "Stopniowany pasuje do kilku średnic: utniesz go na "
              "właściwym stopniu.")), _przewod),
    Przypadek("dlawik", "Otwór po dławiku: korek z gwintem", "Pełna zaślepka albo korek rozcięty, zakładany na przewód z boku; przewód chowa się w "
              "niskim łbie. Gwinty PG7, PG9, PG11 i dalsze, M12–M32 oraz G 3/8, G 1/2 i G 3/4.", (
                  *(_z_zaawansowanego(korek_gwintowany.PARAMETRY, nazwa) for nazwa in _POLA_KORKA), _DOCISK), _korek_dlawika),
    Przypadek("rurka", "Koniec rurki: kapturek lub korek", "Zamyka odłożony przewód hamulcowy, wężyk albo rurę przed brudem.", (
        _TYPOWA, _RURKA, wybor("sposob_zamkniecia", "Sposób", (KAPTUREK, KOREK), "Kapturek nasuwasz na rurkę, a korek wciskasz do środka."),
        Parametr("scianka_rurki", "Grubość ścianki rurki", 1.0, "Potrzebna tylko do korka.", 0.2, 20)), _koniec_rurki),
    Przypadek("walek_obrotowy", "Obracający się wałek przy ściance", "Osłona łożyska koła albo silnika przed błotem i trawą.", (
        Parametr("srednica_walka", "Średnica wałka", 12.0, "Zmierz tam, gdzie usiądzie pierścień.", 3, 200),), _osloniety_walek),
    Przypadek("przyssawka", "Przyssawka", "Ucho, dźwignia, uchwyt na wężyk lub rurkę, przyłącze podciśnienia z góry lub z boku albo grzybek.", (
        wybor("zakonczenie", "Zakończenie", przyssawki.ZAKONCZENIA, "Uchwyt trzyma wężyk na szybie. Przyłącze wysysa przez niego powietrze, "
              "a niska przyssawka z rurką z boku mieści się w ciasnym chwytaku. Grzybek wciskasz w otwór własnej części."),
        Parametr("srednica_przyssawki", "Średnica przyssawki", 50.0, "Dwa razy większa średnica daje cztery razy większą siłę.", 20, 200),
        wybor("powierzchnia", "Powierzchnia", tuple(_CZASZE), "Od niej zależy kształt czaszy. Na tynku, drewnie i chropowatym plastiku żadna nie "
              "będzie trzymać."),
        wybor("wykonczenie_spodu", "Spód po druku", (SZLIFOWANY, Z_PLYTY), "Szlifowany dostaje pod spodem 0,2 mm zapasu do starcia. Z gładkiej "
              "płyty działa od razu."), _TYPOWA, _RURKA,
        _z_przyssawki("mocowanie", domyslna=pierscienie.PIERSCIEN_E), _z_przyssawki("grubosc_plytki"),
        _z_przyssawki("trzpien", domyslna=przyssawki.CIEGNO), _z_przyssawki("regulacja", domyslna=przyssawki.POKRETLO), _z_przyssawki("ksztalt_raczki", domyslna=przyssawki.LOPATKA), _z_przyssawki("chwyt_raczki", domyslna=przyssawki.POPRZECZNE),
        _z_przyssawki("rodzaj_osi"),
        wybor("srednica_osi", "Średnica osi", (DO_SREDNICY, *OSIE), "Dobrana ma 3 mm do małych przyssawek, 4 mm do średnich i 5 mm od 90 mm. "
              "Wybierz inną, jeśli masz pod ręką konkretny gwóźdź albo śrubę.")), _przyssawka),
)}


def ukryte_pomiary(kod, pomiary):
    """Pomiary, które przy obecnych wyborach nic nie zmieniają."""
    wynik = set()
    if "typowa_rurka" in pomiary and TYPOWE_RURKI.get(pomiary["typowa_rurka"]):
        wynik.add("srednica_rurki")
    if kod == "przyssawka" and pomiary["zakonczenie"] not in _NA_RURKE:
        wynik |= {"typowa_rurka", "srednica_rurki"}
    if kod == "przyssawka":
        wynik |= _ukryte_przyssawki(pomiary)
    if kod == "rurka" and pomiary["sposob_zamkniecia"] == KAPTUREK:
        wynik.add("scianka_rurki")
    if kod == "przewod" and pomiary["rodzaj_przepustu"] == ZASLEPKA:
        wynik.add("srednica_kabla")
    if kod == "dlawik":
        wynik |= korek_gwintowany.niepotrzebne(pomiary) & pomiary.keys()
    if kod == "blacha" and pomiary["dodatek_nakladki"] == nakladki.BEZ:
        wynik.add("wielkosc_dodatku")
    if pomiary.get("rodzaj_pierscienia") == O_RING:
        wynik.add("uklad_warg")
    return wynik


def _ukryte_przyssawki(pomiary):
    zakonczenie, wynik = pomiary["zakonczenie"], set()
    if zakonczenie != przyssawki.DZWIGNIA:
        wynik |= {"trzpien", "regulacja", "ksztalt_raczki", "chwyt_raczki", "rodzaj_osi", "srednica_osi"}
    if pomiary["trzpien"] != przyssawki.CIEGNO:
        wynik.add("regulacja")
    if zakonczenie not in _W_PLYTCE:
        wynik.add("mocowanie")
    if zakonczenie != przyssawki.GRZYBEK and (zakonczenie not in _W_PLYTCE or pomiary["mocowanie"] == pierscienie.BEZ):
        wynik.add("grubosc_plytki")
    return wynik
