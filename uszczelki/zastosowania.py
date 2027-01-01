"""Gotowe punkty startowe dla trybu podstawowego.

Wymiary są przykładowe i zawsze trzeba je sprawdzić na własnej części.
Zastosowanie tylko wypełnia parametry; dalej obiekt zachowuje się jak każdy.
"""

from dataclasses import dataclass

from . import dobor
from . import obliczenia as obl
from . import plaskie_opis as plaskie
from .projekt import DO_WYWINIECIA


@dataclass(frozen=True)
class Zastosowanie:
    nazwa: str
    rodzaj: str
    opis: str
    parametry: dict
    postac: str = ""


def _z_doboru(nazwa, opis, przypadek, pomiary=None):
    """Przykład policzony tym samym kodem co dobór, więc nie rozjedzie się z nim."""
    d = dobor.dobierz(przypadek, pomiary)
    return Zastosowanie(nazwa, d.kod, opis, d.parametry)


ZASTOSOWANIA = (
    _z_doboru("Osłona anteny – miękka warga", "Pierścień w rowku szyjki Ø61,3 pod nasuwaną osłonę Ø62. Swoje wymiary wpisz w sekcji "
              "„Co uszczelniasz”.", "czapka"),
    Zastosowanie("Pokrywa anteny – O-ring", "o_ring", "O-ring w rowku płaskiej pokrywy. Zmień średnicę na wymiar swojej anteny.",
                 {"srednica": 60.0, "srednica_przekroju": 3.0, "splaszczenie": 0.3, "zabudowa": obl.OSIOWA}),
    Zastosowanie("Pokrywa obudowy elektroniki", "profil_d", "Profil D po obwodzie prostokątnej pokrywy, z rowkiem.",
                 {"ksztalt_drogi": "prostokąt", "dlugosc_konturu": 100.0, "szerokosc_konturu": 70.0, "promien_konturu": 8.0,
                  "szerokosc": 3.0, "wysokosc": 3.0, "wysokosc_scianki": 0.8, "zabudowa": obl.OSIOWA}),
    Zastosowanie("Pokrywa na śruby M3", "plaska_zaokraglona", "Płaska uszczelka z otworami M3 i wypukłą linią wewnątrz śrub.",
                 {"uklad_otworow": plaskie.W_NAROZACH, "srednica_otworow": 3.4, "szerokosc_pasa": 10.0, "liczba_linii": 1,
                  "polozenie_linii": 1.6}),
    Zastosowanie("Obudowa modułu GNSS", "komorowy", "Miękki profil komorowy: mały docisk cienkiej pokrywy.",
                 {"ksztalt_drogi": "prostokąt", "dlugosc_konturu": 90.0, "szerokosc_konturu": 60.0, "promien_konturu": 10.0,
                  "szerokosc": 5.0, "wysokosc": 5.0, "zgniot": 25.0, "zabudowa": obl.OSIOWA}),
    Zastosowanie("Złącze SMA w ściance", "plaska_okragla", "Podkładka pod kołnierz złącza 1/4-36 UNS. Sprawdź średnicę kołnierza "
                 "swojego złącza.", {"dlugosc": 11.0, "szerokosc_pasa": 2.4, "grubosc": 1.2}),
    Zastosowanie("Połączenie gwintowane G 1/2", "plaska_okragla", "Podkładka na gwint rurowy G 1/2 (średnica zewnętrzna 20,955 mm "
                 "według ISO 228-1).", {"dlugosc": 40.0, "szerokosc_pasa": 9.4, "grubosc": 2.0, "liczba_linii": 1}),
    Zastosowanie("Przepust przewodu", "przepust", "Wciskany w ściankę; zmierz przewód i grubość ścianki.", {}),
    _z_doboru("Przepust do przycięcia", "Stożek ze stopni: utnij tam, gdzie pasuje do przewodu.", "przewod",
              {"rodzaj_przepustu": dobor.STOPNIOWANY}),
    _z_doboru("Zaślepka otworu", "Zamyka nieużywany otwór w obudowie.", "przewod", {"rodzaj_przepustu": dobor.ZASLEPKA}),
    _z_doboru("Otwór dławika – korek na przewód", "Rozcięty korek z gwintem PG7. Zakładasz go z boku na przewód 4 mm, który chowa się w niskim łbie.", "dlawik"),
    Zastosowanie("Kołnierz rurowy", "plaska_kolnierzowa", "Pierścień z otworami na okręgu.", {}),
    Zastosowanie("Mocowanie na rurze", "o_ring", "O-ring w rowku obejmy zsuwanej na rurę Ø50.",
                 {"zabudowa": obl.W_OTWORZE, "srednica_walka": 50.0, "srednica_otworu": 50.6, "srednica_przekroju": 3.5}),
    Zastosowanie("Wałek – profil D do wywinięcia", "profil_d", "Drukowany płasko, potem wywijany podstawą na wałek (eksperyment).",
                 {"zabudowa": obl.W_WALKU, "bez_rowka": True, "srednica_walka": 33.0, "srednica_otworu": 39.6, "naciag": 7.0}, DO_WYWINIECIA),
    Zastosowanie("Wałek – osłona przeciwpyłowa", "wargowy_1", "Pierścień z odchyloną wargą, naciągany na wałek Ø20.",
                 {"zabudowa": obl.SWOBODNA, "srednica": 19.4, "szerokosc": 4.0, "wysokosc": 7.0, "grubosc_podstawy": 3.0,
                  "kat_wargi": 35.0, "grubosc_wargi": 1.2, "grubosc_konca": 0.9}),
    Zastosowanie("Drzwiczki – nakładka na krawędź", "krawedziowy", "Profil wciskany na krawędź ścianki, z miękkim garbem.",
                 {"ksztalt_drogi": "prostokąt", "dlugosc_konturu": 120.0, "szerokosc_konturu": 80.0, "promien_konturu": 15.0,
                  "zabudowa": obl.SWOBODNA}),
    _z_doboru("Krawędź blachy – garb z boku", "Taśma na krawędź otworu drzwiczek; garb uszczelnia skrzydło obok krawędzi.", "blacha",
              {"dodatek_nakladki": "garb z boku"}),
    _z_doboru("Krawędź blachy – sama osłona", "Taśma, która zakrywa ostrą krawędź blachy.", "blacha", {"dodatek_nakladki": "bez dodatku"}),
    Zastosowanie("Pokrywa zatrzaskowa", "wciskany", "Trzpień z zadziorami trzyma uszczelkę w rowku otwartej pokrywy.",
                 {"ksztalt_drogi": "prostokąt", "dlugosc_konturu": 100.0, "szerokosc_konturu": 70.0, "promien_konturu": 10.0,
                  "zabudowa": obl.SWOBODNA}),
    Zastosowanie("Osłona przegubu – mieszek", "mieszek", "Harmonijka przeciwpyłowa.", {}),
)
