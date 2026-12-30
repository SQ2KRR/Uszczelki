"""Parametry i odmiany uszczelek płaskich.

Osobno od budowy brył, bo panel, reguły widoczności i testy potrzebują
samego opisu, bez FreeCAD.
"""

from .jezyk import T
from .kontur import BladGeometrii
from .parametry import KAT, LICZBA, TEKST, Parametr, tak_nie, wybor
from .uklad import ELIPSA, KSZTALTY, OKRAG, OWAL, PROSTOKAT, WIELOKAT, Z_MODELU

BRAK, W_NAROZACH, NA_OKREGU, WLASNE = "brak", "w narożach", "na okręgu", "lista współrzędnych"
UKLADY_OTWOROW = (BRAK, W_NAROZACH, NA_OKREGU, WLASNE)

PARAMETRY = (
    wybor("ksztalt_obrysu", "Kształt obrysu", KSZTALTY, "Zewnętrzny obrys uszczelki."),
    Parametr("dlugosc", "Długość", 90.0, "Długość zewnętrzna; dla okręgu i wielokąta średnica.", 2, 2000, symbol="L"),
    Parametr("szerokosc", "Szerokość", 70.0, "Szerokość zewnętrzna.", 2, 2000, symbol="W"),
    Parametr("promien_narozy", "Promień naroży", 8.0, "Zewnętrzny promień naroży. Zero daje ostre naroża.", 0, 1000, symbol="R"),
    Parametr("liczba_bokow", "Liczba boków", 6, "Liczba boków wielokąta.", 3, 24, LICZBA),
    Parametr("cofniecie", "Cofnięcie od krawędzi", 0.0, "O ile obrys uszczelki cofa się od krawędzi wskazanej ściany.", -50, 200),
    Parametr("szerokosc_pasa", "Szerokość pasa", 8.0, "Szerokość materiału wokół otworu środkowego. Zero daje pełną płytkę.",
             0, 500, symbol="p"),
    Parametr("grubosc", "Grubość", 2.0, "Grubość płaskiej części.", 0.2, 50, symbol="g"),
    wybor("uklad_otworow", "Otwory na śruby", UKLADY_OTWOROW, "Rozmieszczenie otworów. Otwory z modelu dodają się osobno."),
    Parametr("srednica_otworow", "Średnica otworów", 3.4, "Otwór przelotowy: 3,4 mm pod M3 i 4,5 mm pod M4 (ISO 273, szereg "
             "średni).", 0.5, 200, symbol="d"),
    Parametr("rozstaw_x", "Rozstaw w długości", 81.0, "Odległość otworów wzdłuż długości.", 0, 2000),
    Parametr("rozstaw_y", "Rozstaw w szerokości", 61.0, "Odległość otworów wzdłuż szerokości.", 0, 2000),
    Parametr("liczba_otworow", "Liczba otworów", 4, "Liczba otworów na okręgu.", 1, 64, LICZBA),
    Parametr("srednica_rozstawu", "Średnica rozstawu", 80.0, "Średnica okręgu, na którym leżą otwory.", 1, 2000),
    Parametr("kat_otworow", "Kąt pierwszego otworu", 45.0, "Położenie pierwszego otworu na okręgu.", -360, 360, KAT, zaawansowany=True),
    Parametr("lista_otworow", "Lista otworów", "", "Własne otwory w postaci „x; y; średnica”, każdy oddzielony znakiem |. "
             "Przykład: 10; 20; 3,4 | -10; 20; 4,5.", jednostka=TEKST, zaawansowany=True),
    Parametr("naddatek_otworow", "Naddatek otworów", 0.0, "Powiększenie wszystkich otworów, np. pod tuleje dystansowe "
             "ograniczające zgniot.", 0, 50, zaawansowany=True),
    Parametr("liczba_linii", "Wypukłe linie", 0, "Ile wypukłych linii biegnie wzdłuż pasa. Skupiają nacisk śrub.", 0, 6, LICZBA),
    Parametr("szerokosc_linii", "Szerokość linii", 1.6, "Szerokość wypukłej linii.", 0.4, 20, zaawansowany=True),
    Parametr("wysokosc_linii", "Wysokość linii", 0.6, "Wysokość ponad płaską część.", 0.1, 10, zaawansowany=True),
    Parametr("polozenie_linii", "Położenie linii od środka", 0.0, "Odległość pierwszej linii od krawędzi wewnętrznej. Zero rozkłada "
             "linie równo na pasie.", 0, 200, zaawansowany=True),
    tak_nie("linie_wokol_otworow", "Linie wokół otworów", False, "Dodaje wypukły pierścień wokół każdego otworu śruby.", zaawansowany=True),
    Parametr("szerokosc_strefy", "Szerokość grubszej strefy", 0.0, "Pogrubiony pas przy krawędzi wewnętrznej. Zero go wyłącza.",
             0, 200, zaawansowany=True),
    Parametr("dodatek_strefy", "Dodatkowa grubość strefy", 0.6, "O ile strefa jest grubsza.", 0.1, 20, zaawansowany=True),
    Parametr("liczba_kolkow", "Kołki ustalające", 0, "Kołki wchodzące w otwory pokrywy; trzymają uszczelkę podczas składania.",
             0, 40, LICZBA, zaawansowany=True),
    Parametr("srednica_kolka", "Średnica kołka", 2.5, "Średnica kołka ustalającego.", 0.5, 20, zaawansowany=True),
    Parametr("wysokosc_kolka", "Wysokość kołka", 2.0, "Wysokość kołka ponad uszczelkę.", 0.2, 30, zaawansowany=True),
)

