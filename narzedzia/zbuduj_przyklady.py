"""Buduje przykładowe projekty w folderze `przyklady`.

Bez argumentów powstają wszystkie. Numery w zmiennej USZCZELKI_PRZYKLADY,
np. „11 12”, budują tylko wybrane: starsze pliki zostają, bo testy
sprawdzają na nich zgodność z poprzednimi wersjami.

Uruchom w FreeCAD z oknem (Makro → Wykonaj), żeby pliki zapamiętały kolory
i widoczność. Przykłady powstają z tych samych funkcji co w panelu, więc po
zmianie dodatku wystarczy uruchomić skrypt jeszcze raz.
"""

import os
import sys
from types import SimpleNamespace

KATALOG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KATALOG)

import FreeCAD as App  # noqa: E402
import Part  # noqa: E402
from uszczelki import (WERSJA, bryly_przyssawek, dobor, eksport, kontury, korek_gwintowany, obiekty, plaskie_opis, plik_3mf, probki,  # noqa: E402
                       przyssawki, wydruk, zalezne)
from uszczelki import jezyk  # noqa: E402
from uszczelki import obliczenia as obl  # noqa: E402
from uszczelki import technologia as tech  # noqa: E402
from uszczelki.projekt import DO_DRUKU, DO_WYWINIECIA, W_ZABUDOWIE  # noqa: E402

V = App.Vector
# Przykłady mają polskie nazwy, także gdy FreeCAD działa w innym języku.
os.environ["SQ2KRR_JEZYK"] = "pl"
jezyk.jezyk.cache_clear()


def _sciana(ksztalt, warunek):
    return next(f"Face{i}" for i, s in enumerate(ksztalt.Faces, 1) if warunek(s))


def _gora(obj):
    z = obj.Shape.BoundBox.ZMax
    return _sciana(obj.Shape, lambda s: isinstance(s.Surface, Part.Plane) and abs(s.CenterOfMass.z - z) < 1e-6)


def _czesc(dok, nazwa, bryla):
    obj = dok.addObject("Part::Feature", nazwa)
    obj.Shape = bryla
    if App.GuiUp:
        obj.ViewObject.ShapeColor = (0.78, 0.81, 0.84)
        obj.ViewObject.Transparency = 30
    return obj


def _zaokraglone(dlugosc, szerokosc, wysokosc, promien):
    return Part.Face(kontury.prostokat(dlugosc, szerokosc, promien)).extrude(V(0, 0, wysokosc))


def _na_okregu(promien, kat):
    p = App.Rotation(V(0, 0, 1), kat).multVec(V(promien, 0, 0))
    return p.x, p.y


def _w_rowku(uszczelka, czesc, dane_rowka=None):
    """Uszczelka na ścianie części, wycięty rowek i położenie po założeniu."""
    uszczelka.Zrodlo = (czesc, [_gora(czesc)])
    rowek = zalezne.utworz_rowek(uszczelka, dane_rowka)
    czesc.Document.recompute()
    zalezne.wytnij(czesc, rowek)
    uszczelka.Postac = W_ZABUDOWIE


def o_ring_pokrywy_anteny(dok):
    obudowa = Part.makeCylinder(45, 25).cut(Part.makeCylinder(34, 22, V(0, 0, 4)))
    obudowa = obudowa.cut([Part.makeCylinder(1.25, 12, V(*_na_okregu(41.5, 90 * i + 45), 14)) for i in range(4)])
    podstawa = _czesc(dok, "ObudowaAnteny", obudowa)
    u = obiekty.utworz_profilowa(dok, "o_ring", {"ksztalt_drogi": kontury.Z_MODELU, "srednica_przekroju": 2.5, "splaszczenie": 0.3,
                                                 "odsuniecie_konturu": -7.7})
    _w_rowku(u, podstawa)


def d_drukowana_na_plasko(dok):
    obiekty.utworz_profilowa(dok, "profil_d", {"srednica": 50.0, "zabudowa": obl.OSIOWA}).Postac = DO_DRUKU


