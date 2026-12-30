"""Parametryczne obiekty dokumentu FreeCAD.

Dane leżą we właściwościach obiektu, więc działają z edytorem właściwości,
wyrażeniami i zapisem dokumentu. Klasy nie trzymają własnego stanu.
"""

import json

import FreeCAD as App
import Part

from . import WERSJA, WERSJA_FORMATU, bryly, kontury, plaskie, specjalne, wlasne_profile
from . import dopasowanie as dop
from . import obliczenia as obl
from .eksport import opis_masy
from .jezyk import T
from .kontur import BladGeometrii, Przekroj, zaokraglona_lamana
from .materialy import znajdz
from .parametry import KAT, LICZBA, TAK_NIE, TEKST, WYBOR, Parametr, wartosci
from .projekt import (DO_DRUKU, DO_WYWINIECIA, PARAMETRY_DROGI, PARAMETRY_DRUKU, PARAMETRY_ZABUDOWY, POSTACIE, ROBOCZA,
                      Projekt)
from .przekroje import KOD_WLASNEGO, PRZEKROJE, poczatkowe, rodzaj
from .technologia import HYBRYDOWA, ODWROCONY, kontrola_druku, odwroc_do_druku
from .uklad import W_GORE, ustaw_przekroj
from .uwagi import liczba, ostrzezenie, posortowane

Z_MODELU = kontury.Z_MODELU
RODZINY_USZCZELEK = ("profilowa", "płaska", "specjalna")
NAZWA_WLASNEGO = "Przekrój własny"
ZA_BLISKO_OTWOROW = "Uszczelka albo rowek przechodzi zbyt blisko otworów: {0}. Zmień odsunięcie od konturu."
_KODY = {r.nazwa: r.kod for r in PRZEKROJE} | {NAZWA_WLASNEGO: KOD_WLASNEGO}
_NAZWY = {kod: nazwa for nazwa, kod in _KODY.items()}
G_USZCZELKA, G_DROGA, G_PRZEKROJ, G_ZABUDOWA, G_DRUK, G_ZRODLO, G_WYNIKI = (
    "Uszczelka", "Kształt", "Przekrój", "Zabudowa", "Druk", "Model źródłowy", "Wyniki")

PARAMETRY_ZRODLA = (
    Parametr("odwroc_strone", "Odwróć stronę", False, "Kładzie uszczelkę po drugiej stronie wskazanej ściany.", jednostka=TAK_NIE),
    Parametr("pominiete_otwory", "Pomijane otwory", "", "Numery otworów, których uszczelka ma nie uwzględniać, np. 1; 3.", jednostka=TEKST),
    Parametr("polozenie_na_osi", "Położenie na osi", 0.0, "Przesunięcie od środka wskazanego walca.", -5000, 5000),
    Parametr("zrodlo_jest_rowkiem", "Źródłem jest dno rowka", False, "Wymiary rowka i linia uszczelki są mierzone ze wskazanego dna.",
             jednostka=TAK_NIE),
)


# --- Właściwości -------------------------------------------------------------

def _typ(p):
    if p.jednostka == "mm":
        return "App::PropertyDistance" if p.minimum < 0 else "App::PropertyLength"
    return {KAT: "App::PropertyAngle", LICZBA: "App::PropertyInteger", WYBOR: "App::PropertyEnumeration",
            TAK_NIE: "App::PropertyBool", TEKST: "App::PropertyString"}.get(p.jednostka, "App::PropertyFloat")


def dodaj_wlasciwosci(obj, parametry, grupa):
    """Dodaje tylko brakujące, więc nadaje się też do starszych dokumentów."""
    for p in parametry:
        nazwa = p.wlasciwosc()
        if nazwa in obj.PropertiesList:
            if p.jednostka == WYBOR:
                _odswiez_opcje(obj, nazwa, p.opcje)
            continue
        obj.addProperty(_typ(p), nazwa, grupa, f"{p.etykieta}. {p.podpowiedz}")
        if p.jednostka == WYBOR:
            setattr(obj, nazwa, list(p.opcje))
        setattr(obj, nazwa, p.domyslna)


