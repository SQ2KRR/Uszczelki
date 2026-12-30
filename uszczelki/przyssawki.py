"""Przyssawki: jedna szyjka, trzy czasze i pięć zakończeń.

Czasza leży na stole powierzchnią roboczą w dół. Gładka płyta daje wtedy
gładkie przyleganie, a żadna ścianka nie wisi w powietrzu. Zwykła płytka
miseczka tak nie wyjdzie: jej strop trzeba by podeprzeć od środka, czyli
zostawić ślady podpór tam, gdzie ma być szczelnie.

Moduł nie zna FreeCAD. Bryły uch i uchwytów buduje `bryly_przyssawek`.
"""

import math
from dataclasses import dataclass

from .kontur import BladGeometrii, Przekroj, Wymiar, zaokraglona_lamana
from .parametry import LICZBA, Parametr, tak_nie, wybor
from .uwagi import informacja, liczba, ostrzezenie

PLASKA, DZWONOWA, MIESZKOWA = "płaska", "dzwonowa", "mieszkowa"
CZASZE = (PLASKA, DZWONOWA, MIESZKOWA)
UCHO, UCHWYT, PRZYLACZE, DZWIGNIA, GRZYBEK = ("ucho do ciągnięcia", "uchwyt na wężyk lub rurkę", "przyłącze podciśnienia",
                                              "dźwignia", "grzybek w otwór")
ZAKONCZENIA = (UCHO, UCHWYT, DZWIGNIA, PRZYLACZE, GRZYBEK)

PRZEJSCIE = 2.0          # mm; stożek między czaszą i szyjką rozkłada siłę na większe pole
RYGIEL = 0.3             # mm; o tyle dźwignia przechodzi przez najwyższy punkt i dlatego sama się nie otwiera
BRZEG_POZA_OBUDOWA = 3.0  # mm tarczy, które wystają spod obudowy i uszczelniają
SCIANKA_OBUDOWY, STROP_OBUDOWY, POLICZEK = 3.0, 4.0, 4.5
NAD_SWORZNIEM, SCIECIE_TRZPIENIA = 6.5, 3.0
WSPOLCZYNNIK = 2.0       # Schmalz zaleca co najmniej 2 między siłą teoretyczną i obciążeniem
DLUGOSCI_SRUB = (16, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80)

