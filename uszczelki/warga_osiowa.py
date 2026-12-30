"""Warga biegnąca wzdłuż osi pierścienia: pod czapkę, osłonę albo rurę.

Zwykła warga stoi prostopadle do podstawy. W wąskim rowku jest przez to
krótka i twarda, a podczas druku wisi w powietrzu. Ta leży wzdłuż osi:
wykorzystuje całą szerokość rowka i rośnie prosto ze stołu.

Układ roboczy modułu: x biegnie wzdłuż osi od strony nasady, y od podstawy
do czapki. Grubości mierzymy wzdłuż y, bo tyle kładzie dysza.
"""

import math
from dataclasses import dataclass

from .jezyk import T
from .kontur import BladGeometrii, Przekroj, Wymiar, przesuniecie, zaokraglona_lamana
from .parametry import KAT, Parametr, wybor
from .uwagi import blad, informacja, liczba, ostrzezenie

JEDNA, DWIE, TRZY, ROZCHYLONE = "jedna", "dwie w jedną stronę", "trzy w jedną stronę", "dwie rozchylone"
UKLADY = (JEDNA, DWIE, TRZY, ROZCHYLONE)
LICZBA = {JEDNA: 1, DWIE: 2, TRZY: 3, ROZCHYLONE: 2}
ODSTEP_WARG = 0.2         # mm między czubkiem wargi a następną; mniejszy skleiłby druk
NAJKROTSZA = 1.0          # mm; krótsza warga nie ma się na czym ugiąć
ZAPAS_ZALECANY = 0.15     # mm wolnego miejsca pod ugiętą wargą
ODKSZTALCENIE_MAKS = 20.0  # %, wytyczna dodatku; karty TPU podają 55–65% na granicy plastyczności

PARAMETRY = (
    Parametr("szerokosc", "Szerokość pierścienia", 2.1, "Wymiar wzdłuż osi, czyli wysokość wydruku. Ma być o około 0,2 mm mniejszy od "
             "szerokości rowka.", 1.2, 60, symbol="B"),
    Parametr("wysokosc", "Wysokość luzem", 2.2, "Od podstawy do czubka wargi przed założeniem. Nadwyżka ponad miejsce między dnem rowka "
             "i czapką to ugięcie wargi.", 0.8, 60, symbol="H"),
    wybor("uklad_warg", "Układ warg", UKLADY, "Jedna warga wystarcza w wąskim rowku. Dwie w jedną stronę potrzebują rowka od około "
          "4 mm. Rozchylone działają w obie strony i nie trzeba pilnować, którą stroną założyć pierścień."),
    Parametr("grubosc_podstawy", "Grubość podstawy", 0.84, "Grubość pierścienia, który leży na dnie rowka.", 0.2, 50, symbol="g"),
    Parametr("grubosc_wargi", "Grubość wargi", 0.45, "Mierzona w poprzek pierścienia: jedna ścieżka dyszy 0,4 to około 0,45 mm. Dwa razy "
             "grubsza warga jest osiem razy sztywniejsza.", 0.2, 10, symbol="t"),
    Parametr("wygiecie_wargi", "Wygięcie wargi", 10.0, "O ile bardziej odchylony jest czubek niż nasada. Dzięki temu po ugięciu styka się "
             "czubek, a nie środek wargi.", 0, 40, KAT, zaawansowany=True),
    Parametr("szczelina_wargi", "Szczelina przy nasadzie", 0.25, "Odstęp wargi od podstawy u nasady. Mniejszy niż połowa ścieżki skleiłby "
             "się w druku.", 0.1, 10, symbol="e", zaawansowany=True),
    Parametr("grubosc_nasady", "Grubość nasady", 0.45, "Pełny materiał, z którego wyrasta warga.", 0.2, 20, symbol="n", zaawansowany=True),
)


@dataclass(frozen=True)
class Warga:
    """Zewnętrzna strona wargi: od wysokości dna szczeliny do czubka."""
    x0: float
    x1: float
    y0: float
    y1: float
    wygiecie: float  # radiany

    @property
    def kat(self):
        return math.atan2(self.y1 - self.y0, self.x1 - self.x0)

    @property
    def kat_nasady(self):
        return self.kat - self.wygiecie / 2

    def na_przedluzeniu(self, x):
        """Wysokość zewnętrznej strony poniżej nasady."""
        return self.y0 - (self.x0 - x) * math.tan(self.kat_nasady)

    def zalamanie(self):
        """Wierzchołek, w którym spotykają się styczne z obu końców, i promień
        łuku, który go zastępuje. None dla wargi prostej."""
        if self.wygiecie < math.radians(1):
            return None
        a, b = math.tan(self.kat_nasady), math.tan(self.kat + self.wygiecie / 2)
        x = self.x0 + ((self.y1 - self.y0) - b * (self.x1 - self.x0)) / (a - b)
        y = self.y0 + a * (x - self.x0)
        # 0,9 zostawia krótkie proste przy końcach na zaokrąglenia czubka i nasady.
        krotszy = 0.9 * min(math.dist((self.x0, self.y0), (x, y)), math.dist((x, y), (self.x1, self.y1)))
        return x, y, krotszy / math.tan(self.wygiecie / 2)