def _odswiez_opcje(obj, nazwa, opcje):
    """Dokument pamięta listę z wersji, która go zapisała; bez tego nowe
    kształty i rodzaje byłyby w nim niedostępne."""
    if obj.getEnumerationsOfProperty(nazwa) == list(opcje):
        return
    obecna = getattr(obj, nazwa)
    setattr(obj, nazwa, list(opcje))
    if obecna in opcje:
        setattr(obj, nazwa, obecna)


def odczytaj(obj, parametry):
    wynik = {}
    for p in parametry:
        if p.wlasciwosc() in obj.PropertiesList:
            wartosc = getattr(obj, p.wlasciwosc())
            wynik[p.nazwa] = getattr(wartosc, "Value", wartosc)
    return wynik


def ustaw(obj, parametry, wartosci_nowe):
    """Zapisuje tylko zmienione wartości, żeby nie wywoływać zbędnych przeliczeń."""
    for p in parametry:
        if p.nazwa not in wartosci_nowe or p.wlasciwosc() not in obj.PropertiesList:
            continue
        nowa, obecna = p.przytnij(wartosci_nowe[p.nazwa]), odczytaj(obj, [p])[p.nazwa]
        if nowa != obecna:
            setattr(obj, p.wlasciwosc(), nowa)


def _pokaz(obj, parametry, widoczne):
    for p in parametry:
        if p.wlasciwosc() in obj.PropertiesList:
            obj.setEditorMode(p.wlasciwosc(), 0 if widoczne else 2)


# --- Wspólna podstawa ----------------------------------------------------------

class Podstawa:
    """Zapis, odczyt i wyniki wspólne dla wszystkich obiektów dodatku."""
    rodzina = ""

    def __init__(self, obj):
        obj.Proxy = self
        self.przygotuj(obj)

    def przygotuj(self, obj):
        self._stala(obj, "WersjaDodatku", WERSJA)
        self._stala(obj, "WersjaFormatu", str(WERSJA_FORMATU))
        for nazwa, typ, opis in (("Wyniki", "App::PropertyStringList", "Wyniki obliczeń dla bieżących wymiarów."),
                                 ("Uwagi", "App::PropertyStringList", "Uwagi z kontroli projektu.")):
            if nazwa not in obj.PropertiesList:
                obj.addProperty(typ, nazwa, G_WYNIKI, opis)
                obj.setEditorMode(nazwa, 1)

        if self.rodzina in RODZINY_USZCZELEK and "PomiaryDoboru" not in obj.PropertiesList:
            obj.addProperty("App::PropertyString", "PomiaryDoboru", G_WYNIKI, "Pomiary, z których program dobrał tę uszczelkę.")
            obj.setEditorMode("PomiaryDoboru", 2)

    def _stala(self, obj, nazwa, wartosc):
        if nazwa not in obj.PropertiesList:
            obj.addProperty("App::PropertyString", nazwa, G_WYNIKI, "Informacja o programie, który zapisał obiekt.")
            setattr(obj, nazwa, wartosc)
            obj.setEditorMode(nazwa, 2)

    def _zrodlo(self, obj):
        if "Zrodlo" not in obj.PropertiesList:
            obj.addProperty("App::PropertyLinkSubGlobal", "Zrodlo", G_ZRODLO, "Ściana, krawędzie albo szkic, do których dopasowana "
                            "jest uszczelka.")
        dodaj_wlasciwosci(obj, PARAMETRY_ZRODLA, G_ZRODLO)

    def onDocumentRestored(self, obj):
        """Uzupełnia właściwości, których nie znała wersja zapisująca."""
        self.przygotuj(obj)

    def dumps(self):
        return None

    def loads(self, stan):
        return None


def zrodlo(obj):
    """(kształt we współrzędnych dokumentu, [podelementy]) albo None."""
    if not getattr(obj, "Zrodlo", None):
        return None
    obiekt, elementy = obj.Zrodlo
    if obiekt is None:
        return None
    ksztalt = obiekt.Shape.copy()
    pojemnik = obiekt.getParentGeoFeatureGroup()
    if pojemnik:
        ksztalt.Placement = pojemnik.getGlobalPlacement().multiply(ksztalt.Placement)
    return ksztalt, [e.split(".")[-1] for e in elementy if e]


