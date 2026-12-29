"""Dobór uszczelki z pomiarów suwmiarką.

Użytkownik zna wymiary swojej części, a nie wymiary przekroju. Każdy
przypadek zamienia kilka pomiarów na rodzaj uszczelki i komplet jej
parametrów. Dalej obiekt zachowuje się jak każdy inny i można go poprawić.
"""

import math
from dataclasses import dataclass, field

from . import nakladki
from . import obliczenia as obl
from . import technologia as tech
from . import warga_osiowa as warga
from .kontur import BladGeometrii
from .parametry import Parametr, wartosci, wybor
from .przekroje import rodzaj
from .uklad import ODCINEK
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
        raise BladGeometrii(f"Nieznany przypadek doboru: {kod}. Dostępne: {', '.join(PRZYPADKI)}.")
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
        raise BladGeometrii("Średnice muszą rosnąć: dno rowka, szyjka, wnętrze czapki. Sprawdź, czy nie są zamienione.")
    m = _Miejsce((w.srednica_szyjki - w.dno_rowka) / 2, w.szerokosc_rowka, (w.srednica_czapki - w.srednica_szyjki) / 2)
    return _promieniowa(m, w, druk, w.dno_rowka, {
        "zabudowa": obl.W_WALKU, "srednica_walka": w.srednica_szyjki, "srednica_otworu": w.srednica_czapki, "naciag": 1.5})


def _w_otworze(w, druk):
    if not w.srednica_walka < w.srednica_otworu < w.dno_rowka_otworu:
        raise BladGeometrii("Średnice muszą rosnąć: wałek, otwór, dno rowka. Sprawdź, czy nie są zamienione.")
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
        raise BladGeometrii(f"Układ „{uklad}” potrzebuje rowka o szerokości co najmniej "
                            f"{liczba(_szerokosc_na(uklad, warga.NAJKROTSZA, nasada) + LUZ_BOCZNY, 1)} mm, a rowek ma {liczba(m.szerokosc)} mm.")
    grubosc = _grubosc_wargi(szerokosc, nasada, uklad, druk)
    obrysy = _obrysy_podstawy(m.wolne - grubosc, druk)
    # Czapka przesunięta w bok o cały luz nadal ma dotykać wargi z drugiej strony.
    wcisk = max(WCISK, m.szczelina + 0.05) * _MNOZNIK[w.docisk]
    wymiary = {"szerokosc": szerokosc, "wysokosc": round(m.wolne + wcisk, 2), "uklad_warg": uklad, "grubosc_wargi": grubosc,
               "grubosc_podstawy": round(obrysy * druk.sciezka, 2), "grubosc_nasady": round(nasada, 2),
               "szczelina_wargi": round(0.6 * druk.sciezka, 2), "warstwa": warstwa}
    opis = [f"Miejsce na uszczelkę: {liczba(m.wolne)} × {liczba(m.szerokosc)} mm. Podstawa: {obrysy} × ścieżka dyszy, warga {liczba(grubosc)} mm, "
            f"ugięcie około {liczba(wcisk)} mm.", f"Wydruk ma {round(szerokosc / warstwa)} warstw po {liczba(warstwa)} mm i nie potrzebuje podpór."]
    if uklad == warga.JEDNA:
        opis.append(f"Dwie miękkie wargi zmieszczą się w rowku od {liczba(_szerokosc_na(warga.DWIE, MIEKKA_DLUGOSC, nasada) + LUZ_BOCZNY, 1)} mm.")
    return "wargowy_osiowy", wymiary, opis


def _warstwa(druk, szerokosc):
    """Niski pierścień drukujemy cieńszą warstwą: pochyła warga jest gładsza."""
    _, typowa, najmniejsza, _ = tech.DYSZE[druk.dysza]
    return max(najmniejsza, round(typowa * 0.75, 2)) if szerokosc < 4 else typowa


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
    raise BladGeometrii(f"Od dna rowka do drugiej części jest za ciasno na wargę z dyszy {liczba(druk.dysza)} mm: brakuje "
                        f"{liczba(druk.sciezka + 0.3 - miejsce)} mm. Weź mniejszą dyszę, pogłęb rowek albo wybierz O-ring.")


