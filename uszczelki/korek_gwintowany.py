"""Korek wkręcany w otwór po dławiku: pełny albo rozcięty, zakładany na przewód z boku.

Łeb leży na stole, a gwint rośnie w górę, więc nic nie potrzebuje podpór.
Uszczelnia stożek pod łbem: wciska się w sfazowany brzeg otworu, a przy tym
zamyka rozcięcie. Zwykły dławik wystaje ponad 20 mm; tutaj przewód skręca
w rowku łba, dlatego korek mieści się między ścianką i masztem.

Moduł nie zna FreeCAD. Bryłę buduje `bryly_korka`.
"""

import math
from dataclasses import dataclass
from types import SimpleNamespace

from . import gwinty
from .jezyk import T, przecinek
from .kontur import BladGeometrii, Przekroj, zaokraglona_lamana
from .parametry import KAT, PROCENT, Parametr, wybor
from .uwagi import informacja, liczba, ostrzezenie

ROZCIETY, PELNY, Z_OTWOREM = "rozcięty, na przewód", "pełny, bez otworu", "z otworem, bez rozcięcia"
W_BOK, NA_WPROST = "w bok, w rowku łba", "na wprost"
SZESCIOKAT, MOLETOWANY = "sześciokąt", "moletowany"

LUZ_PRZEWODU = 0.1       # mm na stronę; przewód ściskają dopiero żebra
SZERSZY_ROWEK = 0.02     # mm na stronę względem otworu; gdy ścianki rowka były do niego styczne, Open CASCADE gubił czasem całe cięcie
DNO_ROWKA = 1.0          # mm łba między dachem rowka i ścianką; z boku rowka jest go więcej, bo dach opada
MOSTEK = 0.5             # mm na stronę; tyle płaskiego dachu utrzyma się obok rozcięcia
NAJCIENSZY = 1.5         # mm między przewodem i dnem zwojów
PRZY_ZAGIECIU = 1.0      # mm; w jednym miejscu, za pierwszym zwojem, wystarczą dwie ścieżki dyszy 0,4
ZAWIAS = 3.5             # mm; grubszego TPU nie odegniesz palcami, żeby wsunąć przewód
USZCZELNIENIE = 4.0      # mm prostego otworu, które musi zostać za łukiem przewodu
ZWOJE = 1.5              # tyle pełnych zwojów to najmniej, żeby korek się trzymał
FAZA, SCIECIE_NAROZY = 0.5, 0.97
PODZIALKA_MOLETU, GLEBOKOSC_MOLETU, PLASKI_GRZBIET = 2.2, 0.7, 0.25
SZEROKOSC_NACIECIA = 1.5  # mm; nacięcie z zewnątrz, naprzeciw rozcięcia, odciąża zawias
GRZBIET_ZEBRA, ODSTEP_ZEBER, PRZY_KONCU, NAJWIECEJ_ZEBER = 0.4, 0.5, 0.3, 5
NORMA_GIECIA = 3.0       # VDE 0298-3: przewód giętki do 8 mm zgina się promieniem co najmniej trzech średnic
NAJCIASNIEJ = 0.4        # średnicy przewodu; ostrzej zgiętego nie da się już wcisnąć w rowek
BRZEG = 0.5              # mm prostego rowka na skraju łba
KLUCZE = (13, 14, 16, 17, 18, 19, 21, 22, 24, 27, 30, 32, 36, 41, 46, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95, 100, 105, 110, 115, 120)