def rozpoznane_zrodlo(obj):
    dane = zrodlo(obj)
    if not dane:
        return None
    if obj.ZrodloJestRowkiem:
        return dop.zmierz_rowek(dane[0], dane[1][0])
    return dop.rozpoznaj(*dane, obj.OdwrocStrone)


def otwory_zrodla(obj):
    """Otwory wskazanej ściany w kolejności, w jakiej numeruje je pole „Pomijane otwory”."""
    znalezione = rozpoznane_zrodlo(obj)
    return znalezione.otwory if isinstance(znalezione, dop.ObrysZModelu) else []


# --- Uszczelka z przekrojem ----------------------------------------------------

class UszczelkaProfilowa(Podstawa):
    rodzina = "profilowa"

    def przygotuj(self, obj):
        super().przygotuj(obj)
        if "Rodzaj" not in obj.PropertiesList:
            obj.addProperty("App::PropertyEnumeration", "Rodzaj", G_USZCZELKA, "Rodzaj przekroju z biblioteki.")
            obj.Rodzaj = list(_KODY)
            obj.addProperty("App::PropertyEnumeration", "Postac", G_USZCZELKA, "Położenie geometrii: robocze, po założeniu, do druku "
                            "albo do wywinięcia po druku.")
            obj.Postac = list(POSTACIE)
            obj.addProperty("App::PropertyLinkGlobal", "SzkicPrzekroju", G_PRZEKROJ, "Zamknięty szkic własnego przekroju: X to szerokość, "
                            "Y wysokość, podstawa na dole.")
            obj.addProperty("App::PropertyString", "ZapisanyPrzekroj", G_PRZEKROJ, "Kontur własnego przekroju zapisany w dokumencie.")
            obj.setEditorMode("ZapisanyPrzekroj", 2)
        _odswiez_opcje(obj, "Rodzaj", _KODY)
        dodaj_wlasciwosci(obj, PARAMETRY_DROGI, G_DROGA)
        dodaj_wlasciwosci(obj, PARAMETRY_ZABUDOWY, G_ZABUDOWA)
        dodaj_wlasciwosci(obj, PARAMETRY_DRUKU, G_DRUK)
        self._zrodlo(obj)
        self._przekroj(obj)

    def _przekroj(self, obj):
        """Pokazuje parametry bieżącego przekroju, a pozostałe tylko ukrywa –
        po powrocie do poprzedniego rodzaju wymiary są na miejscu."""
        biezace = parametry_przekroju(obj)
        dodaj_wlasciwosci(obj, biezace, G_PRZEKROJ)
        nazwy = {p.nazwa for p in biezace}
        for r in PRZEKROJE:
            _pokaz(obj, [p for p in r.parametry if p.nazwa not in nazwy], False)
        _pokaz(obj, biezace, True)

    def onChanged(self, obj, wlasciwosc):
        if wlasciwosc != "Rodzaj" or "ZrodloJestRowkiem" not in obj.PropertiesList:
            return
        self._przekroj(obj)
        # Nazwę nadaną przez użytkownika zostawiamy, zmieniamy tylko automatyczną.
        if obj.Label.rstrip("0123456789") in {_etykieta(n) for n in _KODY}:
            obj.Label = _etykieta(obj.Rodzaj)

    def execute(self, obj):
        projekt = projekt_obiektu(obj)
        droga, uwagi = droga_uszczelki(obj, projekt)
        obj.Shape = bryla_uszczelki(projekt, obj.Postac, droga)
        _ustaw_polozenie(obj)
        opis = [f"{T(n)}: {liczba(w, 3)} {T(j)}" for _, n, w, j in projekt.wyniki()]
        obj.Wyniki = opis + [T("Objętość bryły: {0} mm³").format(liczba(obj.Shape.Volume, 1)),
                             T("Masa: {0}").format(opis_masy(obj.Shape, projekt.material, projekt.w.struktura))]
        obj.Uwagi = [str(u) for u in uwagi + projekt.uwagi(obj.Postac)]


