"""Przyssawki: jedna szyjka, trzy czasze i sześć zakończeń.

Czasza leży na stole powierzchnią roboczą w dół, więc żadna ścianka nie wisi
w powietrzu. Spód wygładza szlifowanie albo od razu gładka płyta. Zwykła płytka
miseczka tak nie wyjdzie: jej strop trzeba by podeprzeć od środka, czyli
zostawić ślady podpór tam, gdzie ma być szczelnie.

Moduł nie zna FreeCAD. Bryły uch i uchwytów buduje `bryly_przyssawek`.
"""

import math
from dataclasses import dataclass, replace
from itertools import groupby

from . import pierscienie
from .jezyk import T
from .kontur import BladGeometrii, Przekroj, Wymiar, zaokraglona_lamana
from .parametry import LICZBA, Parametr, tak_nie, wartosci, wybor
from .uwagi import informacja, liczba, ostrzezenie

PLASKA, DZWONOWA, MIESZKOWA = "płaska", "dzwonowa", "mieszkowa"
CZASZE = (PLASKA, DZWONOWA, MIESZKOWA)
UCHO, UCHWYT, PRZYLACZE, DZWIGNIA, GRZYBEK = ("ucho do ciągnięcia", "uchwyt na wężyk lub rurkę", "przyłącze podciśnienia",
                                              "dźwignia", "grzybek w otwór")
BOCZNE = "niskie, rurka z boku"
ZAKONCZENIA = (UCHO, UCHWYT, DZWIGNIA, PRZYLACZE, BOCZNE, GRZYBEK)
TYLKO_PLASKA = {DZWIGNIA: "Dźwignia unosi środek płaskiej tarczy. Zmień czaszę na płaską.",
                BOCZNE: "Boczne gniazdo leży na płaskiej tarczy. Zmień czaszę na płaską."}

PRZEJSCIE = 2.0          # mm; stożek między czaszą i szyjką rozkłada siłę na większe pole
RYGIEL = 0.3             # mm; o tyle dźwignia przechodzi przez najwyższy punkt i dlatego sama się nie otwiera
BRZEG_POZA_OBUDOWA = 3.0  # mm tarczy, które wystają spod obudowy i uszczelniają
WOLNY_BRZEG = 3.0        # mm; tyle tarczy zostaje giętkie za bocznym gniazdem
SCIANKA_OBUDOWY, SCIECIE_TRZPIENIA = 3.0, 3.0
NAD_RURKA, OBOK_RURKI = 1.2, 1.6   # mm materiału nad bocznym gniazdem i po jego bokach
NAJGRUBSZA_Z_BOKU = 6.0  # mm; strop szerszego okrągłego otworu zapadłby się bez podpór
WSPOLCZYNNIK = 2.0       # Schmalz zaleca co najmniej 2 między siłą teoretyczną i obciążeniem
PROSTA, LOPATKA, NOSEK, NA_PALEC, POPRZECZKA = "prosta", "łopatka", "z noskiem", "z kółkiem na palec", "z poprzeczką"
RACZKI = (PROSTA, LOPATKA, NOSEK, NA_PALEC, POPRZECZKA)
GLADKI, POPRZECZNE, KRZYZOWE = "gładki", "rowki w poprzek", "krzyżowe"
CHWYTY = (GLADKI, POPRZECZNE, KRZYZOWE)
Z_TARCZA, CIEGNO = "z TPU, w jednym kawałku z tarczą", "sztywne cięgno"
TRZPIENIE = (Z_TARCZA, CIEGNO)
STALY, POKRETLO = "stały", "pokrętłem"
REGULACJE = (STALY, POKRETLO)
GRUPY_SCHODKOW = 3       # jednakowe grupy schodków podpierają pokrętło w trzech punktach
GRZBIET = 0.6            # mm; tyle trzeba unieść pokrętło, żeby je obrócić
LUZ_TRZPIENIA, SCIANKA_TULEI, LUZ_PLASZCZA, SCIANKA_PLASZCZA = 0.5, 1.8, 0.4, 2.2   # mm na stronę
LUZ_GLOWKI, WARGA_CIEGNA, WALEC_GLOWKI = 0.2, 1.0, 1.2   # mm; główka tarczy wsuwa się w cięgno z boku
NAJWIEKSZA_MIEKKA = 60.0  # mm; większej przyssawce trzpień z TPU oddaje z rozciągania około połowy skoku
SRUBA, PRET = "śruba z nakrętką", "pręt lub gwóźdź"
ODBOJ_PRETA = 1.2        # mm; tyle zostaje na końcu otworu, żeby pręt nie wypadł z drugiej strony
KOLNIERZ, LUZ_PLYTKI, LUZ_PIERSCIENIA, DASZEK = 1.5, 0.2, 0.25, 2.0   # mm; oparcie, luzy i to, co trzyma pierścień od góry
DLUGOSCI_SRUB = (16, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80)