PARAMETRY = (
    wybor("gwint_korka", "Gwint", (*gwinty.GWINTY, gwinty.INNY), "Taki sam jak w dławiku, który tam był. PG i M wyglądają podobnie, ale do siebie "
          "nie pasują: PG7 ma na zwojach 12,5 mm, a M12 12 mm."),
    Parametr("srednica_gwintu", "Średnica gwintu", 10.0, "Zmierz na zwojach śruby albo dławika. Liczy się, gdy na liście wyżej jest „inny”.", 8, 100),
    Parametr("skok_gwintu", "Skok gwintu", 1.0, "Odległość między sąsiednimi zwojami: zmierz dziesięć zwojów i podziel przez dziesięć. Zarys jest "
             "metryczny, 60°.", 0.7, 6),
    Parametr("dlugosc_gwintu", "Długość gwintu", 8.0, "Część, która wchodzi w ściankę. W cienkiej ściance wystaje w środku obudowy, więc zostaw tam "
             "miejsce.", 4, 60, symbol="L"),
    Parametr("luz_gwintu", "Luz gwintu", 0.0, "Różnica średnic. Zero daje ciasny gwint, który trzyma rozcięcie zamknięte. Dodaj 0,1–0,2 mm, gdy "
             "korek nie chce wejść, a około 0,3 mm, gdy drukujesz go z twardego materiału.", -0.6, 1.2),
    wybor("wersja_korka", "Wersja korka", (ROZCIETY, PELNY, Z_OTWOREM), "Rozcięty zakładasz na przewód z boku, więc wtyczka może zostać, "
          "ale rozcięcie to dodatkowa droga przecieku. Bez niego przewód trzeba przewlec przez korek."),
    Parametr("srednica_przewodu", "Średnica przewodu", 4.0, "Zmierzona średnica zewnętrzna przewodu.", 1.5, 60, symbol="d"),
    Parametr("zacisk", "Zacisk na przewodzie", 10.0, "O ile procent żebra w otworze są węższe od przewodu.", 0, 40, PROCENT, zaawansowany=True),
    wybor("wyjscie_przewodu", "Wyjście przewodu", (W_BOK, NA_WPROST), "W bok: przewód skręca w rowku łba i nic więcej nie wystaje. Na wprost: łeb jest "
          "niższy, ale przewód potrzebuje przed ścianką miejsca na łuk."),
    wybor("ksztalt_lba", "Łeb", (SZESCIOKAT, MOLETOWANY), "Sześciokąt złapiesz kluczem albo palcami. Moletowany wkręcisz samą ręką."),
    Parametr("rozmiar_lba", "Rozmiar łba", 0.0, "Wymiar klucza albo średnica moletu. Zero dobiera go do gwintu i przewodu.", 0, 130, zaawansowany=True),
    Parametr("wysokosc_lba", "Wysokość łba", 0.0, "Zero daje najniższy możliwy łeb. Wyższy łatwiej chwycić.", 0, 40, zaawansowany=True),
    Parametr("stozek_lba", "Stożek pod łbem", 0.85, "O ile stożek jest szerszy od gwintu, na stronę. Wciska się w sfazowany brzeg otworu i tam "
             "uszczelnia. Zero daje płaski spód łba.", 0, 3, zaawansowany=True),
    Parametr("szerokosc_rozciecia", "Szerokość rozcięcia", 0.2, "Jeśli szczelina sklei się w druku, przetnij ją nożem. Szerszą trudniej zamknąć.",
             0.1, 1, zaawansowany=True),
    Parametr("obrot_rowka", "Obrót rowka", 0.0, "Gdy po dokręceniu przewód nie wychodzi w dół, wpisz, o ile stopni ma się przestawić. Patrzysz na "
             "łeb: na plus w prawo, jak wskazówki zegara.", -180, 180, KAT, zaawansowany=True),
)


def ukryte(d):
    """Pola bez znaczenia przy tej wersji korka."""
    # Po zmianie rodzaju panel pamięta pojedyncze wartości poprzedniego, a średnicę przewodu ma też przepust.
    return niepotrzebne(d) if {p.nazwa for p in PARAMETRY} <= d.keys() else set()


def niepotrzebne(d):
    wynik = set() if d["gwint_korka"] == gwinty.INNY else {"srednica_gwintu", "skok_gwintu"}
    if d["wersja_korka"] == PELNY:
        wynik |= {"srednica_przewodu", "zacisk", "wyjscie_przewodu"}
    if d["wersja_korka"] != ROZCIETY:
        wynik.add("szerokosc_rozciecia")
    if not ma_dol(SimpleNamespace(**d)):
        wynik.add("obrot_rowka")
    return wynik