PARAMETRY = (
    wybor("ksztalt_czaszy", "Czasza", CZASZE, "Płaska: szkło, płytki, gładka blacha. Dzwonowa: powierzchnie wypukłe i nierówne. "
          "Mieszkowa: jak dzwonowa, a do tego nadrabia różnicę wysokości."),
    wybor("zakonczenie", "Zakończenie", ZAKONCZENIA, "Co wyrasta z szyjki. Czasza i szyjka są w każdym wariancie takie same."),
    Parametr("srednica_przyssawki", "Średnica przyssawki", 50.0, "Średnica zewnętrzna czaszy. Siła rośnie z kwadratem średnicy.", 15, 220,
             symbol="D"),
    Parametr("grubosc_brzegu", "Grubość brzegu", 1.0, "Cienki brzeg lepiej układa się na powierzchni. Poniżej czterech warstw łatwo "
             "przecieka.", 0.4, 6, symbol="e"),
    Parametr("grubosc_srodka", "Grubość przy szyjce", 2.4, "Grubość płaskiej tarczy przy szyjce. Grubsza trudniej się unosi.", 0.8, 15,
             symbol="s", zaawansowany=True),
    Parametr("grubosc_czaszy", "Ścianka czaszy", 1.2, "Grubość ścianki dzwonu i mieszka.", 0.6, 8, symbol="t", zaawansowany=True),
    Parametr("szerokosc_wargi", "Szerokość wargi", 3.0, "Płaski, miękki pierścień wokół dzwonu. To on uszczelnia.", 0, 25, zaawansowany=True),
    Parametr("liczba_fald_czaszy", "Liczba fałd", 1, "Każda fałda dodaje skok i miękkość.", 1, 6, LICZBA),
    Parametr("glebokosc_faldy", "Głębokość fałdy", 4.0, "Wysięg fałdy. Wysokość jest dwa razy większa, żeby druk nie potrzebował podpór.",
             1.5, 25, zaawansowany=True),
    Parametr("srednica_szyjki", "Średnica szyjki", 14.0, "Wspólna dla wszystkich zakończeń. Program ją powiększa, gdy zakończenie jest "
             "większe.", 6, 60, symbol="n", zaawansowany=True),
    tak_nie("jezyczek", "Języczek do odklejania", True, "Pociągnij za niego, żeby wpuścić powietrze i zdjąć przyssawkę."),
    Parametr("otwor_ucha", "Otwór ucha", 20.0, "Na palec, linkę albo karabińczyk. Ma spiczasty dach, żeby wydrukował się bez podpór.", 4, 60),
    Parametr("grubosc_ucha", "Grubość ucha", 6.0, "Ucho pracuje w poprzek warstw, więc nie rób go cienkiego.", 2, 25, zaawansowany=True),
    Parametr("srednica_rurki", "Średnica rurki lub wężyka", 4.75, "Średnica zewnętrzna. Przewód hamulcowy ma zwykle 4,75 mm.", 2, 40,
             symbol="d"),
    Parametr("dlugosc_uchwytu", "Długość uchwytu", 12.0, "Na jakiej długości uchwyt albo gniazdo obejmuje rurkę.", 6, 60, zaawansowany=True),
    Parametr("srednica_sworznia", "Średnica sworznia", 4.0, "Oś dźwigni: śruba M4 albo stalowy pręt.", 2.5, 8, zaawansowany=True),
    Parametr("skok", "Skok dźwigni", 2.5, "O ile dźwignia unosi środek tarczy.", 1, 5),
    Parametr("dlugosc_dzwigni", "Długość dźwigni", 50.0, "Od sworznia do końca rączki.", 30, 150),
    Parametr("otwor_zaczepu", "Otwór w uchu obudowy", 6.5, "Ucho z boku obudowy na hak, linkę albo śrubę M6. Zero je usuwa.", 0, 20),
    Parametr("otwor_grzybka", "Otwór w mocowanej części", 8.0, "Otwór, w który wciskasz grzybek.", 4, 30),
    Parametr("grubosc_plytki", "Grubość mocowanej części", 3.0, "Grubość ścianki z tym otworem.", 0.8, 20),
    Parametr("podcisnienie", "Zakładane podciśnienie", 30.0, "Do obliczenia siły. Prawdziwą wartość pokaże próba; 100 kPa to próżnia.", 5, 95,
             "kPa", zaawansowany=True),
)

_WSPOLNE = {"ksztalt_czaszy", "zakonczenie", "srednica_przyssawki", "grubosc_brzegu", "srednica_szyjki", "podcisnienie"}
_CZASZY = {PLASKA: {"grubosc_srodka", "jezyczek"}, DZWONOWA: {"grubosc_czaszy", "szerokosc_wargi", "jezyczek"},
           MIESZKOWA: {"grubosc_czaszy", "szerokosc_wargi", "liczba_fald_czaszy", "glebokosc_faldy", "jezyczek"}}
_ZAKONCZENIA = {UCHO: {"otwor_ucha", "grubosc_ucha"}, UCHWYT: {"srednica_rurki", "dlugosc_uchwytu"},
                PRZYLACZE: {"srednica_rurki", "dlugosc_uchwytu"}, DZWIGNIA: {"srednica_sworznia", "skok", "dlugosc_dzwigni", "otwor_zaczepu"},
                GRZYBEK: {"otwor_grzybka", "grubosc_plytki"}}