PARAMETRY = (
    wybor("ksztalt_czaszy", "Czasza", CZASZE, "Płaska: szkło, płytki, gładka blacha. Dzwonowa: powierzchnie wypukłe i nierówne. "
          "Mieszkowa: jak dzwonowa, a do tego nadrabia różnicę wysokości."),
    wybor("zakonczenie", "Zakończenie", ZAKONCZENIA, "Co wyrasta z szyjki. Czasza i szyjka są w każdym wariancie takie same."),
    Parametr("srednica_przyssawki", "Średnica przyssawki", 50.0, "Średnica zewnętrzna czaszy. Siła rośnie z kwadratem średnicy.", 15, 220,
             symbol="D"),
    Parametr("grubosc_brzegu", "Grubość brzegu", 1.0, "Cienki brzeg lepiej układa się na powierzchni. Poniżej czterech warstw łatwo "
             "przecieka.", 0.4, 6, symbol="e"),
    Parametr("naddatek_szlifowania", "Naddatek na szlifowanie", 0.0, "Dodatkowy materiał pod spodem. Zetrzesz go drobnym papierem, a brzeg "
             "zachowa swoją grubość. Zero, gdy drukujesz na gładkiej płycie.", 0, 2),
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
    Parametr("wcisk_rurki", "Wcisk rurki", 0.2, "O tyle boczny otwór jest węższy od rurki. Rurka ma wchodzić ciasno, bo sam ścisk ją trzyma "
             "i uszczelnia. Poziome otwory z TPU często wychodzą mniejsze, więc zacznij od próbki.", -0.5, 1, zaawansowany=True),
    wybor("mocowanie", "Mocowanie w płytce", pierscienie.MOCOWANIA, "Szyjka przechodzi przez otwór w płytce chwytaka, a pierścień blokuje ją od "
          "góry. Nad rowkiem zostaje daszek, o który pierścień się opiera."),
    wybor("trzpien", "Trzpień", TRZPIENIE, "Za trzpień dźwignia napina tarczę. Sztywne cięgno trzyma ją za główkę i się nie rozciąga. Trzpień z TPU to "
          "o jedną część mniej, ale oddaje część skoku."),
    wybor("regulacja", "Regulacja skoku", REGULACJE, "Pokrętło unosisz i obracasz o ząbek, a dźwignia ciągnie mocniej albo słabiej. Większy skok "
          "pomaga na nierównej powierzchni i daje zapas, gdy powietrze powoli wchodzi. Za duży odrywa brzeg."),
    wybor("ksztalt_raczki", "Kształt rączki", RACZKI, "Łopatka jest szeroka na końcu. Nosek i kółko dają oparcie palcowi przy podnoszeniu. Za "
          "poprzeczkę ciągniesz dwoma palcami."),
    wybor("chwyt_raczki", "Chwyt rączki", CHWYTY, "Moletowanie po obu stronach rączki. Rowki mają ścianki pod 45°, więc drukują się bez podpór."),
    wybor("rodzaj_osi", "Oś dźwigni", (SRUBA, PRET), "Śruba przechodzi na wylot. Pręt albo gwóźdź wciskasz z jednej strony; z drugiej otwór jest "
          "ślepy, z małym otworkiem do wybicia."),
    Parametr("srednica_sworznia", "Średnica osi", 4.0, "Typowe są 3, 4 i 5 mm. Od osi zależy grubość policzków, rączki i obudowy.", 2.5, 8),
    Parametr("skok", "Skok dźwigni", 2.5, "O ile dźwignia unosi środek tarczy. Z pokrętłem jest to największa nastawa.", 1, 10),
    Parametr("dlugosc_dzwigni", "Długość dźwigni", 50.0, "Od sworznia do końca rączki.", 30, 150),
    Parametr("otwor_zaczepu", "Otwór w uchu obudowy", 6.5, "Ucho z boku obudowy na hak, linkę albo śrubę M6. Zero je usuwa.", 0, 20),
    Parametr("otwor_grzybka", "Otwór w mocowanej części", 8.0, "Otwór, w który wciskasz grzybek.", 4, 30),
    Parametr("grubosc_plytki", "Grubość mocowanej części", 3.0, "Grubość ścianki z tym otworem.", 0.8, 20),
    Parametr("podcisnienie", "Zakładane podciśnienie", 30.0, "Do obliczenia siły. Prawdziwą wartość pokaże próba; 100 kPa to próżnia.", 5, 95,
             "kPa", zaawansowany=True),
)

_WSPOLNE = {"ksztalt_czaszy", "zakonczenie", "srednica_przyssawki", "grubosc_brzegu", "naddatek_szlifowania", "srednica_szyjki", "podcisnienie"}
_CZASZY = {PLASKA: {"grubosc_srodka", "jezyczek"}, DZWONOWA: {"grubosc_czaszy", "szerokosc_wargi", "jezyczek"},
           MIESZKOWA: {"grubosc_czaszy", "szerokosc_wargi", "liczba_fald_czaszy", "glebokosc_faldy", "jezyczek"}}