def _wymiary_o_ringu(m, w, _druk):
    zgniot = _ZGNIOT[w.docisk]
    # Producenci każą zostawić w rowku co najmniej 15% wolnego miejsca.
    najwiekszy = min(math.sqrt(4 / math.pi * 0.84 * m.wolne * m.szerokosc), m.szerokosc - 0.1)
    sznur = round(min(m.wolne / (1 - zgniot / 100), najwiekszy), 2)
    faktyczny = (1 - m.wolne / sznur) * 100
    if faktyczny < 8:
        raise BladGeometrii(f"Rowek {liczba(m.szerokosc)} × {liczba(m.wolne)} mm jest za wąski na O-ring: zgniot wyszedłby {liczba(max(0, faktyczny), 0)}%. "
                            "Wybierz wargę.")
    return "o_ring", {"srednica_przekroju": sznur, "splaszczenie": 0.0}, [
        f"Sznur {liczba(sznur)} mm, zgniot {liczba(faktyczny, 0)}%. Lity pierścień z TPU jest dużo twardszy niż gumowy. Jeśli części schodzą "
        "się za ciężko, wybierz rodzaj miękki."]


def _kupny_o_ring(m, srednica):
    """Gumowy O-ring, który pasuje do tego samego rowka, albo pusty napis."""
    pasuje = [d for d in SZNURY if 0.0999 <= 1 - m.wolne / d <= 0.30 and math.pi * d * d / 4 <= 0.85 * m.wolne * m.szerokosc]
    if not pasuje:
        return ""
    d = min(pasuje, key=lambda x: abs(1 - m.wolne / x - 0.18))
    return f"Do tego rowka pasuje też kupny O-ring NBR lub EPDM około {round(srednica / 1.01)} × {liczba(d)} mm."


# --- Rowek w płaskiej powierzchni ------------------------------------------------

def _czolowa(w, druk):
    if w.srednica_zewn_rowka - w.srednica_wewn_rowka < 1:
        raise BladGeometrii("Zewnętrzna średnica rowka musi być co najmniej o 1 mm większa od wewnętrznej.")
    m = _Miejsce(w.glebokosc_rowka_pokrywy, (w.srednica_zewn_rowka - w.srednica_wewn_rowka) / 2, w.szczelina_pokrywy)
    kod, wymiary, opis = {O_RING: _wymiary_o_ringu, PROFIL_D: _wymiary_d, KOMOROWY: _wymiary_komorowego}[w.rodzaj_czolowej](m, w, druk)
    return Dobor(kod, {"zabudowa": obl.OSIOWA, "ksztalt_drogi": "okrąg", "wymiar_nadrzedny": "średnica podziałowa",
                       "srednica": (w.srednica_wewn_rowka + w.srednica_zewn_rowka) / 2, "glebokosc_rowka": m.glebokosc,
                       "szerokosc_rowka": m.szerokosc, "szczelina": m.szczelina, "bez_rowka": False, **wymiary}, opis)


def _wymiary_d(m, w, _druk):
    wysokosc = m.wolne / (1 - _ZGNIOT[w.docisk] / 100)
    scianka = 0.25 * wysokosc
    srednia = scianka + math.pi / 4 * (wysokosc - scianka)  # pole profilu D podzielone przez szerokość
    szerokosc = min(0.8 * m.szerokosc * m.wolne / srednia, m.szerokosc - LUZ_BOCZNY)
    return "profil_d", {"szerokosc": round(szerokosc, 2), "wysokosc": round(wysokosc, 2), "wysokosc_scianki": round(scianka, 2)}, [
        f"Profil D {liczba(szerokosc)} × {liczba(wysokosc)} mm, zgniot {liczba(_ZGNIOT[w.docisk], 0)}%, wypełnienie rowka do 80%."]


def _wymiary_komorowego(m, w, druk):
    wysokosc, scianka = m.wolne / (1 - 1.3 * _ZGNIOT[w.docisk] / 100), _scianka_komory(druk)
    wymiary = {"wysokosc": round(wysokosc, 2), "grubosc_scianki": scianka, "grubosc_dna": scianka, "wysokosc_scianki": round(0.25 * wysokosc, 2)}
    najwezszy, szerokosc = 2 * scianka + 1, m.szerokosc - 2 * LUZ_BOCZNY
    if min(szerokosc, wysokosc) < najwezszy:
        raise BladGeometrii(f"Rowek jest za mały na profil z komorą: potrzeba co najmniej {liczba(najwezszy)} mm w każdym kierunku. "
                            "Wybierz profil D.")
    komorowy = rodzaj("komorowy")
    while szerokosc - 0.1 >= najwezszy and komorowy.buduj({**wymiary, "szerokosc": szerokosc}).pole() > 0.83 * m.szerokosc * m.wolne:
        szerokosc -= 0.1
    return "komorowy", {**wymiary, "szerokosc": round(szerokosc, 2)}, [
        f"Pusty profil {liczba(szerokosc)} × {liczba(wysokosc)} mm ze ścianką {liczba(scianka)} mm: duże ugięcie przy małym docisku."]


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
                 "dodatek_nakladki": w.dodatek_nakladki, "srednica_garbu": w.wielkosc_dodatku, "grubosc_garbu": miekka}
    return Dobor("krawedziowy", parametry, [
        f"Szczelina {liczba(w.grubosc_blachy + 0.1)} mm, ramiona {liczba(scianka)} mm, część uszczelniająca {liczba(miekka)} mm.",
        "Taśmę drukujesz prosto i wyginasz na krawędzi. Dla zamkniętego obwodu zmień „Kształt uszczelki” na prostokąt albo kontur z modelu."])


