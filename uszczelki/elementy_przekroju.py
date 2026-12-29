"""Elementy wspólne dla kilku przekrojów: gabaryt, wielokąt, warga, komora."""

import math

from .kontur import Kontur, Luk, Odcinek, Przekroj, Wymiar, zaokraglona_lamana

UWAGA_PROMIEN = "Promień zaokrąglenia nie mieści się w przekroju – użyto największego możliwego."


def wymiary_obrysu(przekroj, opis_b="B", opis_h="H"):
    u0, u1, v0, v1 = przekroj.zakres()
    return [Wymiar((u0, v0), (u1, v0), opis_b, "poziomy", -1),
            Wymiar((u0, v0), (u0, v1), opis_h, "pionowy", -1)]


def z_wielokata(punkty, komory=(), wymiary=None, opisy=("B", "H")):
    obrys, zmniejszono = zaokraglona_lamana(punkty)
    p = Przekroj(obrys, list(komory), uwagi=[UWAGA_PROMIEN] if zmniejszono else [])
    p.wymiary = wymiary_obrysu(p, *opisy) + list(wymiary or [])
    return p


def warga_ukosna(os, kat, podstawa, czubek, nasada, koniec, przejscie):
    """Wierzchołki wargi od prawej strony nasady do lewej (kierunek obiegu)."""
    d, n = (math.sin(kat), math.cos(kat)), (math.cos(kat), -math.sin(kat))
    pol = nasada / (2 * math.cos(kat))
    s = (os + (czubek - koniec / 2 - podstawa) * math.tan(kat), czubek - koniec / 2)
    # 0,49 zamiast 0,5: zostaje krótki odcinek między łukami czubka,
    # którego potrzebuje Open CASCADE przy obrocie.
    r, k = koniec * 0.49, koniec / 2
    return [(os + pol, podstawa, przejscie), (s[0] + (d[0] + n[0]) * k, s[1] + (d[1] + n[1]) * k, r),
            (s[0] + (d[0] - n[0]) * k, s[1] + (d[1] - n[1]) * k, r), (os - pol, podstawa, przejscie)]


def kropla(srodek, r):
    """Koło z dachem 45°: górna część komory drukuje się bez podpór."""
    k = math.pi / 4
    luk = Luk(srodek, (r, 0.0), (0.0, r), math.pi - k, 2 * math.pi + k)
    szczyt = (srodek[0], srodek[1] + r * math.sqrt(2))
    return Kontur([luk, Odcinek(luk.punkt(1), szczyt), Odcinek(szczyt, luk.punkt(0))])


def kropla_w_kole(srodek, r):
    """Największa kropla w kole: dno i szczyt dotykają koła o promieniu r."""
    rk = 2 * r / (1 + math.sqrt(2))
    return kropla((srodek[0], srodek[1] - (r - rk)), rk)


def podmien_odcinek(kontur, p, q, segment):
    """Zastępuje prosty odcinek p–q innym segmentem o tych samych końcach."""
    def pasuje(s):
        return math.dist(s.punkt(0), p) < 1e-6 and math.dist(s.punkt(1), q) < 1e-6
    return Kontur([segment if pasuje(s) else s for s in kontur.segmenty])