def _etykieta(nazwa):
    return T("Uszczelka – {0}").format(T(nazwa))


def kod_rodzaju(obj):
    return _KODY[obj.Rodzaj]


def nazwa_rodzaju(kod):
    return _NAZWY[kod]


def parametry_przekroju(obj):
    kod = kod_rodzaju(obj)
    return () if kod == KOD_WLASNEGO else rodzaj(kod).parametry


def wartosci_obiektu(obj):
    """Komplet parametrów z wymiarami zmierzonymi na modelu źródłowym."""
    dane = odczytaj(obj, (*PARAMETRY_DROGI, *PARAMETRY_ZABUDOWY, *PARAMETRY_DRUKU, *parametry_przekroju(obj)))
    znalezione = rozpoznane_zrodlo(obj)
    if isinstance(znalezione, dop.Walec):
        dane["srednica_otworu" if znalezione.otwor else "srednica_walka"] = znalezione.srednica
    if isinstance(znalezione, dop.Rowek):
        dane.update(glebokosc_rowka=znalezione.glebokosc, szerokosc_rowka=znalezione.szerokosc)
        if znalezione.walec and znalezione.walec.otwor:
            dane["srednica_otworu"] = znalezione.walec.srednica - 2 * znalezione.glebokosc
        elif znalezione.walec:
            dane["srednica_walka"] = znalezione.walec.srednica + 2 * znalezione.glebokosc
    return dane


def projekt_obiektu(obj):
    dane = wartosci_obiektu(obj)
    return Projekt(kod_rodzaju(obj), dane, wlasny_przekroj(obj), _droga_okragla(obj, dane))


def _droga_okragla(obj, dane):
    """Kontur z modelu może być okręgiem; wtedy uszczelka jest pierścieniem,
    ale o średnicy z modelu, a nie z parametru."""
    return False if dane["ksztalt_drogi"] == Z_MODELU else None


def wlasny_przekroj(obj):
    if kod_rodzaju(obj) != KOD_WLASNEGO:
        return None
    if obj.SzkicPrzekroju:
        szkic = obj.SzkicPrzekroju
        return wlasne_profile.z_ksztaltu(szkic.Shape, szkic.Placement)
    if obj.ZapisanyPrzekroj:
        return wlasne_profile.ze_slownika(json.loads(obj.ZapisanyPrzekroj))
    raise BladGeometrii(T("Wskaż szkic przekroju albo wybierz przekrój z biblioteki własnej."))


def droga_uszczelki(obj, projekt):
    """(Part.Wire albo None dla pierścienia, uwagi)."""
    w = projekt.w
    if w.ksztalt_drogi == kontury.OKRAG:
        return None, []
    if w.ksztalt_drogi != Z_MODELU:
        return kontury.kontur(w.ksztalt_drogi, w.dlugosc_konturu, w.szerokosc_konturu, w.promien_konturu, w.liczba_bokow), []
    znalezione = rozpoznane_zrodlo(obj)
    if isinstance(znalezione, dop.Rowek) and znalezione.obrys:
        return znalezione.obrys.zewnetrzny, []
    if not isinstance(znalezione, dop.ObrysZModelu):
        raise BladGeometrii(T("Zaznacz płaską ścianę, zamknięte krawędzie albo szkic i użyj przycisku „Z zaznaczenia”."))
    droga = kontury.zaokraglij_naroza(kontury.odsun(znalezione.zewnetrzny, w.odsuniecie_konturu), w.promien_konturu)
    return droga, _uwagi_drogi(obj, projekt, znalezione, droga)


def _uwagi_drogi(obj, projekt, obrys, droga):
    pominiete = dop.numery(obj.PominieteOtwory)
    otwory = [o for nr, o in enumerate(obrys.otwory, 1) if nr not in pominiete]
    kolizje = dop.kolizje_z_otworami(droga, otwory, max(projekt.zabudowa.szerokosc, projekt.przekroj.szerokosc()) / 2)
    if not kolizje:
        return []
    return [ostrzezenie(T(ZA_BLISKO_OTWOROW).format(len(kolizje)))]


