"""Wygląd panelu w rodzinie STUDIO: grafit i jeden akcent dodatku.

Kolory neutralne są takie same jak w pozostałych dodatkach. Akcent
„Morski” należy tylko do Uszczelek. Wariant jasny albo ciemny wynika
z bieżącego motywu FreeCAD, więc panel nie odcina się od programu.
"""

from PySide import QtGui, QtWidgets

JASNY = {"tlo": "#EEF0F3", "powierzchnia": "#FFFFFF", "podniesienie": "#F7F8FA", "zaglebienie": "#E4E7EB", "linia": "#D3D8DE",
         "linia_pola": "#77808C", "tekst": "#16191E", "tekst_drugi": "#4B535E", "na_akcencie": "#FFFFFF", "ok": "#1B7A33",
         "uwaga": "#8F5B00", "blad": "#BE1E2D", "akcent": "#0B6E8F"}
CIEMNY = {"tlo": "#1B1E23", "powierzchnia": "#121418", "podniesienie": "#23272D", "zaglebienie": "#0D0F12", "linia": "#30353D",
          "linia_pola": "#69727E", "tekst": "#E9ECF0", "tekst_drugi": "#B3BAC4", "na_akcencie": "#0D0F12", "ok": "#52C46E",
          "uwaga": "#F2B53C", "blad": "#FF6B6B", "akcent": "#4DB8DB"}


def ciemny_motyw():
    """Motywy FreeCAD to arkusze QSS, które nie zmieniają palety Qt,
    dlatego najpierw patrzymy na nazwę arkusza."""
    import FreeCAD as App
    arkusz = App.ParamGet("User parameter:BaseApp/Preferences/MainWindow").GetString("StyleSheet", "").lower()
    motyw = App.ParamGet("User parameter:BaseApp/Preferences/MainWindow").GetString("Theme", "").lower()
    if "dark" in arkusz or "dark" in motyw:
        return True
    if "light" in arkusz or "light" in motyw:
        return False
    return QtWidgets.QApplication.palette().color(QtGui.QPalette.ColorRole.Window).lightness() < 128


PREFERENCJE = "User parameter:BaseApp/Preferences/Mod/Uszczelki"


def kolory():
    """Wygląd wybrany w panelu, a bez wyboru ten co w FreeCAD."""
    import FreeCAD as App
    wybrany = App.ParamGet(PREFERENCJE).GetString("Motyw", "")
    return {"ciemny": CIEMNY, "jasny": JASNY}.get(wybrany) or (CIEMNY if ciemny_motyw() else JASNY)


def przelacz_motyw():
    """Zapamiętuje przeciwny wygląd i zwraca jego kolory."""
    import FreeCAD as App
    App.ParamGet(PREFERENCJE).SetString("Motyw", "jasny" if kolory() is CIEMNY else "ciemny")
    return kolory()


def arkusz(k):
    return f"""
QWidget#UszczelkiPanel, QWidget#UszczelkiTresc, QDialog#UszczelkiOkno {{ background: {k['tlo']}; color: {k['tekst']}; }}
QLabel {{ color: {k['tekst']}; background: transparent; }}
QLabel[rola="tytul"] {{ font-size: 15px; font-weight: 600; }}
QLabel[rola="podtytul"] {{ color: {k['tekst_drugi']}; font-size: 11px; }}
QLabel[rola="karta"] {{ background: {k['podniesienie']}; color: {k['tekst']}; border-left: 3px solid {k['uwaga']}; padding: 6px 8px; }}
QLabel[rola="opis"] {{ color: {k['tekst_drugi']}; font-size: 11px; }}
QLabel[rola="uwaga"] {{ background: {k['powierzchnia']}; border: 1px solid {k['linia']}; border-radius: 4px; padding: 6px; }}
QToolButton[rola="sekcja"] {{ background: {k['podniesienie']}; color: {k['tekst']}; border: none; border-top: 1px solid {k['linia']};
  padding: 7px 8px; font-weight: 600; text-align: left; }}
QToolButton[rola="sekcja"]:hover {{ background: {k['zaglebienie']}; }}
QToolButton[rola="widok"] {{ background: {k['powierzchnia']}; color: {k['tekst_drugi']}; border: 1px solid {k['linia']}; padding: 4px 6px; }}
QToolButton[rola="widok"]:checked {{ color: {k['akcent']}; border-bottom: 2px solid {k['akcent']}; font-weight: 600; }}
QAbstractSpinBox, QComboBox, QLineEdit {{ background: {k['powierzchnia']}; color: {k['tekst']}; border: 1px solid {k['linia_pola']};
  border-radius: 4px; padding: 3px 6px; min-height: 18px; }}
QAbstractSpinBox:focus, QComboBox:focus, QLineEdit:focus {{ border: 2px solid {k['akcent']}; }}
QAbstractItemView {{ background: {k['powierzchnia']}; color: {k['tekst']}; selection-background-color: {k['akcent']};
  selection-color: {k['na_akcencie']}; }}
QCheckBox {{ color: {k['tekst']}; spacing: 6px; }}
QPushButton {{ background: {k['podniesienie']}; color: {k['tekst']}; border: 1px solid {k['linia_pola']}; border-radius: 4px;
  padding: 5px 10px; }}
QPushButton:hover {{ border-color: {k['akcent']}; }}
QPushButton:disabled {{ color: {k['linia_pola']}; border-color: {k['linia']}; }}
QPushButton:checked {{ background: {k['akcent']}; color: {k['na_akcencie']}; border-color: {k['akcent']}; }}
QPushButton[rola="maly"] {{ min-width: 0; padding: 4px 8px; }}
QPushButton::menu-indicator {{ width: 0; image: none; }}
QMenu {{ background: {k['powierzchnia']}; color: {k['tekst']}; border: 1px solid {k['linia_pola']}; padding: 4px; }}
QMenu::item {{ padding: 5px 18px; }}
QMenu::item:selected {{ background: {k['akcent']}; color: {k['na_akcencie']}; }}
QListWidget#Wyniki {{ background: {k['powierzchnia']}; border: 1px solid {k['linia_pola']}; border-radius: 4px; }}
QListWidget#Wyniki::item {{ padding: 4px 6px; border-bottom: 1px solid {k['linia']}; }}
QListWidget#Wyniki::item:hover, QListWidget#Wyniki::item:selected {{ background: {k['podniesienie']}; color: {k['akcent']}; }}
QFrame[rola="wskazanie"] {{ background: transparent; border: 2px solid {k['akcent']}; border-radius: 5px; }}
QPushButton[rola="glowny"] {{ background: {k['akcent']}; color: {k['na_akcencie']}; border: 1px solid {k['akcent']}; font-weight: 600; }}
QPushButton[rola="glowny"]:disabled {{ background: {k['zaglebienie']}; color: {k['linia_pola']}; border-color: {k['linia']}; }}
QScrollArea {{ border: none; background: {k['tlo']}; }}
QTableWidget, QTextBrowser {{ background: {k['powierzchnia']}; color: {k['tekst']}; border: 1px solid {k['linia']}; gridline-color: {k['linia']}; }}
QHeaderView::section {{ background: {k['podniesienie']}; color: {k['tekst_drugi']}; border: none; padding: 4px; }}
QToolTip {{ background: {k['powierzchnia']}; color: {k['tekst']}; border: 1px solid {k['linia_pola']}; padding: 4px; }}
"""