def d_do_wywiniecia(dok):
    u = obiekty.utworz_profilowa(dok, "profil_d", {"zabudowa": obl.W_WALKU, "bez_rowka": True, "srednica_walka": 33.0,
                                                   "srednica_otworu": 39.6, "naciag": 7.0})
    u.Postac = DO_WYWINIECIA
    dok.recompute()
    zalezne.utworz_porownanie(u)


def dwuwargowa(dok):
    u = obiekty.utworz_profilowa(dok, "wargowy_2", {"srednica": 60.0, "zabudowa": obl.OSIOWA})
    zalezne.utworz_zlozenie(u, zalezne.utworz_rowek(u))


def trojwargowa(dok):
    u = obiekty.utworz_profilowa(dok, "wargowy_3", {"ksztalt_drogi": kontury.PROSTOKAT, "dlugosc_konturu": 90.0, "szerokosc_konturu": 60.0,
                                                    "promien_konturu": 15.0, "zabudowa": obl.OSIOWA})
    zalezne.utworz_zlozenie(u, zalezne.utworz_rowek(u))


def obudowa_elektroniki(dok):
    bryla = _zaokraglone(130, 90, 32, 10).cut(_zaokraglone(112, 72, 32, 4).translated(V(0, 0, 3)))
    obudowa = _czesc(dok, "Obudowa", bryla)
    u = obiekty.utworz_profilowa(dok, "profil_d", {"ksztalt_drogi": kontury.Z_MODELU, "szerokosc": 3.0, "wysokosc": 3.0, "wysokosc_scianki": 0.8,
                                                   "odsuniecie_konturu": -4.5})
    _w_rowku(u, obudowa)


def z_otworami_m3_i_m4(dok):
    otwory = "-42; -27; 4,5 | 42; -27; 4,5 | 42; 27; 4,5 | -42; 27; 4,5 | 0; -27; 3,4 | 0; 27; 3,4"
    u = obiekty.utworz_plaska(dok, "plaska_zaokraglona", {
        "dlugosc": 100.0, "szerokosc": 70.0, "szerokosc_pasa": 14.0, "uklad_otworow": plaskie_opis.WLASNE, "lista_otworow": otwory,
        "naddatek_otworow": 2.4, "liczba_linii": 1, "polozenie_linii": 1.6})
    dok.recompute()
    zalezne.utworz_tuleje(u)


def komorowa(dok):
    obiekty.utworz_profilowa(dok, "komorowy", {"ksztalt_drogi": kontury.PROSTOKAT, "dlugosc_konturu": 90.0, "szerokosc_konturu": 60.0,
                                               "promien_konturu": 10.0, "szerokosc": 5.0, "wysokosc": 5.0, "zgniot": 25.0,
                                               "liczba_odpowietrzen": 4})


def nieregularna_pokrywa(dok):
    punkty = [V(0, 0), V(110, 0), V(130, 35), V(95, 80), V(40, 80), V(30, 50), V(0, 40), V(0, 0)]
    obrys = kontury.zaokraglij_naroza(Part.makePolygon(punkty), 8)
    otwory = [(10, 10), (60, 9), (106, 9), (118, 36), (91, 70), (46, 70), (10, 32)]
    bryla = Part.Face(obrys).extrude(V(0, 0, 6)).cut([Part.makeCylinder(1.7, 8, V(x, y, -1)) for x, y in otwory])
    pokrywa = _czesc(dok, "Pokrywa", bryla)
    u = obiekty.utworz_plaska(dok, "plaska_z_konturu", {"cofniecie": 1.0, "szerokosc_pasa": 15.0, "liczba_linii": 1, "polozenie_linii": 1.6})
    u.Zrodlo = (pokrywa, [_gora(pokrywa)])


def probki_technologiczne(dok):
    druk, y = tech.Druk(), 0.0
    for nazwa, generator, _ in probki.ZESTAWY:
        y = wydruk.wstaw_zestaw(dok, nazwa, generator(druk), y)