def bryla_uszczelki(projekt, postac, droga=None):
    przekroj, kierunek, promien = projekt.ulozenie(postac)
    bryla, os = _bryla_z_przekroju(projekt, przekroj, kierunek, promien, postac, droga)
    if kierunek == W_GORE:
        bryla = bryly.odpowietrzenia(bryla, przekroj, os, projekt.w.liczba_odpowietrzen, projekt.w.srednica_odpowietrzen)
    return bryly.przesunieta(bryla, App.Vector(0, 0, projekt.przesuniecie_z(postac)))


def _bryla_z_przekroju(projekt, przekroj, kierunek, promien, postac, droga):
    if droga is None:
        return (bryly.pierscien(ustaw_przekroj(przekroj, kierunek, promien)),
                Part.Wire(Part.makeCircle(max(promien, 0.1))))
    skala = projekt.skala_drogi(postac)
    os = droga if abs(skala - 1) < 1e-9 else droga.scaled(skala, App.Vector())
    return bryly.wzdluz_sciezki(przekroj, os, kierunek), os


def obszar_podstawy(projekt, postac, droga=None):
    """Bryła obejmująca podstawę – obszar z własnymi ustawieniami w programie tnącym."""
    przekroj, kierunek, promien = projekt.ulozenie(postac)
    u0, u1, _, v1 = przekroj.zakres()
    w = projekt.wartosci_przekroju
    udzial = min(getattr(w, "grubosc_podstawy", 0.3 * v1) / projekt.przekroj.wysokosc(), 0.9) if w else 0.3
    odwrocony = postac == DO_DRUKU and kierunek == W_GORE and odwroc_do_druku(projekt.przekroj)
    dol, gora = (v1 * (1 - udzial), v1) if odwrocony else (0.0, v1 * udzial)
    pas = Przekroj(zaokraglona_lamana([(u0, dol, 0), (u1, dol, 0), (u1, gora, 0), (u0, gora, 0)])[0])
    return _bryla_z_przekroju(projekt, pas, kierunek, promien, postac, droga)[0]


def do_druku(obj):
    """(bryła w położeniu do druku, [(nazwa, bryła obszaru)], postać)."""
    if rodzina(obj) != "profilowa":
        return _ze_skurczem(obj), [], DO_DRUKU
    projekt = projekt_obiektu(obj)
    droga, _ = droga_uszczelki(obj, projekt)
    postac = DO_WYWINIECIA if obj.Postac == DO_WYWINIECIA else DO_DRUKU
    obszary = [(T("Podstawa"), obszar_podstawy(projekt, postac, droga))] if projekt.w.struktura == HYBRYDOWA else []
    return bryla_uszczelki(projekt, postac, droga), obszary, postac


def _ze_skurczem(obj):
    bryla = obj.Shape.copy()
    bryla.Placement = App.Placement()
    if not obj.SkurczXy and not obj.SkurczZ:
        return bryla
    m = App.Matrix()
    m.scale(obl.ze_skurczem(1, obj.SkurczXy), obl.ze_skurczem(1, obj.SkurczXy), obl.ze_skurczem(1, obj.SkurczZ))
    return bryla.transformGeometry(m)


def przekroj_obiektu(obj):
    """Przekrój decydujący o ustawieniach druku, tak jak leży na stole."""
    if rodzina(obj) == "profilowa":
        return projekt_obiektu(obj).przekroj_na_stole(obj.Postac == DO_WYWINIECIA)
    if rodzina(obj) == "specjalna":
        return specjalne.RODZAJE[obj.Kod].przekroj(wartosci_specjalnej(obj))
    szerokosc = obj.SzerokoscPasa.Value or min(obj.Shape.BoundBox.XLength, obj.Shape.BoundBox.YLength)
    return rodzaj("prostokatny").buduj({"szerokosc": szerokosc, "wysokosc": obj.Grubosc.Value, "promien": 0.0})


