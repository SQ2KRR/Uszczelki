"""Obiekty zależne od uszczelki: rowek, części współpracujące, kopia w innej
postaci, tuleje dystansowe i dźwignia przyssawki. Zmiana uszczelki
przelicza je razem z nią."""

import FreeCAD as App
import Part

from . import dopasowanie as dop
from . import bryly_przyssawek, plaskie, przyssawki, rowki, specjalne
from .bryly import przesunieta
from .jezyk import T
from .kontur import BladGeometrii
from .obiekty import (Podstawa, Z_MODELU, bryla_uszczelki, dodaj_wlasciwosci, droga_uszczelki, nowy, odczytaj, projekt_obiektu, rodzina,
                      rozpoznane_zrodlo, ustaw, wartosci_plaskiej, wartosci_specjalnej)
from .obliczenia import W_OTWORZE, W_WALKU
from .parametry import wartosci
from .projekt import DO_WYWINIECIA, POSTACIE, ROBOCZA, W_ZABUDOWIE
from .uwagi import liczba

CZESCI = ("dolna lub wewnętrzna", "górna lub zewnętrzna")


class Zalezny(Podstawa):
    """Obiekt z odnośnikiem do uszczelki, ustawiony w tym samym miejscu."""

    def przygotuj(self, obj):
        super().przygotuj(obj)
        if "Uszczelka" not in obj.PropertiesList:
            obj.addProperty("App::PropertyLinkGlobal", "Uszczelka", "Powiązanie", "Uszczelka, od której zależy ten obiekt.")

    def uszczelka(self, obj):
        if obj.Uszczelka is None:
            raise BladGeometrii(T("Obiekt stracił swoją uszczelkę. Wskaż ją we właściwości „Uszczelka”."))
        return obj.Uszczelka

    @staticmethod
    def _przy_uszczelce(obj):
        if not obj.Placement.isSame(obj.Uszczelka.Placement, 1e-7):
            obj.Placement = obj.Uszczelka.Placement


class Rowek(Zalezny):
    """Bryła narzędziowa zależna od uszczelki: zmiana uszczelki zmienia rowek."""
    rodzina = "rowek"

    def przygotuj(self, obj):
        super().przygotuj(obj)
        dodaj_wlasciwosci(obj, rowki.PARAMETRY, "Rowek")

    def execute(self, obj):
        u = self.uszczelka(obj)
        w = wartosci(rowki.PARAMETRY, odczytaj(obj, rowki.PARAMETRY))
        obj.Shape, opis = _gniazdo(u, w) if rodzina(u) == "specjalna" else _rowek(u, w)
        self._przy_uszczelce(obj)
        obj.Wyniki, obj.Uwagi = opis, []


def _rowek(uszczelka, w):
    projekt = projekt_obiektu(uszczelka)
    droga, _ = droga_uszczelki(uszczelka, projekt)
    z = projekt.zabudowa
    return rowki.narzedzie(projekt, w, droga), [T("Głębokość: {0} mm").format(liczba(z.glebokosc + w.luz_glebokosci, 2)),
                                                T("Szerokość: {0} mm").format(liczba(z.szerokosc + w.luz_szerokosci, 2))]


def _gniazdo(uszczelka, w):
    if uszczelka.Kod not in specjalne.W_SCIANCE:
        raise BladGeometrii(T("Gniazdo można wyciąć tylko dla przepustu i zaślepki."))
    p = wartosci_specjalnej(uszczelka)
    bryla = rowki.gniazdo_przepustu(p.srednica_otworu, p.grubosc_scianki, w.faza_krawedzi)
    return przesunieta(bryla, App.Vector(0, 0, p.grubosc_kolnierza)), [T("Średnica: {0} mm").format(liczba(p.srednica_otworu, 2))]


class CzescWspolpracujaca(Zalezny):
    """Wycinek obudowy, pokrywy, wałka albo tulei do obejrzenia złożenia."""
    rodzina = "pokaz"

    def przygotuj(self, obj):
        super().przygotuj(obj)
        if "Czesc" in obj.PropertiesList:
            return
        obj.addProperty("App::PropertyLinkGlobal", "Rowek", "Powiązanie", "Narzędzie rowka, którym wycięta jest część.")
        obj.addProperty("App::PropertyEnumeration", "Czesc", "Złożenie", "Która z dwóch części.")
        obj.Czesc = list(CZESCI)
        obj.addProperty("App::PropertyBool", "OdslonWnetrze", "Złożenie", "Usuwa ćwiartkę części, żeby było widać uszczelkę w rowku.")
        obj.OdslonWnetrze = True

    def execute(self, obj):
        u = self.uszczelka(obj)
        projekt = projekt_obiektu(u)
        droga, _ = droga_uszczelki(u, projekt)
        w = wartosci(rowki.PARAMETRY, odczytaj(obj.Rowek, rowki.PARAMETRY) if obj.Rowek else {})
        bryla = rowki.czesci_pokazowe(projekt, w, droga)[CZESCI.index(obj.Czesc)]
        obj.Shape = _bez_cwiartki(bryla) if obj.OdslonWnetrze else bryla
        self._przy_uszczelce(obj)
        obj.Wyniki, obj.Uwagi = [], []