_ZAKONCZENIA = {UCHO: {"otwor_ucha", "grubosc_ucha"}, UCHWYT: {"srednica_rurki", "dlugosc_uchwytu"},
                PRZYLACZE: {"srednica_rurki", "dlugosc_uchwytu", "mocowanie"}, DZWIGNIA: {"trzpien", "regulacja", "srednica_sworznia", "skok", "dlugosc_dzwigni", "otwor_zaczepu", "ksztalt_raczki", "chwyt_raczki",
                                                                                     "rodzaj_osi"},
                BOCZNE: {"srednica_rurki", "dlugosc_uchwytu", "wcisk_rurki", "mocowanie"}, GRZYBEK: {"otwor_grzybka", "grubosc_plytki"}}


def ukryte(d):
    """Parametry bez znaczenia przy tej czaszy i tym zakończeniu."""
    if d.get("zakonczenie") not in _ZAKONCZENIA or d.get("ksztalt_czaszy") not in _CZASZY:
        return set()
    potrzebne = _WSPOLNE | _CZASZY[d["ksztalt_czaszy"]] | _ZAKONCZENIA[d["zakonczenie"]]
    if "mocowanie" in potrzebne and d.get("mocowanie", pierscienie.BEZ) != pierscienie.BEZ:
        potrzebne |= {"grubosc_plytki"}
    if d.get("trzpien", Z_TARCZA) != CIEGNO:
        potrzebne -= {"regulacja"}  # W trzpieniu z TPU podłużny otwór na oś zbyt mocno by się rozciągał.
    if d["zakonczenie"] == BOCZNE:
        potrzebne -= {"jezyczek"}   # Chwytak puszcza po wyłączeniu podciśnienia, a języczek zawadzałby pod rurką.
    return {p.nazwa for p in PARAMETRY} - potrzebne


def proporcje(srednica):
    """Grubości, które pasują do średnicy – wspólny szereg wszystkich przyssawek."""
    return {"grubosc_brzegu": 0.8 if srednica < 35 else 1.0 if srednica < 90 else 1.2,
            "grubosc_srodka": round(min(max(1.6, 0.048 * srednica), 5), 1),
            "grubosc_czaszy": round(min(max(1.0, 0.024 * srednica), 2.4), 1),
            "szerokosc_wargi": round(min(max(2.0, 0.06 * srednica), 8), 1),
            "srednica_szyjki": 10.0 if srednica < 35 else 14.0 if srednica < 80 else 20.0}


def proporcje_dzwigni(srednica):
    """Oś, skok i rączka rosną razem z przyssawką."""
    return {"srednica_sworznia": 3.0 if srednica < 45 else 4.0 if srednica < 90 else 5.0,
            "skok": round(min(max(1.5, 0.05 * srednica), 4), 1),
            "dlugosc_dzwigni": float(round(min(max(34, 0.9 * srednica + 5), 120))),
            "otwor_zaczepu": 4.5 if srednica < 45 else 6.5}


def proporcje_ciegna(srednica):
    """Szyjka tak cienka, jak pozwala siła: około 1 MPa przy 30 kPa. Cieńsza zostawia miejsce na ściankę cięgna."""
    return {"srednica_szyjki": round(max(6.0, 0.16 * srednica), 1)}


def skok_regulowany(srednica):
    """Największa nastawa: jedna dziesiąta średnicy, o ile uniesiona tarcza nie dosięgnie pokrętła."""
    szyjka = proporcje_ciegna(srednica)["srednica_szyjki"] / 2
    return round(min(max(3.0, 0.1 * srednica), 3.8 + _wystep_glowki(szyjka), 8.0), 1)


# --- Czasza ---------------------------------------------------------------------

@dataclass(frozen=True)
class Czasza:
    """Połowa przekroju: spód od osi do brzegu i wierzch z powrotem do szyjki."""
    spod: list          # punkty (promień, wysokość) od środka do brzegu
    wierzch: list       # od brzegu do podstawy szyjki
    promien_roboczy: float
    dno_szyjki: float   # od tej wysokości szyjka jest pełna


def czasza(w):
    if w.ksztalt_czaszy != PLASKA and w.zakonczenie in TYLKO_PLASKA:
        raise BladGeometrii(T(TYLKO_PLASKA[w.zakonczenie]))
    return _z_naddatkiem(_plaska(w) if w.ksztalt_czaszy == PLASKA else _gleboka(w), w.naddatek_szlifowania)


def _z_naddatkiem(c, naddatek):
    """Unosi całość i przedłuża spód prosto w dół do stołu. Po starciu naddatku
    zostaje dokładnie ta czasza, która była zaprojektowana."""
    if naddatek <= 0:
        return c
    spod = []
    for lezy_na_stole, grupa in groupby(c.spod, key=lambda p: p[1] == 0):
        punkty = [(r, z + naddatek) for r, z in grupa]
        if lezy_na_stole:
            punkty = [punkty[0], (punkty[0][0], 0.0), (punkty[-1][0], 0.0), punkty[-1]]
        spod += punkty
    return Czasza(spod, [(r, z + naddatek) for r, z in c.wierzch], c.promien_roboczy, c.dno_szyjki + naddatek)