def _ustaw_polozenie(obj):
    """Uszczelka idzie za modelem źródłowym; bez źródła zostaje tam, gdzie ją przesunięto."""
    znalezione = rozpoznane_zrodlo(obj)
    if znalezione is None:
        return
    polozenie = getattr(znalezione, "umiejscowienie", None) or (znalezione.obrys or znalezione.walec).umiejscowienie
    przesuniecie = App.Placement(App.Vector(0, 0, obj.PolozenieNaOsi.Value), App.Rotation())
    polozenie = polozenie.multiply(przesuniecie)
    if rodzina(obj) == "specjalna":
        polozenie = polozenie.multiply(_osadzenie(obj, znalezione))
    if not obj.Placement.isSame(polozenie, 1e-7):
        obj.Placement = polozenie


def _osadzenie(obj, znalezione):
    """Uszczelnienia specjalne stoją na swoim dole, a nie na środku źródła."""
    w = wartosci_specjalnej(obj)
    if obj.Kod in specjalne.W_SCIANCE and isinstance(znalezione, dop.ObrysZModelu):
        # Kontur leży na powierzchni ścianki: kołnierz zostaje nad nią, szyjka idzie w głąb.
        return App.Placement(App.Vector(0, 0, w.grubosc_kolnierza), App.Rotation(App.Vector(1, 0, 0), 180))
    if obj.Kod in specjalne.W_SCIANCE:
        return App.Placement(App.Vector(0, 0, -w.grubosc_kolnierza - w.grubosc_scianki / 2), App.Rotation())
    if obj.Kod == "mieszek" and isinstance(znalezione, dop.Walec):
        return App.Placement(App.Vector(0, 0, -znalezione.dlugosc / 2), App.Rotation())
    return App.Placement()


# --- Uszczelka płaska ------------------------------------------------------------

class UszczelkaPlaska(Podstawa):
    rodzina = "płaska"

    def przygotuj(self, obj):
        super().przygotuj(obj)
        dodaj_wlasciwosci(obj, plaskie.PARAMETRY, G_DROGA)
        dodaj_wlasciwosci(obj, PARAMETRY_DRUKU, G_DRUK)
        dodaj_wlasciwosci(obj, [p for p in PARAMETRY_ZABUDOWY if p.nazwa == "zgniot"], G_ZABUDOWA)
        self._zrodlo(obj)

    def execute(self, obj):
        w = wartosci_plaskiej(obj)
        obrys, otwory = _zrodlo_plaskiej(obj, w)
        bryla, uwagi = plaskie.zbuduj(w, obrys, otwory)
        obj.Shape = bryla
        _ustaw_polozenie(obj)
        material = znajdz(obj.Material)
        obj.Wyniki = [T("Objętość bryły: {0} mm³").format(liczba(bryla.Volume, 1)), T("Masa: {0}").format(opis_masy(bryla, material, obj.Struktura)),
                      T("Pole docisku: {0} mm²").format(liczba(_pole_docisku(bryla, w), 1)),
                      T("Grubość po zgniocie: {0} mm").format(liczba(w.grubosc * (1 - obj.Zgniot / 100)))]
        obj.Uwagi = [str(u) for u in uwagi + plaskie.uwaga_o_docisku(w)]


def wartosci_plaskiej(obj):
    return wartosci(plaskie.PARAMETRY, odczytaj(obj, plaskie.PARAMETRY))


def _zrodlo_plaskiej(obj, w):
    if w.ksztalt_obrysu != Z_MODELU:
        return None, ()
    znalezione = rozpoznane_zrodlo(obj)
    if not isinstance(znalezione, dop.ObrysZModelu):
        raise BladGeometrii(T("Zaznacz płaską ścianę pokrywy, zamknięte krawędzie albo szkic i użyj przycisku „Z zaznaczenia”."))
    zewnetrzny = kontury.odsun(znalezione.zewnetrzny, -w.cofniecie)
    wewnetrzny = kontury.odsun(zewnetrzny, -w.szerokosc_pasa) if w.szerokosc_pasa > 0 else None
    return znalezione.zewnetrzny, dop.otwory_w_pasie(znalezione, zewnetrzny, wewnetrzny, dop.numery(obj.PominieteOtwory))