# --- Wymiary -------------------------------------------------------------------------

@dataclass(frozen=True)
class Wymiary:
    """Promienie i wysokości. Zero to czoło łba, które leży na stole."""
    gwint: gwinty.Gwint
    grzbiet: float      # promień zwojów po odjęciu luzu
    rdzen: float        # promień dna rowków
    polowa_lba: float   # do boku sześciokąta albo do grzbietu moletu
    naroze: float       # najdalszy punkt łba
    leb: float          # tyle korek wystaje ze ścianki
    stozek: float       # promień stożka tam, gdzie styka się z łbem
    od_zwojow: float
    koniec: float
    kanal: float        # promień otworu na przewód; zero, gdy korek jest pełny
    rowek: float        # połowa szerokości rowka w łbie
    zebro: float        # promień otworu w żebrach
    dach: float         # od osi przewodu leżącego w rowku do dachu rowka
    luk: float          # promień zagięcia przewodu, od wewnętrznej strony; zero, gdy idzie prosto
    zawias_od: float    # promień, na którym kończą się nacięcia naprzeciw rozcięcia; zero, gdy korek nie jest rozcięty

    @property
    def scieta(self):
        """Ścięty koniec gwintu: ostatni zwój schodzi do zera i korek sam trafia w otwór."""
        return self.gwint.glebokosc + 0.3

    @property
    def od_uszczelnienia(self):
        """Stąd otwór jest prosty i ma żebra."""
        return self.kanal + self.dach + self.luk if self.luk else FAZA

    @property
    def miejsce_na_zebra(self):
        return self.koniec - FAZA - self.od_uszczelnienia - 2 * PRZY_KONCU

    @property
    def wysokosc_zebra(self):
        """Boki żebra są pod 45°, więc rośnie razem z zaciskiem."""
        return 2 * (self.kanal - self.zebro) + GRZBIET_ZEBRA

    @property
    def naciecie_lba(self):
        """Głębokość nacięcia od czoła. Zero, gdy łeb jest wąski i rozchyli się bez niego."""
        return self.leb - DNO_ROWKA if self.zawias_od and self.polowa_lba - self.zawias_od >= SZEROKOSC_NACIECIA else 0.0

    @property
    def naciety_gwint(self):
        """Gruby korek ma nacięte też zwoje. Dłuższe rozcięcie zostawiałoby szparę wzdłuż przewodu, a tak pierścień przy ściance jest cały."""
        return bool(self.zawias_od) and self.rdzen - self.zawias_od > 0.3


def wymiary(w):
    g = gwinty.znajdz(w.gwint_korka, w.srednica_gwintu, w.skok_gwintu)
    grzbiet, rdzen = (g.srednica - w.luz_gwintu) / 2, (g.rdzen - w.luz_gwintu) / 2
    kanal = _kanal(w, g, rdzen)
    rowek = kanal + SZERSZY_ROWEK
    dach = _dach(w, rowek)
    polowa = _rozmiar_lba(w, g, dach) / 2
    leb = _wysokosc_lba(w, g, kanal + dach)
    stozek = max(g.srednica / 2 + w.stozek_lba, grzbiet)
    if stozek + 0.3 > polowa:
        raise BladGeometrii(T("Łeb jest mniejszy od stożka pod nim. Rozmiar łba musi mieć co najmniej {0} mm.").format(liczba(2 * stozek + 0.6, 1)))
    od_zwojow, koniec = leb + max(stozek - grzbiet, 0.2), leb + w.dlugosc_gwintu
    potrzeba = od_zwojow - leb + ZWOJE * g.skok + g.glebokosc + 0.3
    if w.dlugosc_gwintu < potrzeba - 1e-6:
        raise BladGeometrii(T("Gwint jest za krótki, żeby korek się trzymał. Potrzeba co najmniej {0} mm.").format(liczba(potrzeba, 1)))
    luk = _luk(w, g, dach, polowa - BRZEG - dach, koniec - USZCZELNIENIE - kanal - dach,
               _luk_przy_zwojach(rdzen - PRZY_ZAGIECIU - dach, od_zwojow - kanal - dach)) if _skreca(w) else 0.0
    m = Wymiary(gwint=g, grzbiet=grzbiet, rdzen=rdzen, polowa_lba=polowa, naroze=_naroze(w, polowa), leb=leb, stozek=stozek, od_zwojow=od_zwojow,
                koniec=koniec, kanal=kanal, rowek=rowek, zebro=w.srednica_przewodu / 2 * (1 - w.zacisk / 100) if kanal else 0.0, dach=dach, luk=luk,
                zawias_od=min(rdzen, kanal + ZAWIAS) if w.wersja_korka == ROZCIETY else 0.0)
    if kanal and m.wysokosc_zebra > m.miejsce_na_zebra:
        raise BladGeometrii(T("Żebra się nie mieszczą. Zmniejsz zacisk na przewodzie albo wydłuż gwint."))
    return m