def ukryte(d):
    """Parametry bez znaczenia przy tej czaszy i tym zakończeniu."""
    if d.get("zakonczenie") not in _ZAKONCZENIA or d.get("ksztalt_czaszy") not in _CZASZY:
        return set()
    potrzebne = _WSPOLNE | _CZASZY[d["ksztalt_czaszy"]] | _ZAKONCZENIA[d["zakonczenie"]]
    return {p.nazwa for p in PARAMETRY} - potrzebne


def proporcje(srednica):
    """Grubości, które pasują do średnicy – wspólny szereg wszystkich przyssawek."""
    return {"grubosc_brzegu": 0.8 if srednica < 35 else 1.0 if srednica < 90 else 1.2,
            "grubosc_srodka": round(min(max(1.6, 0.048 * srednica), 5), 1),
            "grubosc_czaszy": round(min(max(1.0, 0.024 * srednica), 2.4), 1),
            "szerokosc_wargi": round(min(max(2.0, 0.06 * srednica), 8), 1),
            "srednica_szyjki": 10.0 if srednica < 35 else 14.0 if srednica < 80 else 20.0}


# --- Czasza ---------------------------------------------------------------------

@dataclass(frozen=True)
class Czasza:
    """Połowa przekroju: spód od osi do brzegu i wierzch z powrotem do szyjki."""
    spod: list          # punkty (promień, wysokość) od środka do brzegu
    wierzch: list       # od brzegu do podstawy szyjki
    promien_roboczy: float
    dno_szyjki: float   # od tej wysokości szyjka jest pełna


def czasza(w):
    if w.ksztalt_czaszy == PLASKA:
        return _plaska(w)
    if w.zakonczenie == DZWIGNIA:
        raise BladGeometrii("Dźwignia unosi środek płaskiej tarczy. Zmień czaszę na płaską.")
    return _gleboka(w)


def _plaska(w):
    promien, szyjka = w.srednica_przyssawki / 2, promien_szyjki(w)
    if w.zakonczenie == DZWIGNIA:
        _sprawdz_obudowe(w)
    if szyjka + PRZEJSCIE > promien - 3:
        raise BladGeometrii(f"Szyjka zajmuje prawie całą przyssawkę. Średnica przyssawki musi mieć co najmniej "
                            f"{liczba(2 * (szyjka + PRZEJSCIE + 3), 0)} mm.")
    if w.grubosc_srodka < w.grubosc_brzegu:
        raise BladGeometrii("Tarcza przy szyjce nie może być cieńsza od brzegu.")
    otwor = promien_otworu(w)
    spod = [(otwor, 0.0)] + (_rowek(w) if otwor else [])
    wierzch = [(promien, w.grubosc_brzegu), (szyjka + PRZEJSCIE, w.grubosc_srodka), (szyjka, w.grubosc_srodka + PRZEJSCIE)]
    return Czasza([*spod, (promien, 0.0)], wierzch, promien - 1, w.grubosc_srodka + PRZEJSCIE)


def rowek_podcisnienia(w):
    """(promień, głębokość) rowka, który rozprowadza podciśnienie pod płaską tarczą."""
    od, do = promien_szyjki(w) + PRZEJSCIE, w.srednica_przyssawki / 2
    r = od + 0.35 * (do - od)
    grubosc = w.grubosc_srodka - (w.grubosc_srodka - w.grubosc_brzegu) * (r - od) / (do - od)
    return r, min(1.0, grubosc - 0.8)


def _rowek(w):
    r, g = rowek_podcisnienia(w)
    return [(r - g, 0.0), (r, g), (r + g, 0.0)] if g > 0.2 else []