# kod: (nazwa, opis, wartości początkowe inne niż domyślne)
RODZAJE = {
    "plaska_okragla": ("Okrągła", "Płaski pierścień lub krążek.", {"ksztalt_obrysu": OKRAG, "dlugosc": 60.0}),
    "plaska_owalna": ("Owalna", "Boki proste i półokrągłe końce.", {"ksztalt_obrysu": OWAL}),
    "plaska_eliptyczna": ("Eliptyczna", "Obrys w kształcie elipsy.", {"ksztalt_obrysu": ELIPSA}),
    "plaska_prostokatna": ("Prostokątna", "Prostokąt o ostrych narożach.", {"ksztalt_obrysu": PROSTOKAT, "promien_narozy": 0.0}),
    "plaska_zaokraglona": ("Prostokątna zaokrąglona", "Prostokąt z promieniami w narożach.",
                           {"ksztalt_obrysu": PROSTOKAT}),
    "plaska_wielokatna": ("Wielokątna", "Wielokąt foremny.", {"ksztalt_obrysu": WIELOKAT, "promien_narozy": 3.0}),
    "plaska_kolnierzowa": ("Kołnierzowa", "Pierścień z otworami na okręgu.",
                           {"ksztalt_obrysu": OKRAG, "dlugosc": 100.0, "szerokosc_pasa": 25.0, "uklad_otworow": NA_OKREGU,
                            "srednica_rozstawu": 75.0, "srednica_otworow": 9.0}),
    "plaska_z_konturu": ("Według konturu z modelu", "Obrys i otwory ze wskazanej ściany pokrywy.",
                         {"ksztalt_obrysu": Z_MODELU}),
}


def czytaj_liste(tekst):
    """„10; 20; 3,4 | …” → [(x, y, średnica)]."""
    wynik = []
    for wpis in filter(None, (t.strip() for t in tekst.split("|"))):
        try:
            x, y, d = (float(z.strip().replace(",", ".")) for z in wpis.split(";"))
        except ValueError as przyczyna:
            raise BladGeometrii(T("Nie rozumiem otworu „{0}”. Zapis: x; y; średnica.").format(wpis)) from przyczyna
        if d <= 0:
            raise BladGeometrii(T("Średnica otworu „{0}” musi być dodatnia.").format(wpis))
        wynik.append((x, y, d))
    return wynik