def _skreca(w):
    return w.wersja_korka != PELNY and w.wyjscie_przewodu == W_BOK


def ma_dol(w):
    """Czy po dokręceniu ważne jest, w którą stronę korek patrzy."""
    return w.wersja_korka == ROZCIETY or _skreca(w)


def _naroze(w, polowa):
    """Naroża sześciokąta są lekko ścięte, żeby nie kłuły i nie odklejały się od stołu."""
    return polowa * 2 / math.sqrt(3) * SCIECIE_NAROZY if w.ksztalt_lba == SZESCIOKAT else polowa


def _kanal(w, g, rdzen):
    if w.wersja_korka == PELNY:
        return 0.0
    kanal = w.srednica_przewodu / 2 + LUZ_PRZEWODU
    if rdzen - kanal < NAJCIENSZY:
        raise BladGeometrii(T("W gwincie {0} zmieści się przewód do {1} mm. Wybierz większy gwint.").format(
            nazwa_gwintu(g), liczba(math.floor(20 * (rdzen - NAJCIENSZY - LUZ_PRZEWODU)) / 10, 1)))
    return kanal


def _dach(w, rowek):
    """Dach ma skosy 45° i płaski środek. Rozcięcie dzieli go na dwa daszki bez podparcia, więc wtedy płaskie musi być węższe."""
    return rowek * math.sqrt(2) - MOSTEK if w.wersja_korka == ROZCIETY else rowek


def _rozmiar_lba(w, g, dach):
    """Najmniejszy typowy klucz, przy którym obok gwintu zostaje miejsce na stożek i płaskie oparcie, a przewód zdąży skręcić."""
    if w.rozmiar_lba:
        return w.rozmiar_lba
    potrzeba = max(g.srednica + 4.5, _leb_na_luk(w, dach) if _skreca(w) else 0.0)
    klucz = next((k for k in KLUCZE if k >= potrzeba), KLUCZE[-1])
    return klucz if w.ksztalt_lba == SZESCIOKAT else klucz + 2


def _wysokosc_lba(w, g, rowek):
    if _skreca(w):
        return max(w.wysokosc_lba, rowek + DNO_ROWKA)
    return max(w.wysokosc_lba, 1.5) if w.wysokosc_lba else max(3.0, 0.15 * g.srednica)


def _leb_na_luk(w, dach):
    """Rozmiar łba, w którym przewód ledwo zdąży skręcić."""
    return 2 * (NAJCIASNIEJ * w.srednica_przewodu + dach + BRZEG)