def _gleboka(w):
    """Ścianka pod 45°: tyle drukuje się bez podpór także od środka."""
    promien, t = w.srednica_przyssawki / 2, w.grubosc_czaszy * math.sqrt(2)
    szyjka, otwor = promien_szyjki(w), promien_otworu(w)
    brzeg = promien - max(w.szerokosc_wargi, t)
    waskie = szyjka + 1.0
    if brzeg < waskie + 2:
        raise BladGeometrii(f"Na dzwon zostaje za mało miejsca. Średnica przyssawki musi mieć co najmniej "
                            f"{liczba(2 * (waskie + 2 + max(w.szerokosc_wargi, t)), 0)} mm.")
    wnetrze = [(brzeg, 0.0)]
    if w.ksztalt_czaszy == MIESZKOWA:
        wnetrze.append((waskie, brzeg - waskie))
        for _ in range(w.liczba_fald_czaszy):
            z = wnetrze[-1][1]
            wnetrze += [(waskie + w.glebokosc_faldy, z + w.glebokosc_faldy), (waskie, z + 2 * w.glebokosc_faldy)]
    r, z = wnetrze[-1]
    wnetrze.append((otwor, z + r - otwor))
    zewnatrz = [(a + t, b) for a, b in wnetrze[1:-1]]
    if len(wnetrze) > 2:
        zewnatrz.append((szyjka, zewnatrz[-1][1] + zewnatrz[-1][0] - szyjka))
    else:
        zewnatrz = [(szyjka, brzeg + t - szyjka)]
    e = min(w.grubosc_brzegu, t)
    wierzch = [(promien, e), (brzeg + t - e, e), *zewnatrz] if promien > brzeg + t - e + 0.05 else [(promien, e), *zewnatrz]
    return Czasza([*reversed(wnetrze), (promien, 0.0)], wierzch, brzeg, max(wnetrze[-1][1], zewnatrz[-1][1]))


def wierzch_brzegu(w):
    """Grubość samego brzegu; w dzwonie nie może przekroczyć jego ścianki."""
    return w.grubosc_brzegu if w.ksztalt_czaszy == PLASKA else min(w.grubosc_brzegu, w.grubosc_czaszy * math.sqrt(2))


# --- Szyjka i zakończenia -----------------------------------------------------------

def promien_szyjki(w):
    """Szyjka z parametru albo większa, jeżeli zakończenie by z niej wystawało."""
    n = w.srednica_szyjki / 2
    if w.zakonczenie == PRZYLACZE:
        return max(n, w.srednica_rurki / 2 + 2.3)
    if w.zakonczenie == GRZYBEK:
        return max(n, w.otwor_grzybka / 2 + 2.5)
    if w.zakonczenie == UCHO:
        return max(n, w.grubosc_ucha / 2 + 1.5)
    if w.zakonczenie == UCHWYT:
        return max(n, math.hypot(w.dlugosc_uchwytu / 2, 3.0))
    return max(n, w.srednica_sworznia / 2 + 3.0)


def promien_otworu(w):
    """Kanał powietrza; mniejszy od rurki, żeby miała się na czym oprzeć."""
    return max(0.8, w.srednica_rurki / 2 - 1.0) if w.zakonczenie == PRZYLACZE else 0.0


def podstawa_zakonczenia(w):
    """Wysokość, na której kończy się pełna szyjka i zaczyna zakończenie."""
    return czasza(w).dno_szyjki + 2.0


def przekroj(w):
    """Połowa przekroju we współrzędnych (promień, wysokość); oś obrotu w zerze."""
    c = czasza(w)
    punkty = [*c.spod, *c.wierzch, *_szczyt(w, c.dno_szyjki + 2.0)]
    przyssawka = Przekroj(zaokraglona_lamana([(r, z, 0) for r, z in punkty])[0])
    promien, najwyzej = w.srednica_przyssawki / 2, max(z for _, z in punkty)
    przyssawka.wymiary = [Wymiar((0.0, 0.0), (promien, 0.0), "D/2", "poziomy", -1), Wymiar((promien, 0.0), (promien, najwyzej), "H", "pionowy", 1),
                          Wymiar((0.0, najwyzej), (promien_szyjki(w), najwyzej), "n/2", "poziomy", 1)]
    return przyssawka


