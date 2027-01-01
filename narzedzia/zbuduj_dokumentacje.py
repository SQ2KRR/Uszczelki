"""Buduje bibliotekę przekrojów (rysunki i tabele parametrów) z kodu.

    python3 narzedzia/zbuduj_dokumentacje.py

Opisy pochodzą z definicji parametrów, więc dokumentacja nie rozjeżdża się
z panelem. Nie wymaga FreeCAD.
"""

import os
import sys
import tempfile

KATALOG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KATALOG)
# Własne profile z tego komputera nie mogą trafić do dokumentacji.
os.environ["USZCZELKI_DANE"] = tempfile.mkdtemp(prefix="uszczelki_dok_")

from uszczelki import (WERSJA, dobor, korek_gwintowany, osiowe, plaskie_opis, przekroje, przyssawki, rysunek, rysunek_korka,  # noqa: E402
                       wywijanie)
from uszczelki import obliczenia as obl  # noqa: E402
from uszczelki.parametry import wartosci  # noqa: E402
from uszczelki.projekt import DO_WYWINIECIA, PARAMETRY_WSPOLNE, W_ZABUDOWIE, Projekt  # noqa: E402

DOKUMENTACJA = os.path.join(KATALOG, "dokumentacja")
OBRAZY = os.path.join(DOKUMENTACJA, "obrazy")
JEDNOSTKI = ("mm", "°", "%", "szt.", "kPa")
# Kształty obrotowe, których przekrój nie wymaga FreeCAD.
OSIOWE = (("przyssawka", "Przyssawka", "Czasza i szyjka wspólne dla sześciu zakończeń. Opis i dobór: [Przyssawki](PRZYSSAWKI.md).",
           przyssawki.PARAMETRY, przyssawki.przekroj, {"zakonczenie": przyssawki.PRZYLACZE}),
          ("kapturek", "Kapturek na rurkę", "Zakrywa koniec rurki, śruby albo wałka.", osiowe.KAPTUREK, osiowe.kapturek, {}),
          ("korek", "Korek do rury", "Miękkie żebra uszczelniają rurę od środka.", osiowe.KOREK, osiowe.korek, {}),
          ("v_ring", "V-ring na wałek", "Obraca się z wałkiem, a warga opiera się o ściankę.", osiowe.V_RING, osiowe.v_ring, {}))


def _zapisz(nazwa, tekst, katalog=DOKUMENTACJA):
    os.makedirs(katalog, exist_ok=True)
    with open(os.path.join(katalog, nazwa), "w", encoding="utf-8") as plik:
        plik.write(tekst)


def _liczba(x):
    return f"{x:g}".replace(".", ",")


def _tabela(parametry):
    wiersze = ["| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |", "|---|---|---|---|---|"]
    for p in parametry:
        if p.jednostka in JEDNOSTKI:
            domyslna, zakres = f"{_liczba(p.domyslna)} {p.jednostka}", f"{_liczba(p.minimum)}–{_liczba(p.maksimum)}"
        elif p.opcje:
            domyslna, zakres = p.domyslna, "; ".join(p.opcje)
        else:
            domyslna, zakres = {True: "tak", False: "nie"}.get(p.domyslna, p.domyslna or "–"), p.jednostka
        wiersze.append(f"| {p.etykieta} | `{p.nazwa}` | {domyslna} | {zakres} | {p.podpowiedz} |")
    return "\n".join(wiersze)


def biblioteka():
    czesci = [f"# Biblioteka przekrojów – Uszczelki {WERSJA}\n",
              "Plik powstaje z kodu poleceniem `python3 narzedzia/zbuduj_dokumentacje.py`. Rysunki pokazują wymiary domyślne.\n"]
    for r in przekroje.PRZEKROJE:
        _zapisz(f"przekroj_{r.kod}.svg", rysunek.przekroj(r.buduj(), podpis=r.nazwa, bezstykowy=r.kod == "labiryntowy"), OBRAZY)
        czesci.append(f"## {r.nazwa}\n\nKod: `{r.kod}`. {r.opis}\n\n![{r.nazwa}](obrazy/przekroj_{r.kod}.svg)\n\n{_tabela(r.parametry)}\n")
    czesci.append(f"## Kształt, zabudowa i druk – wspólne dla wszystkich przekrojów\n\n{_tabela(PARAMETRY_WSPOLNE)}\n")
    czesci.append("## Uszczelki płaskie\n\n" + "\n".join(f"- **{n}** (`{kod}`): {o}" for kod, (n, o, _) in plaskie_opis.RODZAJE.items())
                  + f"\n\n{_tabela(plaskie_opis.PARAMETRY)}\n")
    for kod, nazwa, opis, parametry, przekroj, zmiany in OSIOWE:
        svg = rysunek.przekroj(przekroj(wartosci(parametry, zmiany)), podpis=f"{nazwa}: połowa przekroju, oś obrotu po lewej", bezstykowy=True)
        czesci.append(_osiowy(kod, nazwa, opis, parametry, svg))
    czesci.append(_osiowy("korek_gwintowany", "Korek z gwintem", "Wkręcany w otwór po dławiku, pełny albo rozcięty i zakładany na przewód z boku. "
                          "Opis i montaż: [Instrukcja](INSTRUKCJA.md).", korek_gwintowany.PARAMETRY,
                          rysunek_korka.rysunek(wartosci(korek_gwintowany.PARAMETRY))))
    _zapisz("BIBLIOTEKA_PRZEKROJOW.md", "\n".join(czesci))


def _osiowy(kod, nazwa, opis, parametry, svg):
    _zapisz(f"osiowy_{kod}.svg", svg, OBRAZY)
    return f"## {nazwa}\n\nKod: `{kod}`. {opis}\n\n![{nazwa}](obrazy/osiowy_{kod}.svg)\n\n{_tabela(parametry)}\n"


def rysunki_instrukcji():
    na_walku = {"zabudowa": obl.W_WALKU, "bez_rowka": True, "srednica_walka": 33.0, "srednica_otworu": 39.6, "naciag": 7.0}
    _zapisz("wywijanie.svg", rysunek.dla_postaci(Projekt("profil_d", na_walku), DO_WYWINIECIA), OBRAZY)
    warga = dobor.dobierz("czapka")
    _zapisz("warga_w_rowku.svg", rysunek.dla_postaci(Projekt(warga.kod, warga.parametry), W_ZABUDOWIE), OBRAZY)
    _zapisz("zlozenie.svg", rysunek.dla_postaci(Projekt("wargowy_2", {"srednica": 60.0}), W_ZABUDOWIE), OBRAZY)


def wzory():
    wiersze = [f"# Wzory – Uszczelki {WERSJA}\n", "Plik powstaje z kodu. Te same opisy pokazuje panel po najechaniu na wynik.\n",
               "| Wielkość | Wzór | Jednostka | Źródło | Zakres stosowania |", "|---|---|---|---|---|"]
    wiersze += [f"| {w.nazwa} | {w.wzor} | {w.jednostka} | {w.zrodlo} | {w.zakres} |" for w in obl.WZORY.values()]
    wiersze += ["\n## Wywijanie\n", "| Wielkość | Wzór | Źródło |", "|---|---|---|"]
    wiersze += [f"| {n} | {w} | {z} |" for n, w, z in wywijanie.WZORY_WYWIJANIA]
    _zapisz("WZORY.md", "\n".join(wiersze) + "\n")


if __name__ == "__main__":
    biblioteka()
    rysunki_instrukcji()
    wzory()