def _bez_cwiartki(bryla):
    b = bryla.BoundBox
    naroznik = Part.makeBox(b.XMax + 1, -b.YMin + 1, b.ZLength + 2, App.Vector(0, b.YMin - 1, b.ZMin - 1))
    return bryla.cut(naroznik)


class KopiaPostaci(Zalezny):
    """Ta sama uszczelka w innej postaci, np. przed wywinięciem i po nim.

    Położenie jest swobodne: kopia ma stać obok, a nie w uszczelce.
    """
    rodzina = "kopia"

    def przygotuj(self, obj):
        super().przygotuj(obj)
        if "Postac" not in obj.PropertiesList:
            obj.addProperty("App::PropertyEnumeration", "Postac", "Powiązanie", "Postać geometrii pokazana w kopii.")
            obj.Postac = list(POSTACIE)

    def execute(self, obj):
        u = self.uszczelka(obj)
        projekt = projekt_obiektu(u)
        droga, _ = droga_uszczelki(u, projekt)
        # Przypisanie kształtu zeruje położenie, a kopię użytkownik mógł przesunąć.
        polozenie = obj.Placement
        obj.Shape = bryla_uszczelki(projekt, obj.Postac, droga)
        obj.Placement = polozenie
        obj.Wyniki, obj.Uwagi = [], []


class Tuleje(Zalezny):
    """Sztywne tuleje w otworach śrub; ograniczają zgniot uszczelki płaskiej."""
    rodzina = "tuleje"

    def execute(self, obj):
        u = self.uszczelka(obj)
        w = wartosci_plaskiej(u)
        lista = plaskie.tuleje(w, otwory_uszczelki(u, w), u.Zgniot)
        obj.Shape = Part.makeCompound(lista)
        self._przy_uszczelce(obj)
        obj.Wyniki = [T("Liczba tulei: {0}").format(len(lista)), T("Wysokość: {0} mm").format(liczba(w.grubosc * (1 - u.Zgniot / 100), 2))]
        obj.Uwagi = [T("○ Tuleje drukuj ze sztywnego materiału albo utnij z rurki.")]


def otwory_uszczelki(uszczelka, w):
    """[(x, y, średnica śruby)] z układu otworów i z modelu źródłowego."""
    otwory = plaskie.otwory_z_ukladu(w)
    if w.ksztalt_obrysu == Z_MODELU:
        pominiete = dop.numery(uszczelka.PominieteOtwory)
        otwory += [o for nr, o in enumerate(rozpoznane_zrodlo(uszczelka).otwory, 1) if nr not in pominiete]
    if not otwory:
        raise BladGeometrii(T("Ta uszczelka nie ma otworów na śruby, więc nie ma gdzie wstawić tulei."))
    return otwory


class CzescDzwigni(Zalezny):
    """Jedna część mechanizmu, który napina przyssawkę."""
    rodzina = "dźwignia"

    def przygotuj(self, obj):
        super().przygotuj(obj)
        if "Czesc" in obj.PropertiesList:
            return
        obj.addProperty("App::PropertyEnumeration", "Czesc", "Dźwignia", "Która część zestawu.")
        obj.Czesc = list(bryly_przyssawek.CZESCI)
        obj.addProperty("App::PropertyBool", "Zamknieta", "Dźwignia", "Pokazuje rączkę opuszczoną. Druk zawsze używa tej samej części.")

    def execute(self, obj):
        u = self.uszczelka(obj)
        w = wartosci_przyssawki(u)
        obj.Shape = bryly_przyssawek.czesc_dzwigni(obj.Czesc, w, obj.Zamknieta)
        self._przy_uszczelce(obj)
        obj.Wyniki = [T("Skok: {0} mm").format(liczba(w.skok, 1)), T("Oś: {0}").format(przyssawki.opis_osi(w))]
        obj.Uwagi = [T("○ Drukuj ze sztywnego materiału, np. PETG. Na stole leży wierzchem w dół, bez podpór.")
                     if obj.Czesc != bryly_przyssawek.SWORZEN else T("○ Tego nie drukujesz. Oś to {0}.").format(przyssawki.opis_osi(w))]


def wartosci_przyssawki(uszczelka):
    if getattr(uszczelka, "Kod", "") != "przyssawka":
        raise BladGeometrii(T("Dźwignia pasuje tylko do przyssawki."))
    return wartosci_specjalnej(uszczelka)


# --- Tworzenie -----------------------------------------------------------------

def _zalezny(uszczelka, nazwa, etykieta, klasa, przezroczystosc=0):
    obj = nowy(uszczelka.Document, nazwa, etykieta, klasa)
    obj.Uszczelka = uszczelka
    if App.GuiUp:
        obj.ViewObject.Transparency = przezroczystosc
    return obj


def utworz_rowek(uszczelka, dane=None):
    obj = _zalezny(uszczelka, "RowekUszczelki", T("Rowek (narzędzie) – {0}").format(uszczelka.Label), Rowek, 60)
    ustaw(obj, rowki.PARAMETRY, dane or {})
    return obj