def _szczyt(w, z):
    """Osiowa część zakończenia: od boku szyjki do osi albo do otworu."""
    n = promien_szyjki(w)
    if w.zakonczenie == PRZYLACZE:
        return _gniazdo_rurki(w, n, z)
    if w.zakonczenie == GRZYBEK:
        return _grzybek(w, n, z)
    if w.zakonczenie == DZWIGNIA:
        h = mechanizm(w).szczyt_trzpienia
        return [(n, h - SCIECIE_TRZPIENIA), (n - SCIECIE_TRZPIENIA, h), (0.0, h)]
    return [(n, z), (0.0, z)]


def _gniazdo_rurki(w, n, z):
    """Gniazdo na średnicę zewnętrzną, więc pasuje i miękki wężyk, i metalowa rurka.

    Trzy zadziory uszczelniają rurkę, a rowek na zewnątrz trzyma opaskę 2,5 mm.
    """
    r, h = w.srednica_rurki / 2 + 0.1, z + w.dlugosc_uchwytu
    zewnatrz, wnetrze = [], [(r + 0.6, h), (r, h - 0.6)]
    if w.dlugosc_uchwytu >= 9:
        s = z + w.dlugosc_uchwytu / 2
        zewnatrz = [(n, s - 2.3), (n - 0.8, s - 1.5), (n - 0.8, s + 1.5), (n, s + 2.3)]
    odstep = (w.dlugosc_uchwytu - 2.0) / 3
    for i in reversed(range(3)):
        d = z + 1.0 + odstep * i
        wnetrze += [(r, d + 1.2), (r - 0.45, d + 0.75), (r - 0.45, d + 0.45), (r, d)]
    return [*zewnatrz, (n, h), *wnetrze, (r, z), (promien_otworu(w), z)]


def _grzybek(w, n, z):
    szyjka, glowa = w.otwor_grzybka / 2 - 0.1, w.otwor_grzybka / 2 + max(0.8, 0.12 * w.otwor_grzybka)
    d = z + w.grubosc_plytki + 0.1
    g = d + glowa - szyjka
    return [(n, z), (szyjka, z), (szyjka, d), (glowa, g), (glowa, g + 0.8), (0.6 * szyjka, g + 0.8 + glowa - 0.6 * szyjka),
            (0.0, g + 0.8 + glowa - 0.6 * szyjka)]


# --- Dźwignia -------------------------------------------------------------------------

@dataclass(frozen=True)
class Mechanizm:
    """Wymiary dźwigni mimośrodowej. Wysokości liczone od uszczelnianej powierzchni,
    a odległości krzywki od osi sworznia."""
    promien_obudowy: float
    spod_stropu: float
    szczyt_obudowy: float
    otwarta: float      # od sworznia do obudowy, gdy rączka stoi
    zamknieta: float    # to samo, gdy rączka leży; różnica to skok
    promien_krzywki: float
    os_sworznia: float  # w położeniu otwartym
    szczyt_trzpienia: float
    pod_raczka: float   # od sworznia do spodu rączki
    szerokosc: float

    def odleglosc(self, kat):
        """Od sworznia do obudowy po obrocie rączki o `kat` stopni od pionu."""
        r, a = self.promien_krzywki, math.radians(kat)
        return max((self.otwarta - r) * math.cos(a) + (self.zamknieta - r) * math.sin(a) + r, 0.0)


def mechanizm(w):
    """Krzywka to naroże zaokrąglone tak, żeby najwyższy punkt był o `RYGIEL`
    dalej niż położenie zamknięte: dźwignia przeskakuje i sama zostaje."""
    n, s = promien_szyjki(w), w.skok
    zamknieta = 5.0 + 1.6 * s
    x = s + RYGIEL + math.sqrt(2 * s * RYGIEL + 2 * RYGIEL ** 2)
    strop = w.grubosc_srodka + s + PRZEJSCIE
    szczyt = strop + STROP_OBUDOWY
    os = szczyt + zamknieta - s
    # Trzpień przechodzi pod rączką także w połowie obrotu, więc liczy się jego przekątna.
    przekatna = max(math.hypot(n, NAD_SWORZNIEM - SCIECIE_TRZPIENIA), math.hypot(n - SCIECIE_TRZPIENIA, NAD_SWORZNIEM))
    return Mechanizm(w.srednica_przyssawki / 2 - BRZEG_POZA_OBUDOWA, strop, szczyt, zamknieta - s, zamknieta, zamknieta - x, os,
                     os + NAD_SWORZNIEM, przekatna + 0.5, 2 * (n + 0.4 + POLICZEK))