def _pole_docisku(bryla, w):
    """Pole górnych płaskich ścian, na które naciska pokrywa."""
    return sum(s.Area for s in bryla.Faces if isinstance(s.Surface, Part.Plane) and abs(s.BoundBox.ZMin - w.grubosc) < 1e-6
               and s.BoundBox.ZLength < 1e-6)


# --- Uszczelnienia specjalne -------------------------------------------------------

class UszczelnienieSpecjalne(Podstawa):
    rodzina = "specjalna"

    def __init__(self, obj, kod):
        obj.addProperty("App::PropertyString", "Kod", G_USZCZELKA, "Rodzaj uszczelnienia.")
        obj.Kod = kod
        obj.setEditorMode("Kod", 1)
        super().__init__(obj)

    def przygotuj(self, obj):
        super().przygotuj(obj)
        dodaj_wlasciwosci(obj, specjalne.RODZAJE[obj.Kod].parametry, G_USZCZELKA)
        dodaj_wlasciwosci(obj, PARAMETRY_DRUKU, G_DRUK)
        self._zrodlo(obj)

    def zmien_rodzaj(self, obj, kod):
        """Zamienia np. przyssawkę w kapturek w tym samym obiekcie, tak jak zmienia się przekrój uszczelki.

        Wymiary poprzedniego rodzaju zostają ukryte i wrócą razem z nim.
        """
        stare, automatyczna = specjalne.RODZAJE[obj.Kod], obj.Label.rstrip("0123456789") == T(specjalne.RODZAJE[obj.Kod].nazwa)
        obj.Kod = kod
        nowe = specjalne.RODZAJE[kod]
        dodaj_wlasciwosci(obj, nowe.parametry, G_USZCZELKA)
        _pokaz(obj, stare.parametry, False)
        _pokaz(obj, nowe.parametry, True)
        if automatyczna:
            obj.Label = nowe.nazwa

    def onDocumentRestored(self, obj):
        # Membrana zapisana przed wersją 3.0 była w środku obrzeża i taka ma zostać.
        dawna_membrana = obj.Kod == "membrana" and "PolozenieMembrany" not in obj.PropertiesList
        super().onDocumentRestored(obj)
        if dawna_membrana:
            obj.PolozenieMembrany = specjalne.W_SRODKU

    def execute(self, obj):
        r = specjalne.RODZAJE[obj.Kod]
        w = wartosci_specjalnej(obj)
        obj.Shape = specjalne.zbuduj(r, w)
        _ustaw_polozenie(obj)
        material = znajdz(obj.Material)
        wlasne = [f"{T(n)}: {liczba(x, 1)} {T(j)}" for _, n, x, j in (r.wyniki(w) if r.wyniki else ())]
        obj.Wyniki = wlasne + [T("Objętość bryły: {0} mm³").format(liczba(obj.Shape.Volume, 1)),
                               T("Masa: {0}").format(opis_masy(obj.Shape, material, obj.Struktura))]
        obj.Uwagi = [str(u) for u in uwagi_specjalnej(obj)]


def wartosci_specjalnej(obj):
    parametry = specjalne.RODZAJE[obj.Kod].parametry
    return wartosci(parametry, {**odczytaj(obj, parametry), **wymiary_ze_zrodla(obj.Kod, rozpoznane_zrodlo(obj))})