def _plaska(w):
    promien, szyjka = w.srednica_przyssawki / 2, promien_szyjki(w)
    if w.zakonczenie == DZWIGNIA:
        _sprawdz_obudowe(w)
    if w.zakonczenie == BOCZNE:
        _sprawdz_gniazdo(w)
    if szyjka + PRZEJSCIE > promien - 3:
        raise BladGeometrii(T("Szyjka zajmuje prawie całą przyssawkę. Średnica przyssawki musi mieć co najmniej {0} mm.").format(
            liczba(2 * (szyjka + PRZEJSCIE + 3), 0)))
    if w.grubosc_srodka < w.grubosc_brzegu:
        raise BladGeometrii(T("Tarcza przy szyjce nie może być cieńsza od brzegu."))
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
        raise BladGeometrii(T("Na dzwon zostaje za mało miejsca. Średnica przyssawki musi mieć co najmniej {0} mm.").format(
            liczba(2 * (waskie + 2 + max(w.szerokosc_wargi, t)), 0)))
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
    """Wysokość wierzchu brzegu nad stołem; w dzwonie nie może przekroczyć jego ścianki."""
    brzeg = w.grubosc_brzegu if w.ksztalt_czaszy == PLASKA else min(w.grubosc_brzegu, w.grubosc_czaszy * math.sqrt(2))
    return brzeg + w.naddatek_szlifowania


# --- Szyjka i zakończenia -----------------------------------------------------------

def promien_szyjki(w):
    """Szyjka z parametru albo większa, jeżeli zakończenie by z niej wystawało."""
    n = w.srednica_szyjki / 2
    if w.zakonczenie == PRZYLACZE:
        return max(n, w.srednica_rurki / 2 + 2.3) if not pierscien(w) else pierscien(w).szyjka / 2 + KOLNIERZ
    if w.zakonczenie == GRZYBEK:
        return max(n, w.otwor_grzybka / 2 + 2.5)
    if w.zakonczenie == UCHO:
        return max(n, w.grubosc_ucha / 2 + 1.5)
    if w.zakonczenie == UCHWYT:
        return max(n, math.hypot(w.dlugosc_uchwytu / 2, 3.0))
    if w.zakonczenie == BOCZNE:
        g = gniazdo_boczne(w)
        return max(n, math.hypot(g.poczatek, g.polowa), pierscien(w).szyjka / 2 + KOLNIERZ if pierscien(w) else 0)
    return n if ma_ciegno(w) else max(n, w.srednica_sworznia / 2 + 3.0)


def pierscien(w):
    """Pierścień osadczy albo None. Boczna rurka nie idzie przez szyjkę, więc szyjka może być cieńsza."""
    if w.zakonczenie not in (PRZYLACZE, BOCZNE) or w.mocowanie == pierscienie.BEZ:
        return None
    if w.zakonczenie == BOCZNE:
        return pierscienie.dobierz(w.mocowanie, w.srednica_szyjki - 2 * KOLNIERZ)
    return pierscienie.dobierz(w.mocowanie, w.srednica_szyjki, w.srednica_rurki + 0.2)


def _mocowanie(w, z):
    """Zarys szyjki od oparcia dla płytki na wysokości `z` do daszka nad pierścieniem.

    Dno daszka jest ścięte pod 45°, bo płaskie wisiałoby w druku. Pierścień
    opiera się o jego nasadę, czyli tam, gdzie materiału jest najwięcej.
    """
    p = pierscien(w)
    r, g, daszek = p.szyjka / 2, p.rowek / 2, p.daszek / 2
    dol = z + w.grubosc_plytki + LUZ_PLYTKI
    gora = dol + p.grubosc + LUZ_PIERSCIENIA
    return [(r, z), (r, dol), (g, dol), (g, gora), (daszek, gora + p.oparcie), (daszek, gora + p.oparcie + DASZEK)]


def oparcie_plytki(w):
    """Wysokość kołnierza, na którym leży płytka."""
    return gniazdo_boczne(w).szczyt if w.zakonczenie == BOCZNE else podstawa_zakonczenia(w)


def otwor_w_plytce(w):
    """Średnica otworu, w który szyjka wchodzi swobodnie."""
    return pierscien(w).szyjka + 0.4


def nad_plytka(w):
    """Ile szyjki wystaje nad płytkę."""
    wierzch = max(z for _, z in _mocowanie(w, oparcie_plytki(w)))
    if w.zakonczenie == PRZYLACZE:
        wierzch = max(wierzch, oparcie_plytki(w) + w.dlugosc_uchwytu)
    return wierzch - oparcie_plytki(w) - w.grubosc_plytki