def _sprawdz_obudowe(w):
    m = mechanizm(w)
    potrzebny = math.hypot(m.szerokosc / 2, m.zamknieta + 1)
    if m.promien_obudowy < potrzebny:
        raise BladGeometrii(f"Dźwignia nie mieści się na obudowie. Średnica przyssawki musi mieć co najmniej "
                            f"{liczba(math.ceil(2 * (potrzebny + BRZEG_POZA_OBUDOWA)), 0)} mm.")


def wierzch_tarczy(w, r):
    """Wysokość wierzchu płaskiej tarczy na promieniu r; obudowa opiera się na tej pochyłości."""
    do, od = w.srednica_przyssawki / 2, promien_szyjki(w) + PRZEJSCIE
    return w.grubosc_brzegu + (w.grubosc_srodka - w.grubosc_brzegu) * (do - r) / (do - od)


def sruba(w):
    """(gwint, długość) śruby zamiast sworznia, z miejscem na nakrętkę samohamowną."""
    potrzebna = mechanizm(w).szerokosc + 1.3 * w.srednica_sworznia
    return f"M{liczba(w.srednica_sworznia, 1)}", next((d for d in DLUGOSCI_SRUB if d >= potrzebna), math.ceil(potrzebna))


# --- Wyniki i uwagi --------------------------------------------------------------------

def sila_teoretyczna(w):
    """F = p·A na polu wewnątrz wargi, w niutonach."""
    return w.podcisnienie / 1000 * math.pi * czasza(w).promien_roboczy ** 2


def wyniki(w):
    """[(klucz wzoru, nazwa, wartość, jednostka)]"""
    sila = sila_teoretyczna(w)
    return [("sila_przyssawki", f"Siła teoretyczna przy {liczba(w.podcisnienie, 0)} kPa", sila, "N"),
            ("obciazenie_przyssawki", "Obciążenie do prób", sila / WSPOLCZYNNIK, "N"),
            ("", "Wysokość", przekroj(w).zakres()[3], "mm")]


def uwagi(w):
    wynik = [informacja("Drukuj na gładkiej płycie, spodem do stołu, bez podpór i ze 100% wypełnienia. Faktura płyty PEI zostawia drogi dla "
                        "powietrza."),
             informacja("Wydruk powoli przepuszcza powietrze. Zanim coś zawiesisz, zostaw próbny ciężar na dobę. Nie wieszaj nad ludźmi.")]
    if w.ksztalt_czaszy != PLASKA and w.zakonczenie != PRZYLACZE:
        wynik.append(ostrzezenie("Głęboka czasza dobrze trzyma tylko z pompką. Dociskana ręką zostawia w środku dużo powietrza; do szkła "
                                 "i płytek wybierz płaską."))
    if w.zakonczenie == DZWIGNIA:
        gwint, dlugosc = sruba(w)
        wynik.append(informacja(f"Do złożenia: obudowa i dźwignia ze sztywnego materiału oraz śruba {gwint} × {dlugosc} z nakrętką samohamowną. "
                                "Obie części dodaje przycisk „Dodaj obudowę i dźwignię”."))
    if w.zakonczenie == PRZYLACZE:
        wynik.append(informacja("Gniazdo jest tylko na podciśnienie. Nie podłączaj do niego sprężonego powietrza, paliwa ani płynu hamulcowego."))
    return wynik