# --- Kontur --------------------------------------------------------------------

def przekroj(w):
    """Przekrój o dokładnie zadanej wysokości: zaokrąglenie czubka ją skraca."""
    _sprawdz(w)
    szczyt = w.wysokosc
    for _ in range(6):
        kontur, _zmniejszono = zaokraglona_lamana(_punkty(w, szczyt))
        szczyt += w.wysokosc - kontur.zakres()[3]
    srodek = przesuniecie(-w.szerokosc / 2, 0)
    p = Przekroj(zaokraglona_lamana(_punkty(w, szczyt))[0].przeksztalc(srodek))
    p.wymiary = _wymiary(w)
    return p


def dlugosc_wargi(w):
    """Wolna długość wzdłuż osi: od dna szczeliny do czubka."""
    if w.uklad_warg == ROZCHYLONE:
        return (w.szerokosc - w.grubosc_nasady) / 2
    n = LICZBA[w.uklad_warg]
    return (w.szerokosc - (n - 1) * ODSTEP_WARG) / n - w.grubosc_nasady


def _sprawdz(w):
    if dlugosc_wargi(w) < NAJKROTSZA:
        potrzeba = w.szerokosc + (NAJKROTSZA - dlugosc_wargi(w)) * LICZBA[w.uklad_warg]
        raise BladGeometrii(T("Warga wyszłaby krótsza niż {0} mm i byłaby twarda. Dla układu „{1}” pierścień musi mieć szerokość co najmniej {2} "
                              "mm; wybierz mniej warg.").format(liczba(NAJKROTSZA), T(w.uklad_warg), liczba(potrzeba, 1)))
    if w.wysokosc < _wysokosc_nasady(w) + 0.05:
        raise BladGeometrii(T("Na wargę brakuje miejsca: podstawa, szczelina i warga zajmują {0} mm, a wysokość to {1} mm. Zmniejsz podstawę albo "
                              "weź mniejszą dyszę.").format(liczba(_wysokosc_nasady(w)), liczba(w.wysokosc)))


def _wysokosc_nasady(w):
    return w.grubosc_podstawy + w.szczelina_wargi + w.grubosc_wargi


def _warga(w, x0, szczyt):
    dol, dlugosc = _wysokosc_nasady(w), dlugosc_wargi(w)
    # Wygięcie większe niż pochylenie skierowałoby nasadę ku podstawie.
    wygiecie = min(math.radians(w.wygiecie_wargi), math.atan2(szczyt - dol, dlugosc))
    return Warga(x0, x0 + dlugosc, dol, szczyt, wygiecie)


def _punkty(w, szczyt):
    if w.uklad_warg == ROZCHYLONE:
        return _punkty_rozchylone(w, szczyt)
    b, g = w.szerokosc, w.grubosc_podstawy
    punkty = [(0, 0, 0), (b, 0, 0), (b, g, 0)]
    podzialka = dlugosc_wargi(w) + w.grubosc_nasady + ODSTEP_WARG
    for nr in reversed(range(LICZBA[w.uklad_warg])):
        warga = _warga(w, nr * podzialka + w.grubosc_nasady, szczyt)
        punkty += _od_szczeliny_do_czubka(w, warga) + _grzbiet(w, warga)
        punkty += _wspornik(w, warga) if nr else [(0, warga.na_przedluzeniu(0), 0.15)]
    return punkty


def _punkty_rozchylone(w, szczyt):
    """Prawa połowa i jej odbicie; wargi mają wspólną nasadę w środku."""
    b, g = w.szerokosc, w.grubosc_podstawy
    warga = _warga(w, (b + w.grubosc_nasady) / 2, szczyt)
    prawa = [(b, g, 0), *_od_szczeliny_do_czubka(w, warga), *_grzbiet(w, warga)]
    lewa = [(b - x, y, r) for x, y, r in reversed(prawa)]
    return [(0, 0, 0), (b, 0, 0), *prawa, (b / 2, warga.na_przedluzeniu(b / 2), 0.2), *lewa]


def _od_szczeliny_do_czubka(w, warga):
    g, e, t = w.grubosc_podstawy, w.szczelina_wargi, w.grubosc_wargi
    punkty = [(warga.x0, g, 0.45 * e), (warga.x0, g + e, 0.45 * e)]
    zalamanie = warga.zalamanie()
    if zalamanie:
        punkty.append((zalamanie[0], zalamanie[1] - t, zalamanie[2]))
    return punkty + [(warga.x1, warga.y1 - t, 0.3 * t)]


def _grzbiet(w, warga):
    zalamanie = warga.zalamanie()
    return [(warga.x1, warga.y1, 0.3 * w.grubosc_wargi)] + ([zalamanie] if zalamanie else [])


