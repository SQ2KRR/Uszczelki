"""Projekt jednej uszczelki: przekrój, droga, zabudowa i druk razem.

Moduł łączy bibliotekę przekrojów z obliczeniami i nie zna FreeCAD.
Obiekt w dokumencie, panel i interfejs dla innych dodatków pytają
o wyniki tylko tutaj, dlatego zawsze widzą te same liczby.
"""

import math
from functools import cached_property

from . import obliczenia as obl
from . import technologia as tech
from . import warga_osiowa
from . import wywijanie as wyw
from .jezyk import T
from .kontur import BladGeometrii, skalowanie
from .materialy import znajdz
from .parametry import LICZBA, PROCENT, Parametr, tak_nie, wartosci, wybor
from .przekroje import poczatkowe
from .przekroje import rodzaj as rodzaj_przekroju
from .uklad import DO_SRODKA, KIERUNKI, KSZTALTY_DROGI, NA_ZEWNATRZ, ODCINEK, OKRAG, PIONOWE, W_GORE, ustaw_przekroj
from .uwagi import informacja, liczba, ostrzezenie, posortowane

WEWNETRZNA, ZEWNETRZNA, PODZIALOWA = "średnica wewnętrzna", "średnica zewnętrzna", "średnica podziałowa"
ROBOCZA, W_ZABUDOWIE, DO_DRUKU, DO_WYWINIECIA = "robocza (luzem)", "w zabudowie", "do druku", "do wywinięcia"
POSTACIE = (ROBOCZA, W_ZABUDOWIE, DO_DRUKU, DO_WYWINIECIA)

PARAMETRY_DROGI = (
    wybor("ksztalt_drogi", "Kształt uszczelki", KSZTALTY_DROGI, "Linia, wzdłuż której biegnie przekrój. „Kontur z modelu” "
          "bierze obrys z zaznaczonej ściany, krawędzi albo szkicu. „Odcinek prosty” to taśma do przycięcia."),
    wybor("wymiar_nadrzedny", "Wymiar nadrzędny", (WEWNETRZNA, ZEWNETRZNA, PODZIALOWA), "Która średnica jest zadana. "
          "Pozostałe program przeliczy."),
    Parametr("srednica", "Średnica", 40.0, "Średnica pierścienia według wybranego wymiaru nadrzędnego.", 1, 2000, symbol="D"),
    Parametr("dlugosc_konturu", "Długość konturu", 80.0, "Długość linii środkowej uszczelki; dla wielokąta średnica okręgu "
             "przez wierzchołki, dla odcinka prostego długość taśmy.", 2, 2000, symbol="L"),
    Parametr("szerokosc_konturu", "Szerokość konturu", 60.0, "Szerokość linii środkowej uszczelki.", 2, 2000, symbol="W"),
    Parametr("promien_konturu", "Promień naroży", 8.0, "Promień linii środkowej w narożach. Musi być większy od połowy "
             "szerokości przekroju.", 0, 1000, symbol="R"),
    Parametr("liczba_bokow", "Liczba boków", 6, "Liczba boków wielokąta.", 3, 24, LICZBA),
    Parametr("odsuniecie_konturu", "Odsunięcie od konturu", -4.0, "Odległość środka uszczelki od konturu z modelu. "
             "Ujemna prowadzi ją do wewnątrz, dodatnia na zewnątrz.", -500, 500),
)

