"""Stan edycji w panelu: wybrany rodzaj, wartości i powiązany obiekt.

Oddzielony od okna, więc panel można przebudować po zmianie rodzaju bez
utraty wartości, wskazanych powierzchni ani samego obiektu.
"""

import json

import FreeCAD as App

from .. import dobor, materialy, obiekty, plaskie, specjalne
from .. import dopasowanie as dop
from .. import obliczenia as obl
from ..jezyk import T
from ..kontur import BladGeometrii
from ..projekt import (DO_WYWINIECIA, PARAMETRY_DROGI, PARAMETRY_DRUKU, PARAMETRY_ZABUDOWY, ROBOCZA, Projekt)
from ..przekroje import KOD_WLASNEGO, PRZEKROJE, poczatkowe, rodzaj
from ..uwagi import liczba

# Błędy, które panel pokazuje w pasku uwag zamiast w konsoli.
BLEDY = (BladGeometrii, materialy.BladProfilu, RuntimeError, ValueError, ZeroDivisionError)
GRUPA_PLASKIE, GRUPA_SPECJALNE, GRUPA_WLASNE = "Uszczelki płaskie", "Przyssawki, przepusty, zaślepki, osłony", "Własne przekroje"


def _w_srodku_zdania(nazwa):
    """Mała litera na początku, ale „O-ringi” zostają O-ringami."""
    return nazwa if nazwa[1:2] == "-" else nazwa[:1].lower() + nazwa[1:]


def grupy():
    """{grupa: [(kod, nazwa, opis)]} do listy rodzajów."""
    wynik = {}
    for r in PRZEKROJE:
        wynik.setdefault(T("Przekroje – {0}").format(_w_srodku_zdania(T(r.grupa))), []).append((r.kod, T(r.nazwa), T(r.opis)))
    wynik[T(GRUPA_PLASKIE)] = [(k, T(n), T(o)) for k, (n, o, _) in plaskie.RODZAJE.items()]
    wynik[T(GRUPA_SPECJALNE)] = [(r.kod, T(r.nazwa), T(r.opis)) for r in specjalne.RODZAJE.values()]
    wynik[T(GRUPA_WLASNE)] = [(KOD_WLASNEGO, T(obiekty.NAZWA_WLASNEGO), T("Zamknięty szkic, plik DXF/SVG albo przekrój z biblioteki."))]
    return wynik


def _startowe(kod):
    """Wartości, od których zaczyna dany rodzaj, inne niż ogólne domyślne."""
    return plaskie.RODZAJE[kod][2] if kod in plaskie.RODZAJE else poczatkowe(kod)


def rodzina_kodu(kod):
    return "płaska" if kod in plaskie.RODZAJE else "specjalna" if kod in specjalne.RODZAJE else "profilowa"