def rowek_uszczelki(uszczelka):
    return next((o for o in uszczelka.Document.Objects if rodzina(o) == "rowek" and o.Uszczelka is uszczelka), None)


def utworz_zlozenie(uszczelka, rowek=None):
    """Dwie części współpracujące i uszczelka w położeniu po założeniu."""
    czesci, rowek = [], rowek or rowek_uszczelki(uszczelka)
    if rowek and App.GuiUp:
        rowek.ViewObject.Visibility = False
    etykiety = (T("Wałek"), T("Tuleja")) if uszczelka.Zabudowa in (W_WALKU, W_OTWORZE) else (T("Podstawa"), T("Pokrywa"))
    for nazwa, etykieta in zip(CZESCI, etykiety):
        obj = _zalezny(uszczelka, "CzescWspolpracujaca", T("{0} – wycinek pokazowy").format(etykieta), CzescWspolpracujaca, 70)
        obj.Rowek, obj.Czesc = rowek, nazwa
        czesci.append(obj)
    uszczelka.Postac = W_ZABUDOWIE
    return czesci


def utworz_porownanie(uszczelka):
    """Kopia obok uszczelki: przed wywinięciem albo – gdy ta jest przed – po nim."""
    projekt = projekt_obiektu(uszczelka)
    if projekt.wywiniecie is None:
        raise BladGeometrii(T("Porównanie dotyczy uszczelek promieniowych: na wałku albo w otworze."))
    druga = ROBOCZA if uszczelka.Postac == DO_WYWINIECIA else DO_WYWINIECIA
    obj = _zalezny(uszczelka, "KopiaPostaci", f"{uszczelka.Label} – {T(druga)}", KopiaPostaci)
    obj.Postac = druga
    obj.Placement.Base = uszczelka.Placement.Base + App.Vector(uszczelka.Shape.BoundBox.XLength * 1.15 + 10, 0, 0)
    return obj


def utworz_tuleje(uszczelka):
    return _zalezny(uszczelka, "TulejeDystansowe", T("Tuleje dystansowe – {0}").format(uszczelka.Label), Tuleje)


def czesci_dzwigni(uszczelka):
    return [o for o in uszczelka.Document.Objects if rodzina(o) == "dźwignia" and o.Uszczelka is uszczelka]


def utworz_dzwignie(uszczelka):
    """Cały mechanizm napinający. Kolejne wywołanie dokłada brakujące części i usuwa zbędne cięgno."""
    if wartosci_przyssawki(uszczelka).zakonczenie != przyssawki.DZWIGNIA:
        raise BladGeometrii(T("Najpierw zmień zakończenie przyssawki na „dźwignia”."))
    potrzebne = bryly_przyssawek.potrzebne_czesci(wartosci_przyssawki(uszczelka))
    istniejace = {o.Czesc: o for o in czesci_dzwigni(uszczelka)}
    for nazwa in set(istniejace) - set(potrzebne):
        uszczelka.Document.removeObject(istniejace[nazwa].Name)
    zamknieta = any(o.Zamknieta for n, o in istniejace.items() if n in potrzebne)
    return [istniejace.get(nazwa) or _czesc_dzwigni(uszczelka, nazwa, zamknieta) for nazwa in potrzebne]


def _czesc_dzwigni(uszczelka, nazwa, zamknieta):
    obj = _zalezny(uszczelka, "CzescDzwigni", f"{T(nazwa).capitalize()} – {uszczelka.Label}", CzescDzwigni)
    obj.Czesc, obj.Zamknieta = nazwa, zamknieta
    return obj


def mechanizm_niepelny(uszczelka):
    """Po zmianie trzpienia w istniejącym zestawie brakuje cięgna albo jest go o jedno za dużo."""
    czesci = {o.Czesc for o in czesci_dzwigni(uszczelka)}
    return czesci != set(bryly_przyssawek.potrzebne_czesci(wartosci_przyssawki(uszczelka)))


def usun_dzwignie(uszczelka):
    for obj in czesci_dzwigni(uszczelka):
        uszczelka.Document.removeObject(obj.Name)


def zamknij_dzwignie(uszczelka, zamknieta):
    for obj in czesci_dzwigni(uszczelka):
        obj.Zamknieta = zamknieta


def wytnij(cel, narzedzie):
    """Part::Cut zostawia oryginał nietknięty; usunięcie wycięcia cofa zmianę."""
    wyciecie = cel.Document.addObject("Part::Cut", "ZRowkiem")
    wyciecie.Base, wyciecie.Tool = cel, narzedzie
    wyciecie.Label = T("{0} z rowkiem").format(cel.Label)
    if App.GuiUp:
        cel.ViewObject.Visibility = narzedzie.ViewObject.Visibility = False
        for nazwa in ("ShapeColor", "Transparency"):
            if hasattr(cel.ViewObject, nazwa):
                setattr(wyciecie.ViewObject, nazwa, getattr(cel.ViewObject, nazwa))
    return wyciecie