def oslona_anteny(dok):
    """Miękka warga w rowku szyjki, pod nasuwaną osłonę Ø62."""
    d = dobor.dobierz("czapka")
    u = obiekty.utworz_profilowa(dok, d.kod, d.parametry, "Uszczelka osłony 62")
    zalezne.utworz_zlozenie(u, zalezne.utworz_rowek(u))


def krawedz_blachy(dok):
    """Dwie taśmy na krawędź i osłona otworu z przewodem."""
    for nr, dodatek in enumerate(("garb z boku", "bez dodatku")):
        d = dobor.dobierz("blacha", {"dodatek_nakladki": dodatek})
        obiekty.utworz_profilowa(dok, d.kod, d.parametry, f"Krawędź blachy – {dodatek}").Placement.Base = V(0, 20 * nr, 0)
    d = dobor.dobierz("przewod", {"rodzaj_przepustu": dobor.STOPNIOWANY})
    obiekty.utworz_specjalna(dok, d.kod, d.parametry).Placement.Base = V(0, -25, 0)


NISKA = {"zakonczenie": przyssawki.BOCZNE, "srednica_przyssawki": 30.0, "typowa_rurka": "wężyk 4 mm"}


def przyssawki_i_dzwignia(dok):
    """Wszystkie zakończenia obok siebie; zestaw z dźwignią ma też części sztywne."""
    x = 0.0
    for nazwa, pomiary in (("Ucho", {"zakonczenie": przyssawki.UCHO}), ("Uchwyt na przewód hamulcowy", {"zakonczenie": przyssawki.UCHWYT}),
                           ("Dźwignia", {"zakonczenie": przyssawki.DZWIGNIA}), ("Przyłącze podciśnienia", {"zakonczenie": przyssawki.PRZYLACZE}),
                           ("Mieszkowa z przyłączem", {"zakonczenie": przyssawki.PRZYLACZE, "powierzchnia": dobor.SKOKOWA}),
                           ("Grzybek", {"zakonczenie": przyssawki.GRZYBEK}), ("Niska z rurką z boku", NISKA)):
        d = dobor.dobierz("przyssawka", pomiary)
        obj = obiekty.utworz_specjalna(dok, d.kod, d.parametry, f"Przyssawka – {nazwa}")
        obj.Placement.Base = V(x, 0, 0)
        dok.recompute()
        if pomiary["zakonczenie"] == przyssawki.DZWIGNIA:
            zalezne.utworz_dzwignie(obj)
        x += 72.0


GWINTY_DLAWIKA = ("PG7", "PG9")
KORKI = (("rozcięty na przewód 4 mm", {}), ("rozcięty na przewód 4 mm, moletowany", {"ksztalt_lba": korek_gwintowany.MOLETOWANY}),
         ("rozcięty na przewód 3 mm", {"srednica_przewodu": 3.0}), ("pełny", {"wersja_korka": korek_gwintowany.PELNY}))
OBROT_BS = -90.0    # stopnie; bez niego rowek dokręcony w gnieździe stacji BS (Generator Anten 7.2) patrzyłby w bok, a nie w dół


def korki_dlawika(dok):
    """Korki w miejsce dławika stacji bazowej RTK, który wypadł od strony masztu."""
    for rzad, gwint in enumerate(GWINTY_DLAWIKA):
        for kolumna, (opis, pomiary) in enumerate(KORKI):
            d = dobor.dobierz("dlawik", {"gwint_korka": gwint, **pomiary})
            obj = obiekty.utworz_specjalna(dok, d.kod, {**d.parametry, "obrot_rowka": OBROT_BS}, f"Korek {gwint} – {opis}")
            obj.Placement.Base = V(30 * kolumna, -30 * rzad, 0)