def promien_otworu(w):
    """Kanał powietrza; mniejszy od rurki, żeby miała się na czym oprzeć."""
    return max(0.8, w.srednica_rurki / 2 - 1.0) if w.zakonczenie in (PRZYLACZE, BOCZNE) else 0.0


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
    if w.zakonczenie == BOCZNE:
        g, otwor = gniazdo_boczne(w), promien_otworu(w)
        wierzch = [(n, g.szczyt), *(_mocowanie(w, g.szczyt) if pierscien(w) else [])]
        return [*_ze_scieta_krawedzia(wierzch), (0.0, wierzch[-1][1]), (0.0, g.os + otwor - 0.3), (otwor, g.os - 0.3)]
    if w.zakonczenie == GRZYBEK:
        return _grzybek(w, n, z)
    if ma_ciegno(w):
        g = glowka(w)
        return [(n, g.pod_glowka), (g.promien, g.bok), (g.promien, g.szczyt - 0.5), (g.promien - 0.5, g.szczyt), (0.0, g.szczyt)]
    if w.zakonczenie == DZWIGNIA:
        h = mechanizm(w).szczyt_trzpienia
        return [(n, h - SCIECIE_TRZPIENIA), (n - SCIECIE_TRZPIENIA, h), (0.0, h)]
    return [(n, z), (0.0, z)]


def _ze_scieta_krawedzia(zarys, sciecie=0.8):
    """Ścięty daszek łatwiej wchodzi w otwór; bez mocowania zarys ma jeden punkt i zostaje, jaki był."""
    if len(zarys) < 2:
        return zarys
    r, z = zarys[-1]
    return [*zarys[:-1], (r, z - sciecie), (r - sciecie, z)]


def _gniazdo_rurki(w, n, z):
    """Gniazdo na średnicę zewnętrzną, więc pasuje i miękki wężyk, i metalowa rurka.

    Trzy zadziory uszczelniają rurkę, a rowek na zewnątrz trzyma opaskę 2,5 mm.
    """
    r, h = w.srednica_rurki / 2 + 0.1, z + w.dlugosc_uchwytu
    zewnatrz = []
    if pierscien(w):
        zewnatrz = [(n, z), *_mocowanie(w, z)]
        h = max(h, zewnatrz[-1][1])
        zewnatrz[-1] = (zewnatrz[-1][0], h)
        zewnatrz, n = _ze_scieta_krawedzia(zewnatrz, 0.5)[:-1], zewnatrz[-1][0] - 0.5
    wnetrze = [(r + 0.6, h), (r, h - 0.6)]
    if w.dlugosc_uchwytu >= 9 and not pierscien(w):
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


# --- Boczne gniazdo ----------------------------------------------------------------------

@dataclass(frozen=True)
class GniazdoBoczne:
    """Poziomy otwór tuż nad tarczą. Rurka wchodzi z boku, więc przyssawka ma
    wysokość niewiele większą od samej rurki."""
    promien: float
    polowa: float       # połowa szerokości obudowy
    os: float           # wysokość osi rurki nad stołem
    szczyt: float
    poczatek: float     # próg, o który opiera się rurka, więc nie zatka otworu pod tarczą
    koniec: float       # czoło gniazda


def gniazdo_boczne(w):
    promien = (w.srednica_rurki - w.wcisk_rurki) / 2
    os, poczatek = w.naddatek_szlifowania + w.grubosc_srodka + promien, promien_otworu(w) + 1.0
    return GniazdoBoczne(promien, promien + OBOK_RURKI, os, os + promien + NAD_RURKA, poczatek,
                         max(poczatek + w.dlugosc_uchwytu, w.srednica_szyjki / 2))


def dlugosc_gniazda(srednica, rurka):
    """Najdłuższe gniazdo, które zostawia wolny, giętki brzeg; więcej niż 12 mm nic nie daje."""
    w = wartosci(PARAMETRY, {"zakonczenie": BOCZNE, "srednica_rurki": rurka})
    return min(12.0, srednica / 2 - WOLNY_BRZEG - gniazdo_boczne(w).poczatek)


def _sprawdz_gniazdo(w):
    if w.srednica_rurki > NAJGRUBSZA_Z_BOKU:
        raise BladGeometrii(T("Z boku wejdzie rurka do {0} mm. Grubszą podłącz od góry: wybierz „przyłącze podciśnienia”.").format(
            liczba(NAJGRUBSZA_Z_BOKU)))
    potrzebna = 2 * (gniazdo_boczne(w).koniec + WOLNY_BRZEG)
    if w.srednica_przyssawki < potrzebna - 1e-6:
        raise BladGeometrii(T("Gniazdo rurki dochodzi do brzegu i go usztywnia. Średnica przyssawki musi mieć co najmniej {0} mm. Możesz też "
                              "skrócić uchwyt.").format(liczba(potrzebna, 1)))


# --- Mechanizm napinający -------------------------------------------------------------------------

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