def wymiary_ze_zrodla(kod, znalezione):
    """Które wymiary uszczelnienia specjalnego wynikają ze wskazanego elementu."""
    if isinstance(znalezione, dop.ObrysZModelu) and kod in specjalne.W_SCIANCE:
        okrag = dop.jako_okrag(znalezione.zewnetrzny)
        if okrag is None:
            raise BladGeometrii(T("Przepust i zaślepka potrzebują okrągłego otworu. Zaznacz jego ściankę albo krawędź."))
        return {"srednica_otworu": okrag[2]}
    if not isinstance(znalezione, dop.Walec):
        return {}
    if kod in specjalne.W_SCIANCE and znalezione.otwor:
        return {"srednica_otworu": znalezione.srednica, "grubosc_scianki": znalezione.dlugosc}
    if kod == "membrana" and znalezione.otwor:
        return {"srednica": znalezione.srednica}
    return {"srednica_dolna": znalezione.srednica} if kod == "mieszek" and not znalezione.otwor else {}


def druk_obiektu(obj):
    """Ustawienia druku dowolnego obiektu dodatku."""
    return Projekt("prostokatny", odczytaj(obj, PARAMETRY_DRUKU)).druk


def uwagi_specjalnej(obj):
    return uwagi_rodzaju(obj.Kod, wartosci_specjalnej(obj), druk_obiektu(obj), znajdz(obj.Material))


def uwagi_o_otworach(obj):
    """Tylko te uwagi wynikają z modelu źródłowego; pozostałe panel liczy sam z bieżących pól."""
    poczatek = T(ZA_BLISKO_OTWOROW).split("{0}")[0]
    return [u for u in obj.Uwagi if poczatek in u]


def uwagi_rodzaju(kod, w, druk, material):
    """Kontrola druku i uwagi własne uszczelnienia specjalnego; panel pokazuje te same, zanim powstanie obiekt."""
    r = specjalne.RODZAJE[kod]
    wynik = [u for u in kontrola_druku(r.przekroj(w), druk, material) if u.tresc != T(ODWROCONY)]
    return posortowane(wynik + (r.uwagi(w) if r.uwagi else []))


# --- Tworzenie -------------------------------------------------------------------------

def nowy(dokument, nazwa, etykieta, klasa, *argumenty):
    obj = dokument.addObject("Part::FeaturePython", nazwa)
    klasa(obj, *argumenty)
    obj.Label = etykieta
    if App.GuiUp:
        from .gui.widok import Widok
        Widok(obj.ViewObject)
    return obj


def utworz_profilowa(dokument, kod, dane=None, etykieta=None):
    obj = nowy(dokument, "Uszczelka", etykieta or _etykieta(nazwa_rodzaju(kod)), UszczelkaProfilowa)
    obj.Rodzaj = nazwa_rodzaju(kod)
    ustaw(obj, (*parametry_przekroju(obj), *PARAMETRY_DROGI, *PARAMETRY_ZABUDOWY, *PARAMETRY_DRUKU, *PARAMETRY_ZRODLA),
          {**poczatkowe(kod), **(dane or {})})
    return obj


def utworz_plaska(dokument, kod, dane=None, etykieta=None):
    nazwa, _, poczatkowe = plaskie.RODZAJE[kod]
    obj = nowy(dokument, "UszczelkaPlaska", etykieta or T("Uszczelka płaska – {0}").format(T(nazwa).lower()), UszczelkaPlaska)
    zgniot = [p for p in PARAMETRY_ZABUDOWY if p.nazwa == "zgniot"]
    ustaw(obj, (*plaskie.PARAMETRY, *PARAMETRY_DRUKU, *PARAMETRY_ZRODLA, *zgniot), {**poczatkowe, **(dane or {})})
    return obj


def utworz_specjalna(dokument, kod, dane=None, etykieta=None):
    r = specjalne.RODZAJE[kod]
    obj = nowy(dokument, "Uszczelnienie", etykieta or T(r.nazwa), UszczelnienieSpecjalne, kod)
    ustaw(obj, (*r.parametry, *PARAMETRY_DRUKU, *PARAMETRY_ZRODLA), dane or {})
    return obj


def jest_uszczelka(obj):
    return rodzina(obj) in RODZINY_USZCZELEK


def rodzina(obj):
    return getattr(getattr(obj, "Proxy", None), "rodzina", "")


__all__ = ["DO_DRUKU", "DO_WYWINIECIA", "ROBOCZA", "utworz_profilowa", "utworz_plaska", "utworz_specjalna"]