def _luk(w, g, dach, w_lbie, w_gwincie, przy_zwojach):
    """Najłagodniejsze zagięcie, które mieści się w łbie, nie przebija zwojów i zostawia za sobą prosty odcinek z żebrami."""
    przewod, potrzebny = w.srednica_przewodu, NAJCIASNIEJ * w.srednica_przewodu
    if przy_zwojach < potrzebny:
        raise BladGeometrii(T("Zagięty przewód {0} mm przebiłby zwoje {1}. Wybierz większy gwint albo wyprowadź przewód na wprost.").format(
            liczba(przewod, 1), nazwa_gwintu(g)))
    if w_lbie < potrzebny:
        raise BladGeometrii(T("Przewód {0} mm nie skręci w tak małym łbie. Powiększ łeb do {1} mm albo wyprowadź przewód na wprost.").format(
            liczba(przewod, 1), liczba(math.ceil(_leb_na_luk(w, dach)), 0)))
    if w_gwincie < potrzebny:
        raise BladGeometrii(T("Gwint jest za krótki, żeby przewód skręcił w bok. Potrzeba co najmniej {0} mm albo wyjścia na wprost.").format(
            liczba(math.ceil(10 * (w.dlugosc_gwintu + potrzebny - w_gwincie)) / 10, 1)))
    return min(NORMA_GIECIA * przewod, w_lbie, w_gwincie, przy_zwojach)


def _luk_przy_zwojach(miejsce, wysokosc):
    """Największy promień zagięcia, przy którym za pierwszym zwojem zostaje jeszcze ścianka.

    Zagięcie o promieniu R odchodzi tam od prostego otworu o R − √(2aR − a²), gdzie a to wysokość zwoju nad rowkiem.
    Ma to być najwyżej S, czyli `miejsce`; stąd R ≤ S + a + √(2aS).
    """
    return miejsce + wysokosc + math.sqrt(2 * miejsce * wysokosc) if miejsce > 0 else 0.0


def miejsce_na_przewod(w):
    """Ile miejsca przed ścianką zajmuje korek z przewodem.

    Na wprost dochodzi łuk o najmniejszym promieniu z normy i sam przewód.
    """
    m = wymiary(w)
    return m.leb if m.luk or not m.kanal else m.leb + (NORMA_GIECIA + 1) * w.srednica_przewodu


# --- Przekrój ------------------------------------------------------------------------

def przekroj(w):
    """Połowa przekroju bez zwojów i rowka: z niej powstaje bryła, którą `bryly_korka` potem nacina."""
    m = wymiary(w)
    return Przekroj(zaokraglona_lamana([(r, z, 0) for r, z in [*zewnatrz(m), *wnetrze(m)]])[0])


def zewnatrz(m):
    leb = [(m.naroze - FAZA, 0.0), (m.naroze, FAZA), (m.naroze, m.leb - 0.3), (m.naroze - 0.3, m.leb)]
    stozek = [(m.stozek, m.leb), (m.grzbiet, m.leb + m.stozek - m.grzbiet)] if m.stozek > m.grzbiet else [(m.grzbiet, m.leb)]
    return [*leb, *stozek, (m.grzbiet, m.koniec - m.scieta), (m.grzbiet - m.scieta, m.koniec)]


def wnetrze(m):
    """Od końca gwintu w dół, do czoła łba."""
    if not m.kanal:
        return [(0.0, m.koniec), (0.0, 0.0)]
    r = m.kanal
    # Przy rowku krawędź otworu i tak znika w zagięciu, więc fazy potrzebuje tylko wyjście na wprost.
    wlot = [(r, 0.0)] if m.luk else [(r, FAZA), (r + FAZA, 0.0)]
    return [(r + FAZA, m.koniec), (r, m.koniec - FAZA), *(p for z in reversed(zebra(m)) for p in _zebro(m, z)), *wlot]


def zebra(m):
    """Wysokości, na których zaczynają się żebra."""
    ile = min(NAJWIECEJ_ZEBER, int((m.miejsce_na_zebra + ODSTEP_ZEBER) / (m.wysokosc_zebra + ODSTEP_ZEBER)))
    podzialka = m.miejsce_na_zebra / ile
    return [m.od_uszczelnienia + PRZY_KONCU + (i + 0.5) * podzialka - m.wysokosc_zebra / 2 for i in range(ile)]


def _zebro(m, z):
    """Boki pod 45°, więc żebro nie wisi w druku. Punkty od góry do dołu."""
    wysieg = m.kanal - m.zebro
    return [(m.kanal, z + 2 * wysieg + GRZBIET_ZEBRA), (m.zebro, z + wysieg + GRZBIET_ZEBRA), (m.zebro, z + wysieg), (m.kanal, z)]