@dataclass(frozen=True)
class Glowka:
    """Główka tarczy z TPU i gniazdo w cięgnie, które łapie ją od spodu.

    Obie powierzchnie są pod 45°: główka i odwrócone cięgno drukują się bez
    podpór. Wysokości od stołu, w położeniu otwartym.
    """
    promien: float
    pod_glowka: float    # tu kończy się prosta szyjka
    bok: float
    szczyt: float
    wlot: float          # spód cięgna
    dno_gniazda: float
    promien_ciegna: float


def ma_ciegno(w):
    return w.zakonczenie == DZWIGNIA and w.trzpien == CIEGNO


def _wystep_glowki(szyjka):
    """O tyle główka jest szersza od szyjki, na stronę. Na tym trzyma się cała przyssawka."""
    return max(min(2.0, 0.5 * szyjka), 0.35 * szyjka)


def glowka(w):
    szyjka, dno = w.srednica_szyjki / 2, w.naddatek_szlifowania + w.grubosc_srodka + PRZEJSCIE
    promien = szyjka + _wystep_glowki(szyjka)
    scianka = max(min(1.8, 0.3 * promien), 0.22 * promien)
    pod_glowka = dno + LUZ_GLOWKI + WARGA_CIEGNA
    bok = pod_glowka + promien - szyjka
    szczyt = bok + WALEC_GLOWKI
    return Glowka(promien, pod_glowka, bok, szczyt, dno + LUZ_GLOWKI, szczyt + 0.3, promien + LUZ_GLOWKI + scianka)


def promien_trzpienia(w):
    """Promień tego, co przechodzi przez obudowę i dźwignię."""
    return glowka(w).promien_ciegna if ma_ciegno(w) else promien_szyjki(w)


def ma_regulacje(w):
    return ma_ciegno(w) and w.regulacja == POKRETLO


@dataclass(frozen=True)
class Schodki:
    """Obudowa z dwóch części: pierścień ze schodkami na brzegu tarczy i pokrętło, które na nich stoi.

    Dźwignia zawsze dociska pokrętło do pierścienia, więc gwint nie jest
    potrzebny. Wysokości dotyczą najwyższej nastawy, w której dźwignia nie ma
    luzu. Przy niższych oś przesuwa się najpierw w podłużnym otworze cięgna.
    """
    wewnetrzny: float    # promienie pierścienia
    zewnetrzny: float
    dol: float           # spód pierścienia
    najnizszy: float     # wysokość najniższego schodka
    zab: float           # różnica między nastawami
    ile: int             # liczba nastaw
    spod_stropu: float
    spod_tulei: float    # tuleja prowadzi cięgno i nie pozwala główce wysunąć się bokiem
    spod_plaszcza: float

    @property
    def zakres(self):
        return self.zab * (self.ile - 1)

    @property
    def kat(self):
        return 360 / GRUPY_SCHODKOW / self.ile


def schodki(w):
    zewnetrzny = w.srednica_przyssawki / 2 - BRZEG_POZA_OBUDOWA
    wewnetrzny, zakres = zewnetrzny - SCIANKA_OBUDOWY, 0.6 * w.skok
    ile = 5 if wewnetrzny >= 11 else 3      # na małym pierścieniu pięć stóp wyszłoby cieńszych niż dwie ścieżki
    dol = wierzch_tarczy(w, wewnetrzny)
    # Schodki i stopy pokrętła muszą zostać nad uniesioną tarczą, także przy najniższej nastawie.
    najnizszy = max(dol + 3.0, w.naddatek_szlifowania + w.grubosc_srodka + w.skok - zakres + 0.3)
    return Schodki(wewnetrzny, zewnetrzny, dol, najnizszy, zakres / (ile - 1), ile, najnizszy + 2 * zakres + GRZBIET + 0.4, glowka(w).bok + 0.5, dol + 0.4 + zakres)


def nastawy(w):
    """Skoki od najmniejszego do największego."""
    s = schodki(w)
    return [w.skok - i * s.zab for i in reversed(range(s.ile))]


def _pod_raczka(odleglosc, otwarta, n, nad_osia, zakres):
    """Najbliższe położenie rączki, w którym nigdzie nie zahaczy o cięgno.

    Przy najniższej nastawie cięgno stoi wyżej względem osi o cały zakres i
    dopiero w czasie obrotu wraca na swoje miejsce.
    """
    najdalej = n
    for kat in range(0, 91, 5):
        a = math.radians(kat)
        wyzej = max(0.0, zakres - odleglosc(kat) + otwarta)
        for x, z in ((n, nad_osia - SCIECIE_TRZPIENIA), (n - SCIECIE_TRZPIENIA, nad_osia)):
            najdalej = max(najdalej, x * math.cos(a) + (z + wyzej) * math.sin(a))
    return najdalej + 0.5


