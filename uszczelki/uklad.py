"""Ustawienie przekroju względem osi pierścienia albo ścieżki."""

from .jezyk import T
from .kontur import BladGeometrii, Przeksztalcenie, przesuniecie

# Strona, w którą patrzy strona robocza uszczelki.
W_GORE, W_DOL, NA_ZEWNATRZ, DO_SRODKA = "w górę", "w dół", "na zewnątrz", "do środka"
KIERUNKI = (W_GORE, W_DOL, NA_ZEWNATRZ, DO_SRODKA)
PIONOWE = (W_GORE, W_DOL)

# Kształty linii, wzdłuż której biegnie uszczelka, i obrysu płaskiej uszczelki.
OKRAG, OWAL, ELIPSA, PROSTOKAT, WIELOKAT, Z_MODELU = ("okrąg", "owal", "elipsa", "prostokąt", "wielokąt", "kontur z modelu")
KSZTALTY = (OKRAG, OWAL, ELIPSA, PROSTOKAT, WIELOKAT, Z_MODELU)
# Odcinek ma tylko uszczelka z przekrojem: taśma cięta na wymiar i nakładka na krawędź.
ODCINEK = "odcinek prosty"
KSZTALTY_DROGI = (*KSZTALTY, ODCINEK)


def ustaw_przekroj(przekroj, kierunek, promien=0.0):
    """Przekrój (u, v) → (promień, wysokość); spód leży na z = 0.

    `promien`: dla kierunków pionowych środek szerokości, dla promieniowych
    promień, na którym leży podstawa.
    """
    u0, _, _, v1 = przekroj.zakres()
    if kierunek == W_GORE:
        m = przesuniecie(promien, 0)
    elif kierunek == W_DOL:
        m = Przeksztalcenie(m22=-1, t1=promien, t2=v1)
    elif kierunek == NA_ZEWNATRZ:
        m = Przeksztalcenie(0, 1, 1, 0, promien, -u0)
    elif kierunek == DO_SRODKA:
        m = Przeksztalcenie(0, -1, 1, 0, promien, -u0)
    else:
        raise BladGeometrii(T("Nieznany kierunek strony roboczej: {0}.").format(kierunek))
    return przekroj.przeksztalc(m)