def _wspornik(w, warga):
    """Spód kolejnej wargi schodzi do podstawy pod kątem 45°, więc nie wisi."""
    x = warga.x0 - w.grubosc_nasady / 2
    y = warga.na_przedluzeniu(x)
    return [(x, y, 0.1), (x - (y - w.grubosc_podstawy), w.grubosc_podstawy, 0.1)]


def _wymiary(w):
    b, h, g, t = w.szerokosc, w.wysokosc, w.grubosc_podstawy, w.grubosc_wargi
    return [Wymiar((-b / 2, 0), (b / 2, 0), "B", "poziomy", -1), Wymiar((-b / 2, 0), (-b / 2, h), "H", "pionowy", -1),
            Wymiar((b / 2, 0), (b / 2, g), "g", "pionowy", 1), Wymiar((b / 2, h - t), (b / 2, h), "t", "pionowy", 1)]


# --- Praca wargi -----------------------------------------------------------------

@dataclass(frozen=True)
class Praca:
    """Warga po założeniu czapki, liczona jak wspornik."""
    ugiecie: float        # mm
    zapas: float          # mm wolnego miejsca pod czubkiem
    odksztalcenie: float  # % we włóknach skrajnych u nasady
    sila: float = None    # N na milimetr obwodu; None bez modułu materiału


def praca(w, wysokosc_luzem, miejsce, promien, modul=None):
    """`miejsce`: od dna rowka do powierzchni przeciwnej."""
    ugiecie, dlugosc = wysokosc_luzem - miejsce, dlugosc_wargi(w)
    zapas = miejsce - w.grubosc_podstawy - w.grubosc_wargi
    odksztalcenie = 150 * w.grubosc_wargi * max(ugiecie, 0) / dlugosc ** 2
    sila = sila_wargi(w.grubosc_wargi, dlugosc, ugiecie, promien, modul) * _styki(w) if modul and ugiecie > 0 else None
    return Praca(ugiecie, zapas, odksztalcenie, sila)


def _styki(w):
    return LICZBA[w.uklad_warg]


def sila_wargi(grubosc, dlugosc, ugiecie, promien, modul):
    """Zginanie wspornika i ściskanie wargi na obwodzie, N/mm."""
    zginanie = modul / 0.75 * grubosc ** 3 * ugiecie / (4 * dlugosc ** 3)
    # Udział obwodowy liczy się dopiero przy małych średnicach; 0,24 wynika
    # z całki kwadratu linii ugięcia wspornika.
    obwodowe = 0.24 * modul * grubosc * dlugosc * ugiecie / promien ** 2 if promien else 0.0
    return zginanie + obwodowe


def ocena(w, p, szczelina):
    """Uwagi do pracy wargi. `szczelina`: luz czapki na promieniu."""
    if p.ugiecie <= 0.02:
        return [blad(T("Warga nie dotyka drugiej części. Zwiększ wysokość pierścienia luzem."))]
    uwagi = _ocena_miejsca(p) + _ocena_wcisku(p, szczelina)
    if p.odksztalcenie > ODKSZTALCENIE_MAKS:
        uwagi.append(ostrzezenie(T("Warga rozciąga się u nasady o {0}% (wytyczna dodatku: do {1}%). Z czasem się odkształci – pocień ją albo "
                                   "zmniejsz wysokość luzem.").format(liczba(p.odksztalcenie, 0), liczba(ODKSZTALCENIE_MAKS))))
    return uwagi + _ocena_strony(w)


def _ocena_miejsca(p):
    if p.zapas <= 0:
        return [blad(T("Podstawa i warga są razem o {0} mm grubsze niż miejsce na uszczelkę. Pierścień byłby lity i twardy. Zmniejsz grubość "
                       "podstawy.").format(liczba(-p.zapas)))]
    if p.zapas < ZAPAS_ZALECANY:
        return [ostrzezenie(T("Pod ugiętą wargą zostaje tylko {0} mm. Krzywo założona czapka oprze ją o podstawę i zrobi się twardo.").format(
            liczba(p.zapas)))]
    return []


def _ocena_wcisku(p, szczelina):
    if p.ugiecie >= szczelina:
        return []
    return [ostrzezenie(T("Czapka ma {0} mm luzu na stronę, a warga ugina się tylko o {1} mm. Czapka przesunięta w bok może jej z drugiej strony "
                          "nie dotykać.").format(liczba(szczelina), liczba(p.ugiecie)))]


def _ocena_strony(w):
    if w.uklad_warg == ROZCHYLONE:
        return [informacja(T("Pierścień jest symetryczny: możesz go założyć dowolną stroną."))]
    return [informacja(T("Załóż stroną, która leżała na stole, ku wnętrzu osłony, a otwartą szczeliną na zewnątrz. Czapka wsuwa się wtedy gładko, "
                         "a napierająca woda dociska wargę."))]