def mechanizm(w):
    """Krzywka to naroże zaokrąglone tak, żeby najwyższy punkt był o `RYGIEL`
    dalej niż położenie zamknięte: dźwignia przeskakuje i sama zostaje."""
    n, s = promien_trzpienia(w), w.skok
    d = w.srednica_sworznia
    zamknieta, nad_osia = d + 1.0 + 1.6 * s, d + 2.5
    x = s + RYGIEL + math.sqrt(2 * s * RYGIEL + 2 * RYGIEL ** 2)
    if ma_regulacje(w):
        return _z_pokretlem(w, n, zamknieta, zamknieta - x)
    strop = w.naddatek_szlifowania + w.grubosc_srodka + s + PRZEJSCIE
    szczyt = strop + d
    os = szczyt + zamknieta - s
    # Trzpień przechodzi pod rączką także w połowie obrotu, więc liczy się jego przekątna.
    przekatna = max(math.hypot(n, nad_osia - SCIECIE_TRZPIENIA), math.hypot(n - SCIECIE_TRZPIENIA, nad_osia))
    return Mechanizm(w.srednica_przyssawki / 2 - BRZEG_POZA_OBUDOWA, strop, szczyt, zamknieta - s, zamknieta, zamknieta - x, os,
                     os + nad_osia, przekatna + 0.5, 2 * (n + 0.4 + policzek(w)))


def _z_pokretlem(w, n, zamknieta, krzywka):
    s, d, otwarta = schodki(w), w.srednica_sworznia, zamknieta - w.skok
    szczyt, nad_osia = s.spod_stropu + d, d + 2.5
    m = Mechanizm(s.zewnetrzny + LUZ_PLASZCZA + SCIANKA_PLASZCZA, s.spod_stropu, szczyt, otwarta, zamknieta, krzywka, szczyt + otwarta,
                  szczyt + otwarta + nad_osia, 0.0, 2 * (n + 0.4 + policzek(w)))
    return replace(m, pod_raczka=_pod_raczka(m.odleglosc, otwarta, n, nad_osia, s.zakres))


def policzek(w):
    """Grubość ścianki dźwigni po każdej stronie trzpienia; tym większa, im grubsza oś."""
    return 0.9 * (w.srednica_sworznia + 1)


def _sprawdz_obudowe(w):
    m = mechanizm(w)
    potrzebny = math.hypot(m.szerokosc / 2, m.zamknieta + 1)
    if m.promien_obudowy < potrzebny:
        raise BladGeometrii(T("Dźwignia nie mieści się na obudowie. Wybierz cieńszą oś albo przyssawkę od {0} mm.").format(
            liczba(math.ceil(w.srednica_przyssawki + 2 * (potrzebny - m.promien_obudowy)), 0)))
    if ma_regulacje(w):
        _sprawdz_pokretlo(w)
    if ma_ciegno(w) and glowka(w).dno_gniazda + 2 > m.os_sworznia - w.srednica_sworznia / 2:
        raise BladGeometrii(T("Między główką tarczy i osią zostaje w cięgnie za mało materiału. Zmniejsz średnicę szyjki albo zwiększ skok."))


def _sprawdz_pokretlo(w):
    s, n = schodki(w), promien_trzpienia(w)
    if n + LUZ_TRZPIENIA + SCIANKA_TULEI + 0.5 > s.wewnetrzny:
        raise BladGeometrii(T("Pokrętło nie mieści się na tej przyssawce. Wybierz większą albo stały skok."))
    najwiekszy = s.spod_tulei - wierzch_tarczy(w, n)
    if w.skok > najwiekszy:
        raise BladGeometrii(T("Przy takim skoku tarcza uderzyłaby w pokrętło. Zmniejsz skok do {0} mm.").format(liczba(math.floor(10 * najwiekszy) / 10, 1)))


def wierzch_tarczy(w, r):
    """Wysokość wierzchu płaskiej tarczy na promieniu r; obudowa opiera się na tej pochyłości."""
    do, od = w.srednica_przyssawki / 2, promien_szyjki(w) + PRZEJSCIE
    return w.naddatek_szlifowania + w.grubosc_brzegu + (w.grubosc_srodka - w.grubosc_brzegu) * (do - r) / (do - od)


def sruba(w):
    """(gwint, długość) śruby z miejscem na nakrętkę samohamowną."""
    potrzebna = mechanizm(w).szerokosc + 1.3 * w.srednica_sworznia
    return f"M{liczba(w.srednica_sworznia, 1)}", next((d for d in DLUGOSCI_SRUB if d >= potrzebna), math.ceil(potrzebna))


def dlugosc_preta(w):
    """Pręt ucięty równo z policzkiem, w dół do pół milimetra, żeby nie wystawał."""
    return math.floor(2 * (mechanizm(w).szerokosc - ODBOJ_PRETA)) / 2


def opis_osi(w):
    if w.rodzaj_osi == PRET:
        return T("pręt lub gwóźdź {0} mm ucięty na {1} mm").format(liczba(w.srednica_sworznia, 1), liczba(dlugosc_preta(w), 1))
    return T("śruba {0} × {1} z nakrętką samohamowną").format(*sruba(w))


