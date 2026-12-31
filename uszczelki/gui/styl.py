"""Elementy panelu, których nie opisuje wspólny wygląd dodatków (uszczelki/wyglad.py)."""

from ..wyglad import arkusz as wspolny
from ..wyglad import barwy as kolory

PREFERENCJE = "User parameter:BaseApp/Preferences/Mod/Uszczelki"
__all__ = ["PREFERENCJE", "arkusz", "kolory", "role"]


def arkusz(k):
    """Pełny arkusz dla osobnych okien. Panel nakłada wspólną część przez wyglad.ubierz()."""
    return wspolny(k) + role(k)


def role(k):
    return f"""
QLabel[rola="karta"] {{ background: {k['podniesienie']}; color: {k['tekst']}; border-left: 3px solid {k['uwaga']}; padding: 6px 8px; }}
QLabel[rola="opis"] {{ color: {k['tekst_drugi']}; }}
QLabel[rola="uwaga"] {{ background: {k['powierzchnia']}; border: 1px solid {k['linia']}; border-radius: 4px; padding: 6px; }}
QToolButton[rola="sekcja"] {{ background: {k['podniesienie']}; color: {k['tekst']}; border: none; border-top: 1px solid {k['linia']};
  padding: 7px 8px; font-weight: 600; text-align: left; }}
QToolButton[rola="sekcja"]:hover {{ background: {k['zaglebienie']}; }}
QToolButton[rola="widok"] {{ background: {k['powierzchnia']}; color: {k['tekst_drugi']}; border: 1px solid {k['linia']}; padding: 4px 6px; }}
QToolButton[rola="widok"]:checked {{ color: {k['akcent']}; border-bottom: 2px solid {k['akcent']}; font-weight: 600; }}
QListWidget#Wyniki {{ background: {k['powierzchnia']}; border: 1px solid {k['linia_pola']}; border-radius: 4px; }}
QListWidget#Wyniki::item {{ padding: 4px 6px; border-bottom: 1px solid {k['linia']}; }}
QListWidget#Wyniki::item:hover, QListWidget#Wyniki::item:selected {{ background: {k['podniesienie']}; color: {k['akcent']}; }}
QFrame[rola="wskazanie"] {{ background: transparent; border: 2px solid {k['akcent']}; border-radius: 5px; }}
"""
