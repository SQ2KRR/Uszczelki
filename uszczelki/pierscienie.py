"""Pierścienie osadcze, które trzymają szyjkę przyssawki w płytce.

Pierścień E wsuwasz z boku w głęboki rowek. Rowek pod seger ma według normy
0,2–0,5 mm, czyli mniej, niż drukarka odda w TPU. Dlatego jest wydrukowany aż do
średnicy segera bez naprężenia, a daszek nad nim jest szerszy od szyjki.
"""

from dataclasses import dataclass

from .jezyk import T
from .kontur import BladGeometrii
from .uwagi import liczba

BEZ, PIERSCIEN_E, SEGER = "bez rowka", "pierścień E", "seger"
MOCOWANIA = (BEZ, PIERSCIEN_E, SEGER)
NAJPLYTSZY_E = 1.0     # mm na stronę; płytszy rowek w TPU by się wycierał
SCIANKA_POD_ROWKIEM = 1.6
WYSTEP_DASZKA = 0.6    # mm na stronę ponad szyjkę, tylko pod seger; TPU ugina się, gdy przechodzi przez otwór

# DIN 6799: średnica rowka, wałek od, wałek do, grubość, średnica zewnętrzna po założeniu.
_E = ((3.2, 4, 5, 0.6, 7.3), (4, 5, 7, 0.7, 9.3), (5, 6, 8, 0.7, 11.3), (6, 7, 9, 0.7, 12.3), (7, 8, 11, 0.9, 14.3), (8, 9, 12, 1.0, 16.3),
      (9, 10, 14, 1.1, 18.8), (10, 11, 15, 1.2, 20.4), (12, 13, 18, 1.3, 23.4), (15, 16, 24, 1.5, 29.4), (19, 20, 31, 1.75, 37.6),
      (24, 25, 38, 2.0, 44.6))
# DIN 471: wałek, średnica wewnętrzna bez naprężenia, grubość, miejsce potrzebne na rozgięty pierścień.
_SEGERY = ((9, 8.4, 1.0, 16.0), (10, 9.3, 1.0, 17.0), (12, 11.0, 1.0, 19.0), (14, 12.9, 1.0, 21.4), (15, 13.8, 1.0, 22.6), (20, 18.5, 1.2, 28.4),
           (25, 23.2, 1.2, 34.2), (30, 27.9, 1.5, 40.5))


@dataclass(frozen=True)
class Pierscien:
    nazwa: str
    szyjka: float     # średnica szyjki, na którą wchodzi
    rowek: float      # średnica dna rowka
    grubosc: float
    wolne: float      # tyle miejsca zajmuje nad płytką
    daszek: float     # średnica nad rowkiem

    @property
    def oparcie(self):
        """O tyle z każdej strony daszek zachodzi na pierścień."""
        return (self.daszek - self.rowek) / 2


def dobierz(rodzaj, szyjka, otwor=0.0):
    """Najcieńsza szyjka nie mniejsza od podanej, a w niej możliwie płytki rowek.

    `otwor` to średnica kanału w szyjce; pod rowkiem musi zostać ścianka.
    """
    najmniej = otwor + 2 * SCIANKA_POD_ROWKIEM if otwor else 0.0
    pasuja = [p for p in (_pierscien_e, _seger)[rodzaj == SEGER](szyjka) if p.rowek >= najmniej]
    if not pasuja:
        raise BladGeometrii(T("Do szyjki {0} mm z tak dużym otworem nie ma pierścienia. Wybierz cieńszą rurkę albo mocowanie „bez rowka”.").format(
            liczba(szyjka, 1)))
    return min(pasuja, key=lambda p: (p.szyjka, -p.rowek))


def _pierscien_e(szyjka):
    for rowek, od, do, grubosc, wolne in _E:
        srednica = max(szyjka, od, rowek + 2 * NAJPLYTSZY_E)
        if srednica <= do:
            yield Pierscien(f"E {rowek:g} (DIN 6799)", srednica, rowek, grubosc, wolne, srednica)


def _seger(szyjka):
    """Segera nie da się dobrać do dowolnej średnicy, więc to szyjka dopasowuje się do niego."""
    for walek, rowek, grubosc, wolne in _SEGERY:
        if walek >= szyjka:
            yield Pierscien(f"Z{walek:g} (DIN 471)", walek, rowek, grubosc, wolne, walek + 2 * WYSTEP_DASZKA)