PARAMETRY_ZABUDOWY = (
    wybor("zabudowa", "Sposób zabudowy", obl.ZABUDOWY, "Czołowa: uszczelka w płaskiej powierzchni, dociskana pokrywą. "
          "Na wałku: podstawa na wałku, praca na zewnątrz. W otworze: podstawa w otworze, praca do środka."),
    wybor("kierunek_swobodny", "Strona robocza", KIERUNKI, "Dokąd patrzy strona robocza, gdy nie ma zabudowy."),
    wybor("praca", "Rodzaj pracy", obl.RODZAJE_PRACY, "Spoczynkowa: części się nie poruszają. Ruchowa jest eksperymentem.",
          zaawansowany=True),
    Parametr("srednica_walka", "Średnica wałka", 40.0, "Średnica wałka albo czopa.", 1, 2000, symbol="d"),
    Parametr("srednica_otworu", "Średnica otworu", 40.4, "Średnica otworu, w który wchodzi wałek.", 1, 2000, symbol="D"),
    tak_nie("bez_rowka", "Bez rowka", False, "Podstawa leży wprost na wałku, w otworze albo na powierzchni. Zgniot wynika wtedy ze "
            "szczeliny."),
    Parametr("zgniot", "Zgniot", 20.0, "O ile procent wysokość przekroju maleje po złożeniu. Dla twardego TPU zacznij od "
             "10–20% i sprawdź próbką.", 0, 60, PROCENT, symbol="s"),
    Parametr("wypelnienie_rowka", "Wypełnienie rowka", 80.0, "Ile wolnego pola rowka zajmuje uszczelka. Producenci podają "
             "najwyżej 85%.", 40, 110, PROCENT, zaawansowany=True),
    Parametr("naciag", "Naciąg pierścienia", 3.0, "Rozciągnięcie pierścienia na wałku. W otworze to nadwyżka średnicy "
             "zewnętrznej.", 0, 30, PROCENT, zaawansowany=True),
    Parametr("szczelina", "Szczelina między częściami", 0.0, "Odległość powierzchni po złożeniu. Zero: pokrywa siada "
             "na obudowie.", 0, 20, zaawansowany=True),
    Parametr("glebokosc_rowka", "Głębokość istniejącego rowka", 0.0, "Zero: rowek wynika ze zgniotu. Wartość większa od "
             "zera: zgniot wynika z tej głębokości.", 0, 100, zaawansowany=True),
    Parametr("szerokosc_rowka", "Szerokość istniejącego rowka", 0.0, "Zero: szerokość wynika z wypełnienia rowka.", 0, 200,
             zaawansowany=True),
    Parametr("obroty", "Obroty wałka", 0.0, "Do obliczenia prędkości obwodowej.", 0, 100000, "obr/min", zaawansowany=True),
    Parametr("liczba_odpowietrzen", "Odpowietrzenia komór", 0, "Ile otworków łączy komorę ze spodem. Bez nich zamknięte "
             "powietrze usztywnia uszczelkę.", 0, 200, LICZBA),
    Parametr("srednica_odpowietrzen", "Średnica odpowietrzeń", 1.0, "Średnica otworków w dnie komory.", 0.2, 10, zaawansowany=True),
)

PARAMETRY_DRUKU = (
    Parametr("material", "Materiał", "Bambu TPU 95A HF", "Profil z biblioteki materiałów. Decyduje o masie, ostrzeżeniach "
             "i ustawieniach druku.", jednostka="tekst"),
    wybor("dysza", "Dysza", ("0,4", "0,2", "0,6", "0,8"), "Średnica dyszy w milimetrach. Od niej zależy najcieńsza warga "
          "i ścianka."),
    Parametr("warstwa", "Wysokość warstwy", 0.2, "Zero wybiera typową dla dyszy. Wartość jest przycinana do zakresu dyszy.",
             0, 0.6, symbol="", zaawansowany=True),
    wybor("struktura", "Budowa wnętrza", tech.STRUKTURY, "Szczelna: pełny materiał z ciągłych obrysów. Miękka: rzadkie "
          "wypełnienie w zamkniętej powłoce."),
    Parametr("obrysy", "Liczba obrysów", 2, "Obrysy zewnętrzne w strukturze miękkiej i hybrydowej.", 1, 20, LICZBA, zaawansowany=True),
    Parametr("wypelnienie_druku", "Wypełnienie", 15.0, "Gęstość wypełnienia w strukturze miękkiej i hybrydowej.", 5, 100, PROCENT),
    Parametr("skurcz_xy", "Skurcz w poziomie", 0.0, "Z pomiaru próbki kalibracyjnej. Geometria do druku jest o tyle powiększana.",
             -5, 10, PROCENT, zaawansowany=True),
    Parametr("skurcz_z", "Skurcz w pionie", 0.0, "Z pomiaru próbki kalibracyjnej, dla wysokości.", -5, 10, PROCENT, zaawansowany=True),
    Parametr("korekta_srednicy", "Korekta średnicy", 0.0, "Dodawana do średnicy pierścienia w geometrii do druku, gdy drukarka "
             "stale myli wymiar.", -5, 5, zaawansowany=True),
)

