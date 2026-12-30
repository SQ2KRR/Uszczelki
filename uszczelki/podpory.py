"""Czy ta uszczelka wydrukuje się bez podpór, a jeśli nie – co zmienić.

Podpory z tego samego TPU zrastają się z uszczelką i zostawiają ślady tam,
gdzie ma być szczelnie. Dlatego program najpierw szuka innego ułożenia.
"""

from dataclasses import dataclass

from . import technologia as tech
from .jezyk import T
from .projekt import DO_DRUKU, DO_WYWINIECIA
from .uklad import PIONOWE
from .uwagi import OSTRZEZENIE

WARGOWE = ("wargowy_1", "wargowy_2", "wargowy_3", "wielowargowy", "profil_u", "profil_v", "profil_w")


@dataclass(frozen=True)
class Porada:
    potrzebne: bool
    opis: str = ""
    postac: str = ""    # ułożenie, które usuwa podpory; puste, gdy trzeba zmienić kształt


def porada(projekt, postac=DO_DRUKU):
    wywijany = postac == DO_WYWINIECIA
    if not wiszace(projekt, wywijany):
        return Porada(False)
    if projekt.kierunek in PIONOWE or wywijany:
        return Porada(True, T("Ten przekrój nie stanie płasko na stole. Podobnie uszczelnia profil D albo półokrągły i nie potrzebuje podpór."))
    if projekt.kod in WARGOWE:
        return Porada(True, T("Warga w poprzek pierścienia wisi w druku. „Warga pod czapkę” leży wzdłuż osi i drukuje się bez podpór.") + _wywijanie(projekt),
                      _postac(projekt))
    return Porada(True, T("Prostokątny przekrój wydrukuje się bez podpór w tym ułożeniu.") + _wywijanie(projekt), _postac(projekt))


def wiszace(projekt, wywijany=False):
    """Nawisy, które nie są krótkim mostkiem."""
    przekroj = projekt.przekroj if wywijany else tech.przekroj_do_druku(projekt.przekroj_na_stole(False))
    return [n for n in tech.nawisy(przekroj, projekt.druk) if not n.mostek]


def _da_sie_wywinac(projekt):
    """Druk na płasko pomaga tylko wtedy, gdy przekrój sam wtedy stoi, a wywijanie go nie zniszczy."""
    w = projekt.wywiniecie
    return bool(w) and not wiszace(projekt, True) and not any(u.poziom == OSTRZEZENIE for u in w.uwagi)


def _postac(projekt):
    return DO_WYWINIECIA if _da_sie_wywinac(projekt) else ""


def _wywijanie(projekt):
    return " " + T("Możesz też wydrukować pierścień na płasko i wywinąć po druku.") if _da_sie_wywinac(projekt) else ""
