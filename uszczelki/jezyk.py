"""Język interfejsu dodatku. Plik wspólny dla wszystkich dodatków SQ2KRR.

Tłumaczymy wyłącznie to, co widać. Nazwy opcji i właściwości zapisane w plikach
FCStd zostają po polsku, żeby projekt otworzył się tak samo w każdym języku.
"""
import json
import os
from functools import lru_cache
from pathlib import Path

DODATEK = "Uszczelki"
KATALOGI = Path(__file__).parent / "jezyki"
PREFERENCJE = "User parameter:BaseApp/Preferences/Mod/" + DODATEK
KLUCZ = "JezykInterfejsu"
JEZYKI = {"pl": "Polski", "en": "English", "ru": "Русский"}
NAZWY_FREECAD = {"polish": "pl", "russian": "ru"}


def _ustawienia(sciezka):
    try:
        import FreeCAD
    except ImportError:
        return None
    # Atrapa FreeCAD w testach nie ma ustawień; wtedy zostaje język źródłowy.
    czytaj = getattr(FreeCAD, "ParamGet", None)
    return czytaj(sciezka) if czytaj else None


def _jezyk_freecad():
    ogolne = _ustawienia("User parameter:BaseApp/Preferences/General")
    if ogolne is None:
        return "pl"
    nazwa = ogolne.GetString("Language", "")
    if nazwa:
        return NAZWY_FREECAD.get(nazwa.lower(), "en")
    try:
        from PySide import QtCore
    except ImportError:
        return "en"
    kod = QtCore.QLocale.system().name()[:2].lower()
    return kod if kod in JEZYKI else "en"


@lru_cache(maxsize=1)
def jezyk():
    """Kod języka tej sesji: zmienna środowiska (testy), wybór użytkownika, FreeCAD."""
    wymuszony = os.environ.get("SQ2KRR_JEZYK", "")
    if wymuszony in JEZYKI:
        return wymuszony
    wlasne = _ustawienia(PREFERENCJE)
    wybor = wlasne.GetString(KLUCZ, "") if wlasne is not None else ""
    return wybor if wybor in JEZYKI else _jezyk_freecad()


@lru_cache(maxsize=None)
def katalog(kod):
    if kod == "pl":
        return {}
    try:
        return json.loads((KATALOGI / f"{kod}.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}   # Brak pliku nie może zablokować dodatku.


def T(tekst):
    """Tekst w języku sesji. Bez tłumaczenia wraca oryginał po polsku."""
    return katalog(jezyk()).get(tekst, tekst) if isinstance(tekst, str) else tekst


class PolecenieJezyka:
    """Jedna pozycja menu „Język”: automatycznie, polski, angielski albo rosyjski."""

    def __init__(self, kod):
        self.kod = kod

    def GetResources(self):
        nazwa = JEZYKI.get(self.kod) or "Auto (FreeCAD)"
        return {"MenuText": nazwa, "CmdType": "NoTransaction",
                "ToolTip": f"{DODATEK}: {nazwa}. " + {
                    "pl": "Język interfejsu; działa po ponownym uruchomieniu FreeCAD.",
                    "en": "Interface language; takes effect after restarting FreeCAD.",
                    "ru": "Язык интерфейса; вступает в силу после перезапуска FreeCAD."}[jezyk()]}

    def IsActive(self):
        return True

    def Activated(self):
        import FreeCAD
        import FreeCADGui
        from PySide import QtWidgets
        FreeCAD.ParamGet(PREFERENCJE).SetString(KLUCZ, self.kod)
        FreeCAD.saveParameter()
        # W trzech językach naraz: nowy język nie jest jeszcze włączony.
        QtWidgets.QMessageBox.information(
            FreeCADGui.getMainWindow(), DODATEK,
            "Uruchom ponownie FreeCAD, aby zmienić język.\n"
            "Restart FreeCAD to change the language.\n"
            "Перезапустите FreeCAD, чтобы сменить язык.")


def dodaj_menu_jezyka(srodowisko, menu):
    """Podmenu ma stałą nazwę w dwóch językach, żeby dało się je znaleźć zawsze."""
    import FreeCADGui
    nazwy = []
    for kod in ("", *JEZYKI):
        nazwa = f"{DODATEK}_Jezyk_{kod or 'auto'}"
        FreeCADGui.addCommand(nazwa, PolecenieJezyka(kod))
        nazwy.append(nazwa)
    srodowisko.appendMenu([menu, "Język / Language"], nazwy)


def przecinek(tekst):
    """Znak dziesiętny zgodny z językiem: kropka po angielsku, przecinek po polsku i rosyjsku."""
    return tekst if jezyk() == "en" else tekst.replace(".", ",")
