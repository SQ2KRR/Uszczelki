"""Czytelny rozmiar panelu po pierwszym pokazaniu, bez zmiany ustawień innych paneli."""
from PySide import QtCore


def pokaz_czytelnie(okno, panel, pierwszy=False, preferowana=0):
    """Qt nadaje rozmiar dopiero po przywróceniu układu doków FreeCAD."""
    if pierwszy:
        okno.addDockWidget(QtCore.Qt.RightDockWidgetArea, panel, QtCore.Qt.Horizontal)
    panel.show()
    panel.raise_()

    def dopasuj(wymus=False):
        if not panel.isVisible() or panel.isFloating():
            return
        if okno.dockWidgetArea(panel) != QtCore.Qt.RightDockWidgetArea:
            return  # nie przenosimy panelu przesuniętego przez użytkownika
        szer = max(panel.minimumWidth(), min(640, max(460, round(okno.width() * .32))))
        # Nie przywracamy zapisanego, przypadkowo bardzo wąskiego panelu.
        szer = min(max(szer, int(preferowana or 0)), max(szer, round(okno.width() * .55)))
        wys = round(okno.height() * .85)
        if wymus or panel.width() < min(szer, 440):
            okno.resizeDocks([panel], [szer], QtCore.Qt.Horizontal)
        if wymus or panel.height() < round(okno.height() * .55):
            okno.resizeDocks([panel], [wys], QtCore.Qt.Vertical)

    # Dwie kolejki omijają ułożenie doków podczas aktywacji środowiska pracy.
    # Druga poprawia tylko panel rzeczywiście za mały, nie ręczne poszerzenie.
    QtCore.QTimer.singleShot(0, lambda: dopasuj(pierwszy))
    QtCore.QTimer.singleShot(150, dopasuj)