PARAMETRY_WSPOLNE = PARAMETRY_DROGI + PARAMETRY_ZABUDOWY + PARAMETRY_DRUKU
STOL = 256.0  # mm, bok stołu Bambu Lab X2D
_KIERUNEK_ZABUDOWY = {obl.OSIOWA: W_GORE, obl.W_WALKU: NA_ZEWNATRZ, obl.W_OTWORZE: DO_SRODKA}


class Projekt:
    """Wyniki dla jednego zestawu parametrów. Obiekt jest niezmienny –
    po zmianie wymiaru tworzy się nowy, więc nic nie zostaje przestarzałe."""

    def __init__(self, kod, podane=None, przekroj=None, sciezka_jest_okregiem=None):
        self.kod = kod
        self.podane = {**poczatkowe(kod), **(podane or {})}
        self.w = wartosci(PARAMETRY_WSPOLNE, self.podane)
        self._wlasny = przekroj
        self.pierscieniowy = self.w.ksztalt_drogi == OKRAG if sciezka_jest_okregiem is None else sciezka_jest_okregiem

    # --- Przekrój ---

    @cached_property
    def rodzaj(self):
        return None if self._wlasny else rodzaj_przekroju(self.kod)

    @cached_property
    def wartosci_przekroju(self):
        return wartosci(self.rodzaj.parametry, self.podane) if self.rodzaj else None

    @cached_property
    def przekroj(self):
        przekroj = self._wlasny or self.rodzaj.buduj(self.podane)
        tech.sprawdz_geometrie(przekroj)
        return przekroj

    @cached_property
    def bezstykowy(self):
        return bool(self.rodzaj and self.rodzaj.bezstykowy)

    # --- Zabudowa ---

    @cached_property
    def zabudowa_rodzaj(self):
        """Uszczelka po konturze nie ma wałka ani otworu – zostaje zabudowa czołowa.
        Warga pod czapkę musi jednak dalej patrzeć w bok, więc tylko traci obliczenia."""
        if self.bezstykowy:
            return obl.SWOBODNA
        if self.w.zabudowa not in (obl.W_WALKU, obl.W_OTWORZE) or self.pierscieniowy:
            return self.w.zabudowa
        return obl.SWOBODNA if self.ma_warge_osiowa else obl.OSIOWA

    @cached_property
    def kierunek(self):
        if self.bezstykowy:
            return W_GORE
        if self.ma_warge_osiowa and self.w.zabudowa in (obl.W_WALKU, obl.W_OTWORZE):
            return _KIERUNEK_ZABUDOWY[self.w.zabudowa]
        return _KIERUNEK_ZABUDOWY.get(self.zabudowa_rodzaj, self.w.kierunek_swobodny)

    @cached_property
    def zabudowa(self):
        w = self.w
        z = obl.dobierz_zabudowe(self.zabudowa_rodzaj, self.przekroj, w.zgniot, w.wypelnienie_rowka, w.naciag, w.szczelina,
                                 w.srednica_walka, w.srednica_otworu, w.glebokosc_rowka, w.szerokosc_rowka, w.bez_rowka)
        z.uwagi = obl.ocen_zabudowe(z, w.praca, w.obroty, w.srednica_walka, self.ma_warge_osiowa)
        return z

    @cached_property
    def ma_warge_osiowa(self):
        return bool(self.rodzaj and self.rodzaj.warga_osiowa)

    @cached_property
    def praca_wargi(self):
        """Ugięcie i docisk wargi pod czapkę; None dla innych przekrojów."""
        z = self.zabudowa
        if not self.ma_warge_osiowa or z.rodzaj == obl.SWOBODNA:
            return None
        return warga_osiowa.praca(self.wartosci_przekroju, z.wysokosc_po_naciagnieciu, z.wysokosc_wolna, self._promien_styku(),
                                  (self.material or {}).get("modul"))

    def _promien_styku(self):
        """Promień powierzchni, której dotyka strona robocza; zero, gdy to nie pierścień promieniowy."""
        z = self.zabudowa
        return z.promien_dna + (z.wysokosc_wolna if z.rodzaj == obl.W_WALKU else -z.wysokosc_wolna) if z.promien_dna else 0.0

    # --- Promienie i postacie ---

    @cached_property
    def promien(self):
        """Promień odniesienia luzem: środek szerokości albo podstawa (patrz `uklad`)."""
        if self.zabudowa_rodzaj in (obl.W_WALKU, obl.W_OTWORZE):
            return self.zabudowa.promien_podstawy
        polowa = self.w.srednica / 2
        gleboko = self.przekroj.szerokosc() if self.kierunek in PIONOWE else self.przekroj.wysokosc()
        wewnetrzny = polowa - {WEWNETRZNA: 0, ZEWNETRZNA: gleboko, PODZIALOWA: gleboko / 2}[self.w.wymiar_nadrzedny]
        return self._promien_z_wewnetrznego(wewnetrzny, gleboko)

    def _promien_z_wewnetrznego(self, wewnetrzny, gleboko):
        if self.kierunek in PIONOWE:
            return wewnetrzny - self.przekroj.zakres()[0]
        return wewnetrzny if self.kierunek == NA_ZEWNATRZ else wewnetrzny + gleboko

    def srednice(self):
        """(wewnętrzna, zewnętrzna, podziałowa) pierścienia luzem."""
        u0, u1, *_ = ustaw_przekroj(self.przekroj, self.kierunek, self.promien).zakres()
        return 2 * u0, 2 * u1, u0 + u1

    @cached_property
    def wywiniecie(self):
        """Analiza wywijania albo None, gdy nie ma czego wywijać."""
        if not self.pierscieniowy or self.kierunek in PIONOWE or self.ma_warge_osiowa:
            return None
        srednica, naciag = 2 * self.promien, 0.0
        if self.zabudowa_rodzaj != obl.SWOBODNA:
            srednica, naciag = 2 * self.zabudowa.promien_dna, self.w.naciag
        kierunek = wyw.DO_WALKA if self.kierunek == NA_ZEWNATRZ else wyw.DO_OTWORU
        warga = wyw.najdluzsza_warga(self.wartosci_przekroju) if self.wartosci_przekroju else None
        m = self.material or {}
        return wyw.analizuj(self.przekroj, srednica, kierunek, naciag, warga, m.get("modul"), m.get("odksztalcenie_dop"))

    def ulozenie(self, postac):
        """(przekrój, kierunek, promień) dla wybranej postaci geometrii."""
        if postac == W_ZABUDOWIE:
            return self._ulozenie_w_zabudowie()
        if postac == DO_DRUKU:
            return self._ulozenie_do_druku()
        if postac == DO_WYWINIECIA:
            return self._ulozenie_do_wywiniecia()
        return self.przekroj, self.kierunek, self.promien

    def _ulozenie_w_zabudowie(self):
        z = self.zabudowa
        if z.rodzaj != obl.W_WALKU:
            return self.przekroj, self.kierunek, z.promien_dna or self.promien
        # Naciągnięty pierścień chudnie w obu wymiarach przekroju jednakowo.
        k = z.wysokosc_po_naciagnieciu / self.przekroj.wysokosc()
        return self.przekroj.przeksztalc(skalowanie(k, k)), self.kierunek, z.promien_dna

    def _ulozenie_do_druku(self):
        """Pierścień promieniowy drukuje się w położeniu roboczym, bo bez wywijania
        nie da się go obrócić na bok; można go tylko postawić drugą stroną do
        góry. Czołowy kładzie się na szerszą płaską stronę."""
        if self.kierunek not in PIONOWE:
            odwrocony = tech.odwroc_do_druku(self.przekroj_na_stole(False))
            przekroj = self.przekroj.przeksztalc(skalowanie(-1, 1)) if odwrocony else self.przekroj
            return self._ze_skurczem(przekroj, self.kierunek, self.promien, pionowy_przekroj=False)
        plaski = tech.przekroj_do_druku(self.przekroj)
        return self._ze_skurczem(plaski, W_GORE, self.promien, pionowy_przekroj=True)

    def _ulozenie_do_wywiniecia(self):
        if self.ma_warge_osiowa:
            raise BladGeometrii(T("Warga pod czapkę drukuje się od razu w położeniu roboczym. Wybierz widok „Na stole”."))
        if not self.wywiniecie:
            raise BladGeometrii(T("Wywija się tylko pierścienie na wałek albo do otworu. Zmień sposób zabudowy."))
        promien = self.wywiniecie.promien_druku - self.przekroj.momenty().su
        return self._ze_skurczem(self.przekroj, W_GORE, promien, pionowy_przekroj=True)

    def _ze_skurczem(self, przekroj, kierunek, promien, pionowy_przekroj):
        kxy, kz = (obl.ze_skurczem(1, s) for s in (self.w.skurcz_xy, self.w.skurcz_z))
        skala = skalowanie(kxy, kz) if pionowy_przekroj else skalowanie(kz, kxy)
        return przekroj.przeksztalc(skala), kierunek, (promien + self.w.korekta_srednicy / 2) * kxy

    def skala_drogi(self, postac):
        """Powiększenie konturu w geometrii do druku (tylko uszczelki po konturze)."""
        return obl.ze_skurczem(1, self.w.skurcz_xy) if postac in (DO_DRUKU, DO_WYWINIECIA) else 1.0

    def przesuniecie_z(self, postac):
        """Zerem jest powierzchnia uszczelniana, a dla wałka środek rowka."""
        if postac in (DO_DRUKU, DO_WYWINIECIA):
            return 0.0
        if self.zabudowa_rodzaj == obl.OSIOWA:
            return -self.zabudowa.glebokosc
        return 0.0 if self.kierunek in PIONOWE else -self.ulozenie(postac)[0].szerokosc() / 2

    # --- Druk ---

    @cached_property
    def material(self):
        return znajdz(self.w.material)

    @cached_property
    def druk(self):
        w = self.w
        dysza = tech.najblizsza_dysza(float(w.dysza.replace(",", ".")))
        return tech.Druk(dysza, tech.dobierz_warstwe(dysza, w.warstwa), w.struktura, w.obrysy, w.wypelnienie_druku)

    def przekroj_na_stole(self, wywijany):
        """Przekrój tak, jak leży podczas druku: oś pozioma to promień."""
        if self.kierunek in PIONOWE or wywijany:
            return self.przekroj
        return ustaw_przekroj(self.przekroj, self.kierunek, 100.0)

    def uwagi(self, postac=ROBOCZA):
        """Wszystkie uwagi, najważniejsze najpierw."""
        wywijany = postac == DO_WYWINIECIA
        warga = wyw.najdluzsza_warga(self.wartosci_przekroju) if self.wartosci_przekroju else None
        uwagi = [informacja(t) for t in self.przekroj.uwagi]
        uwagi += tech.kontrola_druku(self.przekroj_na_stole(wywijany), self.druk, self.material, warga, self.ma_warge_osiowa)
        uwagi += self.zabudowa.uwagi
        if self.praca_wargi:
            uwagi += warga_osiowa.ocena(self.wartosci_przekroju, self.praca_wargi, self.zabudowa.szczelina)
        if wywijany and self.wywiniecie:
            uwagi += self.wywiniecie.uwagi
        uwagi += self._uwagi_komory() + self._uwagi_dlugosci()
        return posortowane(uwagi)

    def _uwagi_komory(self):
        if self.przekroj.komory and not self.w.liczba_odpowietrzen:
            return [informacja(T("Komora jest zamknięta. Uwięzione powietrze usztywnia uszczelkę i zmienia nacisk z temperaturą; odpowietrzenia to "
                                 "usuwają, ale otwierają drogę wodzie od spodu."))]
        return []

    @property
    def tasma(self):
        return self.w.ksztalt_drogi == ODCINEK

    def _uwagi_dlugosci(self):
        if not self.tasma:
            return []
        obrzeze = informacja(T("Prostą taśmę drukuj z obrzeżem 3 mm, żeby się nie przewróciła. Projekt i profile z dodatku już je mają."))
        if self.w.dlugosc_konturu <= STOL - 10:
            return [obrzeze]
        return [obrzeze, ostrzezenie(T("Taśma {0} mm nie zmieści się prosto na stole {1} mm. Podziel ją na krótsze odcinki; końce utnij prosto i "
                                       "sklej.").format(liczba(self.w.dlugosc_konturu, 0), liczba(STOL, 0)))]

    # --- Wyniki ---

    def wyniki(self):
        """[(klucz wzoru, etykieta, wartość, jednostka)] do panelu i dokumentacji."""
        z, m = self.zabudowa, self.przekroj.momenty()
        wynik = [("pole", "Pole przekroju", m.pole, "mm²")]
        if self.pierscieniowy:
            wynik += self._wyniki_pierscienia()
        if self.praca_wargi:
            wynik += self._wyniki_wargi()
        elif z.rodzaj != obl.SWOBODNA:
            wynik += [("zgniot", "Zgniot", z.zgniot, "%"), ("", "Wysokość po złożeniu", z.wysokosc_wolna, "mm")]
        if z.glebokosc > 0:
            wynik += [("wypelnienie", "Wypełnienie rowka", z.wypelnienie, "%"), ("", "Głębokość rowka", z.glebokosc, "mm"),
                      ("", "Szerokość rowka", z.szerokosc, "mm"), ("", "Pole rowka", z.glebokosc * z.szerokosc, "mm²")]
        if z.rodzaj == obl.W_WALKU:
            wynik += [("rozciagniecie", "Rozciągnięcie", z.rozciagniecie, "%"),
                      ("zwezenie", "Wysokość po naciągnięciu", z.wysokosc_po_naciagnieciu, "mm")]
        if z.promien_dna:
            wynik.append(("", "Średnica pod podstawą", 2 * z.promien_dna, "mm"))
        return wynik + self._wynik_sily()

    def _wyniki_pierscienia(self):
        d1, d2, dp = self.srednice()
        ciezkosci = ustaw_przekroj(self.przekroj, self.kierunek, self.promien).momenty().su
        return [("", "Średnica wewnętrzna luzem", d1, "mm"), ("", "Średnica zewnętrzna luzem", d2, "mm"),
                ("", "Średnica podziałowa luzem", dp, "mm"), ("obwod", "Obwód", 2 * math.pi * ciezkosci, "mm")]

    def _wyniki_wargi(self):
        p = self.praca_wargi
        z = self.zabudowa
        # Tę średnicę da się sprawdzić suwmiarką na założonym pierścieniu.
        znak = 1 if z.rodzaj == obl.W_WALKU else -1
        wynik = [("", "Średnica wargi w rowku, bez drugiej części", 2 * (z.promien_dna + znak * z.wysokosc_po_naciagnieciu), "mm")] if z.promien_dna else []
        wynik += [("", "Ugięcie wargi", p.ugiecie, "mm"), ("", "Miejsce pod ugiętą wargą", p.zapas, "mm"),
                 ("odksztalcenie_wargi", "Odkształcenie u nasady wargi", p.odksztalcenie, "%")]
        if p.sila:
            wynik += [("sila_wargi", "Szacowany docisk wargi", p.sila, "N/mm"), *self._docisk_obwodu(p.sila)]
        return wynik

    def _docisk_obwodu(self, sila):
        r = self._promien_styku()
        return [("docisk_obwodu", "Docisk na całym obwodzie", 2 * math.pi * r * sila, "N")] if r and self.pierscieniowy else []

    def _wynik_sily(self):
        """Wzór Lindleya dotyczy wyłącznie litego O-ringu o znanym module."""
        if self.kod != "o_ring" or self.w.struktura not in (tech.SZCZELNA, tech.WZMOCNIONA) or not self.material:
            return []
        sila = obl.sila_o_ringu(self.przekroj.szerokosc(), self.zabudowa.zgniot, self.material.get("modul"))
        return [("sila", "Szacowana siła docisku", sila, "N/mm"), *self._docisk_obwodu(sila)] if sila else []

    def opis(self):
        nazwa = T(self.rodzaj.nazwa if self.rodzaj else "Przekrój własny")
        if not self.pierscieniowy:
            return nazwa
        d1, d2, _ = self.srednice()
        return f"{nazwa} {liczba(d1, 1)} × {liczba((d2 - d1) / 2, 1)}"