def wlot_rowka(m, przewod):
    """Połowa zarysu rowka przy czole łba, widziana od strony, którą wychodzi przewód: [(odległość od środka, wysokość)].

    Przewód wciska się od czoła przez trochę węższy wlot i już nie wypada.
    """
    wlot = 0.85 * przewod / 2
    return [(wlot, 0.0), (wlot, FAZA), (m.rowek, FAZA + m.rowek - wlot)]


def dach_rowka(m):
    """Skos 45° i płaski środek: [(odległość od środka, wysokość nad osią przewodu)]."""
    skos = m.rowek * math.sqrt(2)
    return [(m.rowek, skos - m.rowek), (skos - m.dach, m.dach)]


def zarys_lba(w, m):
    """Obrys łba z góry. Rozcięcie wychodzi przez środek boku, więc klucz trzyma za pozostałe."""
    if w.ksztalt_lba == SZESCIOKAT:
        r = 2 * m.polowa_lba / math.sqrt(3)
        return [(r * math.cos(math.radians(60 * i + 30)), r * math.sin(math.radians(60 * i + 30))) for i in range(6)]
    n = round(2 * math.pi * m.polowa_lba / PODZIALKA_MOLETU)
    promienie = (m.polowa_lba + PLASKI_GRZBIET, m.polowa_lba - GLEBOKOSC_MOLETU)
    return [(promienie[i % 2] * math.cos(math.pi * i / n), promienie[i % 2] * math.sin(math.pi * i / n)) for i in range(2 * n)]


# --- Wyniki i uwagi --------------------------------------------------------------------

def nazwa_gwintu(g):
    return T(g.nazwa) if g.nazwa in gwinty.GWINTY else przecinek(g.nazwa)


def wyniki(w):
    m = wymiary(w)
    wynik = [("", "Wystaje ze ścianki", m.leb, "mm")]
    if not m.kanal:
        return wynik
    na_przewod = ("Promień zagięcia przewodu", m.luk) if m.luk else ("Miejsce przed ścianką na łuk przewodu", miejsce_na_przewod(w))
    return [*wynik, ("", *na_przewod, "mm"), ("", "Otwór w żebrach", 2 * m.zebro, "mm")]


def uwagi(w):
    m = wymiary(w)
    if w.wersja_korka == ROZCIETY:
        montaz = T("Posmaruj rozcięcie i przewód smarem silikonowym, żeby korek obracał się na przewodzie. Rozchyl korek, włóż przewód z boku, "
                   "ściśnij korek palcami i wkręć do oporu.")
    else:
        montaz = T("Wkręć ręką do oporu, aż stożek pod łbem wciśnie się w brzeg otworu.")
    wynik = [informacja(f"{montaz} {T('Na końcu wciśnij przewód w rowek łba.')}" if m.luk else montaz)]
    if ma_dol(w):
        wynik.append(informacja(T("Rowek i rozcięcie mają po dokręceniu patrzeć w dół. Jeśli wypadną inaczej, popraw „Obrót rowka” w trybie "
                                  "zaawansowanym i wydrukuj korek jeszcze raz.")))
    if 0 < m.luk < w.srednica_przewodu:
        wynik.append(ostrzezenie(T("Przewód zgina się promieniem {0} mm, mniejszym od własnej średnicy. Wydłuż gwint, powiększ łeb albo wyprowadź "
                                   "przewód na wprost.").format(liczba(m.luk, 1))))
    elif 0 < m.luk < NORMA_GIECIA * w.srednica_przewodu:
        wynik.append(informacja(T("Przewód zgina się promieniem {0} mm, ciaśniej niż zalecane trzy średnice. To rozwiązanie tylko dla cienkiego, "
                                  "miękkiego przewodu, który leży nieruchomo.").format(liczba(m.luk, 1))))
    return [*wynik, informacja(T("Szczelności nikt nie zmierzył. Polej gotowe połączenie wodą i zajrzyj do środka, zanim zostanie na deszczu."))]