class Stan:
    def __init__(self):
        self.kod, self.obiekt, self.postac = "o_ring", None, ROBOCZA
        self.dane, self.zrodlo, self.szkic, self.zapisany = {}, None, None, ""
        self.dobor = None   # (przypadek, pomiary), z których powstała uszczelka
        self.uzupelnij()

    # --- Parametry ---

    @property
    def rodzina(self):
        return rodzina_kodu(self.kod)

    def parametry_przekroju(self):
        if self.rodzina == "specjalna":
            return specjalne.RODZAJE[self.kod].parametry
        if self.rodzina == "płaska" or self.kod == KOD_WLASNEGO:
            return ()
        return rodzaj(self.kod).parametry

    def parametry_ksztaltu(self):
        return {"płaska": plaskie.PARAMETRY, "specjalna": ()}.get(self.rodzina, PARAMETRY_DROGI)

    def parametry_zabudowy(self):
        if self.rodzina == "profilowa":
            return PARAMETRY_ZABUDOWY
        return tuple(p for p in PARAMETRY_ZABUDOWY if p.nazwa == "zgniot") if self.rodzina == "płaska" else ()

    def wszystkie(self):
        return (*self.parametry_przekroju(), *self.parametry_ksztaltu(), *self.parametry_zabudowy(), *PARAMETRY_DRUKU,
                *obiekty.PARAMETRY_ZRODLA)

    def uzupelnij(self):
        """Braki dostają wartości domyślne, a stare – zakres nowego rodzaju."""
        for p in self.wszystkie():
            self.dane[p.nazwa] = p.przytnij(self.dane.get(p.nazwa, p.domyslna))

    def zmien_rodzaj(self, kod):
        """Zachowuje tylko wartości, które użytkownik naprawdę zmienił.

        Szerokość 14 mm z profilu wielowargowego nie ma sensu w O-ringu,
        jeżeli była tylko wartością domyślną.
        """
        zmienione = {p.nazwa: self.dane[p.nazwa] for p in self.wszystkie()
                     if self.dane[p.nazwa] != self._domyslna(p)}
        if self.rodzina != rodzina_kodu(kod):
            wspolne = {p.nazwa for p in (*PARAMETRY_DRUKU, *obiekty.PARAMETRY_ZRODLA)}
            zmienione = {k: v for k, v in zmienione.items() if k in wspolne}
            self.obiekt, self.postac = None, ROBOCZA
        self.kod = kod
        startowe = _startowe(kod)
        self.dane = {**startowe, **zmienione}
        self.dane.update({k: v for k, v in startowe.items() if k == "ksztalt_obrysu"})
        self.uzupelnij()

    def _domyslna(self, p):
        return _startowe(self.kod).get(p.nazwa, p.domyslna)

    def przyjmij_dobor(self, d, przypadek="", pomiary=None):
        """Wynik doboru zmienia bieżącą uszczelkę. Materiał, zmierzony skurcz
        i struktura zostają, bo nie zależą od uszczelnianej części."""
        if self.rodzina != rodzina_kodu(d.kod):
            self.obiekt = None
        self.zrodlo, self.szkic, self.zapisany = None, None, ""
        self.kod, self.postac = d.kod, ROBOCZA
        druk = {p.nazwa: self.dane[p.nazwa] for p in PARAMETRY_DRUKU}
        self.dane = {**_startowe(d.kod), **druk, **d.parametry}
        self.dobor = (przypadek, dict(pomiary or {})) if przypadek else None
        self.uzupelnij()

    def reczne_zmiany(self):
        """Czym uszczelka różni się od doboru z pomiarów; pusty napis, gdy niczym.

        Tryb prosty musi to powiedzieć, bo inaczej pokazywałby pomiary,
        z których ta uszczelka wcale nie wynika.
        """
        if not self.dobor:
            return T("Tę uszczelkę ustawiono w trybie zaawansowanym. Zmiana pomiaru poniżej dobierze ją od nowa.")
        try:
            d = dobor.dobierz(*self.dobor, float(self.dane["dysza"].replace(",", ".")))
        except BladGeometrii:
            return ""
        if d.kod != self.kod:
            return T("W trybie zaawansowanym zmieniono rodzaj uszczelki. Zmiana pomiaru poniżej przywróci dobór.")
        inne = [T(p.etykieta).lower() for p in self.wszystkie() if p.nazwa in d.parametry and p.przytnij(d.parametry[p.nazwa]) != self.dane[p.nazwa]]
        if not inne:
            return ""
        lista = ", ".join(inne[:3]) + (T(" i {0} więcej").format(len(inne) - 3) if len(inne) > 3 else "")
        return T("W trybie zaawansowanym zmieniono: {0}. Zmiana pomiaru poniżej przywróci dobór.").format(lista)

    def zastosowanie(self, z):
        self.__init__()
        self.kod, self.postac = z.rodzaj, z.postac or ROBOCZA
        self.dane = {**_startowe(z.rodzaj), **z.parametry}
        self.uzupelnij()

    # --- Obiekt w dokumencie ---

    def wczytaj(self, obj):
        self.obiekt = obj
        self.kod = self._kod_obiektu(obj)
        self.dane = obiekty.odczytaj(obj, self.wszystkie())
        self.uzupelnij()
        self.postac = getattr(obj, "Postac", ROBOCZA)
        self.zrodlo = obj.Zrodlo if getattr(obj, "Zrodlo", None) and obj.Zrodlo[0] else None
        self.szkic, self.zapisany = getattr(obj, "SzkicPrzekroju", None), getattr(obj, "ZapisanyPrzekroj", "")
        self.dobor = _czytaj_dobor(obj)

    @staticmethod
    def _kod_obiektu(obj):
        rodzina = obiekty.rodzina(obj)
        if rodzina == "profilowa":
            return obiekty.kod_rodzaju(obj)
        if rodzina == "specjalna":
            return obj.Kod
        ksztalty = {opis[2]["ksztalt_obrysu"]: kod for kod, opis in reversed(plaskie.RODZAJE.items())}
        return ksztalty[obj.KsztaltObrysu]

    def obiekt_istnieje(self):
        """Obiekt mógł zostać usunięty z drzewa, gdy panel go pokazywał."""
        try:
            return self.obiekt is not None and self.obiekt.Document is not None and bool(self.obiekt.Name)
        except ReferenceError:
            return False

    def zapisz(self, dokument):
        """Tworzy obiekt albo zmienia istniejący; całość to jeden krok cofania."""
        dokument.openTransaction(T("Uszczelki: zmiana uszczelki") if self.obiekt_istnieje() else T("Uszczelki: nowa uszczelka"))
        try:
            if not self.obiekt_istnieje():
                tworz = {"płaska": obiekty.utworz_plaska, "specjalna": obiekty.utworz_specjalna}.get(self.rodzina, obiekty.utworz_profilowa)
                self.obiekt = tworz(dokument, self.kod)
            self._przepisz(self.obiekt)
            dokument.recompute()
            dokument.commitTransaction()
        except Exception:
            dokument.abortTransaction()
            raise
        return self.obiekt

    def _przepisz(self, obj):
        if self.rodzina == "profilowa":
            if obiekty.kod_rodzaju(obj) != self.kod:
                obj.Rodzaj = obiekty.nazwa_rodzaju(self.kod)
            if obj.Postac != self.postac:
                obj.Postac = self.postac
            obj.SzkicPrzekroju, obj.ZapisanyPrzekroj = self.szkic, self.zapisany
        if self.rodzina == "specjalna" and obj.Kod != self.kod:
            obj.Proxy.zmien_rodzaj(obj, self.kod)
        obiekty.ustaw(obj, self.wszystkie(), self.dane)
        obj.PomiaryDoboru = json.dumps(self.dobor, ensure_ascii=False) if self.dobor else ""
        if "Zrodlo" in obj.PropertiesList and (self.zrodlo or obj.Zrodlo):
            obj.Zrodlo = self.zrodlo

    # --- Obliczenia do podglądu ---

    def projekt(self):
        """Projekt z bieżących wartości; None dla uszczelek bez przekroju."""
        if self.rodzina != "profilowa":
            return None
        if self.obiekt_istnieje() and self.zrodlo:
            dane = {**self.dane, **self._zmierzone()}
        else:
            dane = self.dane
        return Projekt(self.kod, dane, self._wlasny_przekroj(), False if self.dane["ksztalt_drogi"] == obiekty.Z_MODELU else None)

    def _zmierzone(self):
        znane = {p.nazwa for p in PARAMETRY_ZABUDOWY}
        return {k: v for k, v in obiekty.wartosci_obiektu(self.obiekt).items()
                if k in znane and k in ("srednica_walka", "srednica_otworu", "glebokosc_rowka", "szerokosc_rowka")}

    def _wlasny_przekroj(self):
        if self.kod != KOD_WLASNEGO:
            return None
        from .. import wlasne_profile
        if self.szkic:
            return wlasne_profile.z_ksztaltu(self.szkic.Shape, self.szkic.Placement)
        if self.zapisany:
            return wlasne_profile.ze_slownika(json.loads(self.zapisany))
        raise BladGeometrii(T("Wskaż szkic, plik albo przekrój z biblioteki."))

    # --- Dopasowanie ---

    def z_zaznaczenia(self, obj, podelementy, dno_rowka=False):
        """Rozpoznaje zaznaczenie i ustawia parametry, które z niego wynikają."""
        self.dane["zrodlo_jest_rowkiem"] = dno_rowka
        ksztalt = obj.Shape
        znalezione = dop.zmierz_rowek(ksztalt, podelementy[0]) if dno_rowka and podelementy else dop.rozpoznaj(ksztalt, podelementy)
        self.zrodlo = (obj, list(podelementy) or [""])
        if self.rodzina == "specjalna":
            return self._do_specjalnej(znalezione)
        walec = znalezione if isinstance(znalezione, dop.Walec) else getattr(znalezione, "walec", None)
        if walec:
            return self._do_walca(walec, znalezione)
        return self._do_konturu(znalezione)

    def _do_specjalnej(self, znalezione):
        zmierzone = obiekty.wymiary_ze_zrodla(self.kod, znalezione)
        if not zmierzone:
            self.zrodlo = None
            raise BladGeometrii(T("Z tego elementu nie wynika żaden wymiar uszczelnienia. Przepust, zaślepka i membrana potrzebują otworu, mieszek "
                                  "wałka."))
        self.dane.update(zmierzone)
        if self.kod in specjalne.W_SCIANCE:
            # Kołnierz musi zakryć otwór; mniejszy od niego dałby błąd zamiast bryły.
            self.dane["srednica_kolnierza"] = max(self.dane["srednica_kolnierza"], round(self.dane["srednica_otworu"] * 1.4, 1))
        opisy = {p.nazwa: T(p.etykieta) for p in self.parametry_przekroju()}
        return "; ".join(f"{opisy[k]}: {liczba(v, 2)} {T('mm')}" for k, v in zmierzone.items())

    def _do_walca(self, walec, znalezione):
        if self.rodzina != "profilowa":
            raise BladGeometrii(T("Do walca pasuje pierścień z przekrojem albo przepust, a nie uszczelka płaska."))
        self.dane["ksztalt_drogi"] = "okrąg"
        self.dane["zabudowa"] = obl.W_OTWORZE if walec.otwor else obl.W_WALKU
        luz = 0.2
        if walec.otwor:
            self.dane.update(srednica_otworu=walec.srednica, srednica_walka=min(self.dane["srednica_walka"], walec.srednica - luz))
        else:
            self.dane.update(srednica_walka=walec.srednica, srednica_otworu=max(self.dane["srednica_otworu"], walec.srednica + luz))
        return f"{T('Otwór') if walec.otwor else T('Wałek')} Ø{liczba(walec.srednica)} {T('mm')}"

    def _do_konturu(self, znalezione):
        obrys = znalezione if isinstance(znalezione, dop.ObrysZModelu) else znalezione.obrys
        dl, szer = (liczba(x, 1) for x in (obrys.zewnetrzny.BoundBox.XLength, obrys.zewnetrzny.BoundBox.YLength))
        if self.rodzina == "płaska":
            self.dane["ksztalt_obrysu"] = obiekty.Z_MODELU
        elif self.rodzina == "profilowa":
            self.dane["ksztalt_drogi"] = obiekty.Z_MODELU
            if isinstance(znalezione, dop.ObrysZModelu):
                self._zaproponuj_droge(obrys)
        return T("Kontur {0} × {1} mm, otworów na śruby: {2}").format(dl, szer, len(obrys.otwory))

    def _zaproponuj_droge(self, obrys):
        projekt = Projekt(self.kod, {**self.dane, "ksztalt_drogi": "prostokąt"}, self._wlasny_przekroj())
        szer = max(projekt.zabudowa.szerokosc, projekt.przekroj.szerokosc())
        self.dane["odsuniecie_konturu"] = dop.zaproponuj_odsuniecie(obrys, szer)
        self.dane["promien_konturu"] = max(self.dane["promien_konturu"], round(szer / 2 + 1, 1))


def _czytaj_dobor(obj):
    """Zapis z nowszej wersji może znać przypadek, którego tu nie ma; wtedy go pomijamy."""
    try:
        przypadek, pomiary = json.loads(getattr(obj, "PomiaryDoboru", "") or "null")
    except (TypeError, ValueError):
        return None
    return (przypadek, pomiary) if przypadek in dobor.PRZYPADKI else None


def dokument():
    return App.ActiveDocument or App.newDocument("Uszczelka")


__all__ = ["BLEDY", "DO_WYWINIECIA", "Stan", "dokument", "grupy", "rodzina_kodu"]