# --- Wyniki i uwagi --------------------------------------------------------------------

def sila_teoretyczna(w):
    """F = p·A na polu wewnątrz wargi, w niutonach."""
    return w.podcisnienie / 1000 * math.pi * czasza(w).promien_roboczy ** 2


def wyniki(w):
    """[(klucz wzoru, nazwa, wartość, jednostka)]"""
    sila = sila_teoretyczna(w)
    return [("sila_przyssawki", T("Siła teoretyczna przy {0} kPa").format(liczba(w.podcisnienie, 0)), sila, "N"),
            ("obciazenie_przyssawki", "Obciążenie do prób", sila / WSPOLCZYNNIK, "N"),
            ("", "Wysokość", przekroj(w).zakres()[3], "mm")]


def _przygotowanie_spodu(w):
    """Faktura płyty PEI odciska się na spodzie i przepuszcza powietrze, dopóki się jej nie zetrze."""
    druk = T("Drukuj spodem do stołu, bez podpór i ze 100% wypełnienia.")
    if w.naddatek_szlifowania > 0:
        return (T("{0} Potem wyszlifuj spód na drobnym papierze położonym na szybie: zetrzyj około {1} mm, aż zniknie faktura płyty.").format(
            druk, liczba(w.naddatek_szlifowania)))
    return T("{0} Bez szlifowania potrzebna jest gładka płyta, bo faktura PEI przepuszcza powietrze.").format(druk)


def _uwagi_mocowania(w):
    p = pierscien(w)
    wynik = [informacja(T("W płytce grubości {0} mm zrób otwór {1} mm i załóż od góry pierścień {2}. Zostaw na niego nad płytką krąg o średnicy "
                          "{3} mm.").format(liczba(w.grubosc_plytki), liczba(otwor_w_plytce(w), 1), p.nazwa, liczba(p.wolne, 1)))]
    if w.mocowanie == pierscienie.SEGER:
        wynik.append(informacja(T("Daszek nad segerem ma {0} mm i jest szerszy od otworu. Przeciśnij go przez płytkę i seger, zanim włożysz rurkę.").format(
            liczba(p.daszek, 1))))
    return wynik


def _uwagi_mechanizmu(w):
    if ma_regulacje(w):
        n = nastawy(w)
        return [informacja(T("Mechanizm: cięgno, pierścień, pokrętło i dźwignia ze sztywnego materiału oraz {0}. Wsuń główkę tarczy w cięgno, potem nałóż "
                             "pierścień, pokrętło i dźwignię, a na końcu włóż oś.").format(opis_osi(w))),
                informacja(T("Zacznij od najmniejszego skoku. Podnieś rączkę, unieś pokrętło i obróć je o ząbek: każdy dodaje {0} mm. Jeśli brzeg się "
                             "odrywa, cofnij o jeden.").format(liczba(n[1] - n[0])))]
    if ma_ciegno(w):
        return [informacja(T("Mechanizm: cięgno, obudowa i dźwignia ze sztywnego materiału oraz {0}. Wsuń główkę tarczy w cięgno, nałóż obudowę, potem "
                             "dźwignię, a na końcu włóż oś.").format(opis_osi(w)))]
    wynik = [informacja(T("Mechanizm: obudowa i dźwignia ze sztywnego materiału oraz {0}. Nałóż obudowę na trzpień, potem dźwignię, a na końcu włóż oś.").format(
        opis_osi(w)))]
    if w.srednica_przyssawki > NAJWIEKSZA_MIEKKA:
        wynik.append(ostrzezenie(T("Trzpień z TPU rozciągnie się przy tej średnicy i odda dużą część skoku. Wybierz sztywne cięgno.")))
    return wynik


def uwagi(w):
    wynik = [informacja(_przygotowanie_spodu(w)),
             informacja(T("Wydruk powoli przepuszcza powietrze. Zanim coś zawiesisz, zostaw próbny ciężar na dobę. Nie wieszaj nad ludźmi."))]
    if w.ksztalt_czaszy != PLASKA and w.zakonczenie != PRZYLACZE:
        wynik.append(ostrzezenie(T("Głęboka czasza dobrze trzyma tylko z pompką. Dociskana ręką zostawia w środku dużo powietrza; do szkła i "
                                   "płytek wybierz płaską.")))
    if w.zakonczenie == DZWIGNIA:
        wynik += _uwagi_mechanizmu(w)
    if w.zakonczenie == BOCZNE:
        wynik.append(informacja(T("Wsuń rurkę do oporu. Trzyma ją sam ścisk, więc po wydruku sprawdź, czy nie obraca się luźno.")))
    if pierscien(w):
        wynik += _uwagi_mocowania(w)
    if w.zakonczenie in (PRZYLACZE, BOCZNE):
        wynik.append(informacja(T("Gniazdo jest tylko na podciśnienie. Nie podłączaj do niego sprężonego powietrza, paliwa ani płynu hamulcowego.")))
    return wynik