PRZYKLADY = (
    ("01_O-ring_pokrywy_anteny", o_ring_pokrywy_anteny),
    ("02_Profil_D_drukowany_na_plasko", d_drukowana_na_plasko),
    ("03_Profil_D_do_wywiniecia", d_do_wywiniecia),
    ("04_Dwuwargowa", dwuwargowa),
    ("05_Trojwargowa", trojwargowa),
    ("06_Obudowa_elektroniki", obudowa_elektroniki),
    ("07_Otwory_M3_i_M4", z_otworami_m3_i_m4),
    ("08_Komorowa", komorowa),
    ("09_Nieregularna_pokrywa", nieregularna_pokrywa),
    ("10_Probki_technologiczne", probki_technologiczne),
    ("11_Oslona_anteny_warga", oslona_anteny),
    ("12_Krawedz_blachy_i_przepust", krawedz_blachy),
    ("13_Przyssawki", przyssawki_i_dzwignia),
    ("14_Korki_w_miejsce_dlawika", korki_dlawika),
)


def _proba_wcisku(dok):
    """Trzy niskie przyssawki różniące się tylko otworem: po wydruku wiadomo, który trzyma rurkę na danej drukarce."""
    modele = []
    for wcisk in (0.2, 0.0, -0.3):
        d = dobor.dobierz("przyssawka", NISKA)
        obj = obiekty.utworz_specjalna(dok, d.kod, {**d.parametry, "wcisk_rurki": wcisk}, f"Otwór {4 - wcisk:.1f} mm".replace(".", ","))
        dok.recompute()
        modele.append(wydruk.obiekt_druku(obj))
    return modele


def _sztywne_do_wyboru(w):
    """Mechanizm napinający i po jednej rączce z każdego kształtu, na przemian z obydwoma rodzajami moletowania."""
    czesci = [(nazwa.capitalize(), bryly_przyssawek.do_druku(nazwa, w)) for nazwa in bryly_przyssawek.potrzebne_czesci(w)
              if nazwa not in (bryly_przyssawek.DZWIGNIA, bryly_przyssawek.SWORZEN)]
    for nr, ksztalt in enumerate(przyssawki.RACZKI):
        chwyt = (przyssawki.POPRZECZNE, przyssawki.KRZYZOWE)[nr % 2]
        wariant = SimpleNamespace(**{**vars(w), "ksztalt_raczki": ksztalt, "chwyt_raczki": chwyt})
        czesci.append((f"Rączka {ksztalt}, {chwyt}", bryly_przyssawek.do_druku(bryly_przyssawek.DZWIGNIA, wariant)))
    return [plik_3mf.ObiektDruku(eksport.czesc(nazwa, bryla)) for nazwa, bryla in czesci]


def pliki_przyssawek(katalog):
    """Próba do wydrukowania: części z TPU na jednym stole, a sztywny mechanizm i wszystkie rączki na drugim. Bez ustawień drukarki."""
    dok = App.newDocument("Proba", hidden=True)
    modele = []
    for etykieta, pomiary in (("Ucho 50 mm", {"zakonczenie": przyssawki.UCHO}),
                              ("Uchwyt 4,75 mm", {"zakonczenie": przyssawki.UCHWYT, "srednica_przyssawki": 40.0}),
                              ("Przyłącze 50 mm, wężyk 6 mm, pierścień E12", {"zakonczenie": przyssawki.PRZYLACZE, "typowa_rurka": "wężyk 6 mm"}),
                              ("Niska 30 mm, rurka 4 mm, pierścień E5", NISKA),
                              ("Tarcza dźwigni 50 mm", {"zakonczenie": przyssawki.DZWIGNIA})):
        d = dobor.dobierz("przyssawka", pomiary)
        obj = obiekty.utworz_specjalna(dok, d.kod, d.parametry, etykieta)
        dok.recompute()
        modele.append(wydruk.obiekt_druku(obj))
    eksport.zapisz_3mf(os.path.join(katalog, f"13_Przyssawki_TPU-{WERSJA}.3mf"), modele)
    w = obiekty.wartosci_specjalnej(obj)
    eksport.zapisz_3mf(os.path.join(katalog, f"13_Przyssawki_czesci_sztywne-{WERSJA}.3mf"), _sztywne_do_wyboru(w))
    eksport.zapisz_3mf(os.path.join(katalog, f"13_Przyssawki_niskie_rurka_4_mm-{WERSJA}.3mf"), _proba_wcisku(dok))
    App.closeDocument(dok.Name)