def _przewod(w, _druk):
    kolnierz = round(w.otwor_sciany * 1.4 + 1, 1)
    parametry = {"srednica_otworu": w.otwor_sciany, "grubosc_scianki": w.grubosc_sciany, "srednica_kolnierza": kolnierz}
    if w.rodzaj_przepustu == ZASLEPKA:
        return Dobor("zaslepka", parametry, [f"Zaślepka otworu {liczba(w.otwor_sciany)} mm z kołnierzem {liczba(kolnierz)} mm."])
    if w.rodzaj_przepustu == STOPNIOWANY:
        najwiekszy = round(min(w.srednica_kabla + 1, w.otwor_sciany - 2.4), 1)
        najmniejszy = round(max(1.5, w.srednica_kabla * 0.5), 1)
        if najwiekszy <= najmniejszy:
            raise BladGeometrii("Otwór w ścianie jest za mały na stożek dla tego przewodu. Potrzeba co najmniej 2,4 mm więcej niż ma przewód.")
        return Dobor("przepust_stopniowany", {**parametry, "srednica_najwieksza": najwiekszy, "srednica_najmniejsza": najmniejszy}, [
            f"Stożek na przewody od {liczba(najmniejszy)} do {liczba(najwiekszy)} mm. Utnij go nożem na stopniu trochę mniejszym od przewodu."])
    if w.srednica_kabla > w.otwor_sciany - 1.6:
        raise BladGeometrii("Między przewodem i otworem musi zostać co najmniej 0,8 mm na stronę. Powiększ otwór.")
    return Dobor("przepust", {**parametry, "srednica_przewodu": w.srednica_kabla}, [
        f"Przepust obejmuje przewód z zaciskiem 10%. Kołnierz {liczba(kolnierz)} mm."])


# --- Pomiary ---------------------------------------------------------------------------

ZWYKLY, STOPNIOWANY, ZASLEPKA = "na jeden przewód", "stopniowany, do przycięcia", "zaślepka bez przewodu"
_DOCISK = wybor("docisk", "Docisk", (NORMALNY, LEKKI, MOCNY), "Lekki, gdy część ma wchodzić bez oporu. Mocny, gdy wydruki są mało okrągłe "
                "albo części mają duży luz.")
_RODZAJ = wybor("rodzaj_pierscienia", "Rodzaj pierścienia", (MIEKKA, O_RING), "Warga tylko się ugina, więc czapka wchodzi lekko. O-ring z TPU "
                "trzeba zgnieść w całości.")
_UKLAD = wybor("uklad_warg", "Wargi", (DOBIERZ, *warga.UKLADY), "Program dobiera dwie wargi, gdy rowek jest dość szeroki. Rozchylone "
               "uszczelniają w obie strony.")
_SZEROKOSC = Parametr("szerokosc_rowka", "Szerokość rowka", 2.3, "Wymiar rowka wzdłuż osi.", 1.0, 60)

PRZYPADKI = {p.kod: p for p in (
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
        Parametr("glebokosc_rowka_pokrywy", "Głębokość rowka", 2.4, "Od powierzchni do dna rowka.", 0.5, 50),
        Parametr("szczelina_pokrywy", "Szczelina między częściami", 0.0, "Zero, gdy pokrywa siada na obudowie.", 0, 10),
        wybor("rodzaj_czolowej", "Rodzaj uszczelki", (PROFIL_D, O_RING, KOMOROWY), "Profil D drukuje się najpewniej. Komorowy jest "
              "najmiększy, ale potrzebuje większego rowka."), _DOCISK), _czolowa),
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
)}