def pliki_korkow(katalog):
    """Po jednym pliku do druku na gwint. Bez ustawień drukarki."""
    dok = App.newDocument("Korki", hidden=True)
    korki_dlawika(dok)
    dok.recompute()
    for gwint in GWINTY_DLAWIKA:
        modele = [wydruk.obiekt_druku(obj) for obj in dok.Objects if obj.GwintKorka == gwint]
        eksport.zapisz_3mf(os.path.join(katalog, f"14_Korki_{gwint}-{WERSJA}.3mf"), modele)
    App.closeDocument(dok.Name)


def zbuduj(nazwa, funkcja, katalog):
    dok = App.newDocument("Przyklad")
    funkcja(dok)
    dok.recompute()
    bledne = [f"{o.Label}: {o.getStatusString()}" for o in dok.Objects if not o.isValid()]
    if bledne:
        raise RuntimeError(f"{nazwa}: {'; '.join(bledne)}")
    _ustaw_widok(dok)
    dok.saveAs(os.path.join(katalog, f"{nazwa}-{WERSJA}.FCStd"))
    App.closeDocument(dok.Name)


def _ustaw_widok(dok):
    if not App.GuiUp:
        return
    import FreeCADGui as Gui
    widok = Gui.getDocument(dok.Name).activeView()
    widok.viewIsometric()
    widok.fitAll()


def zbuduj_wszystkie(katalog=os.path.join(KATALOG, "przyklady")):
    os.makedirs(katalog, exist_ok=True)
    wybrane = os.environ.get("USZCZELKI_PRZYKLADY", "").split()
    for nazwa, funkcja in PRZYKLADY:
        if not wybrane or nazwa[:2] in wybrane:
            zbuduj(nazwa, funkcja, katalog)
    if not wybrane or "13" in wybrane:
        pliki_przyssawek(katalog)
    if not wybrane or "14" in wybrane:
        pliki_korkow(katalog)


# --- Pliki do druku -------------------------------------------------------------

PROFILE_DRUKU = (
    ("TPU_90A_dysza_0.4_szczelna", "Bambu TPU 90A", {"dysza": "0,4", "struktura": tech.SZCZELNA}, "profil_d"),
    ("TPU_95A_HF_dysza_0.4_szczelna", "Bambu TPU 95A HF", {"dysza": "0,4", "struktura": tech.SZCZELNA}, "wargowy_2"),
    ("TPU_85A_dysza_0.6_miekka", "Bambu TPU 85A", {"dysza": "0,6", "struktura": tech.GABCZASTA}, "profil_d"),
)


def zbuduj_pliki_druku(katalog=KATALOG):
    """Gotowe projekty 3MF i profile. Wymaga profili Bambu Studio na tym komputerze."""
    przyklady, profile = os.path.join(katalog, "przyklady"), os.path.join(katalog, "profile_druku")
    os.makedirs(profile, exist_ok=True)
    for nazwa in ("02_Profil_D_drukowany_na_plasko", "05_Trojwargowa", "06_Obudowa_elektroniki", "08_Komorowa"):
        dok = App.openDocument(os.path.join(przyklady, f"{nazwa}-{WERSJA}.FCStd"), True)
        uszczelka = next(o for o in dok.Objects if obiekty.jest_uszczelka(o))
        wydruk.zapisz_projekt_bambu(uszczelka, os.path.join(przyklady, f"{nazwa}-{WERSJA}.3mf"))
        App.closeDocument(dok.Name)
    wydruk.zapisz_zestaw(przyklady, f"10_Kalibracja_wymiarow-{WERSJA}", probki.kalibracja(tech.Druk()), "Bambu TPU 95A HF", tech.Druk())
    dok = App.newDocument("Profile", hidden=True)
    for nazwa, material, druk, kod in PROFILE_DRUKU:
        u = obiekty.utworz_profilowa(dok, kod, {"material": material, **druk}, f"{nazwa}-{WERSJA}")
        dok.recompute()
        wydruk.zapisz_profile(u, profile)
    App.closeDocument(dok.Name)


if __name__ == "__main__":
    zbuduj_wszystkie()
