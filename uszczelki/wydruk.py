"""Przygotowanie obiektów dokumentu do druku i zapis plików."""

import os

import FreeCAD as App

from . import bambu, bryly_przyssawek, eksport, materialy, obiekty, plik_3mf, probki, zalezne
from . import technologia as tech
from .jezyk import T
from .projekt import Projekt
from .sciezki import nazwa_pliku


def ustawienia(obj):
    """(druk, materiał, ustawienia procesu) dla obiektu dodatku."""
    druk, material = obiekty.druk_obiektu(obj), materialy.znajdz(obj.Material)
    proces = tech.ustawienia_procesu(druk, obiekty.przekroj_obiektu(obj), material, _latwo_sie_przewroci(obj))
    if getattr(obj, "Kod", "") == "przyssawka":
        # Wyrównany szew ustawiłby początki wszystkich pętli w jednej linii od brzegu do środka: gotową drogę dla powietrza.
        proces["seam_position"] = "random"
    return druk, material, proces


def _latwo_sie_przewroci(obj):
    if obiekty.rodzina(obj) == "profilowa":
        return obiekty.projekt_obiektu(obj).tasma
    b = obj.Shape.BoundBox
    # Kapturek na cienką rurkę jest jak słupek: dwa razy wyższy niż szeroki.
    return obiekty.rodzina(obj) == "specjalna" and b.ZLength > 1.5 * min(b.XLength, b.YLength)


def obiekt_druku(obj):
    bryla, obszary, _ = obiekty.do_druku(obj)
    druk = obiekty.druk_obiektu(obj)
    wynik = plik_3mf.ObiektDruku(eksport.czesc(obj.Label, bryla))
    if obszary:
        nadpisania = tech.ustawienia_strefy_podstawy(druk, obiekty.przekroj_obiektu(obj))
        wynik.obszary = [eksport.czesc(nazwa, b, nadpisania) for nazwa, b in obszary]
    return wynik


def zapisz_ksztalt(obj, sciezka):
    rozszerzenie = os.path.splitext(sciezka)[1].lower()
    bryla = obiekty.do_druku(obj)[0]
    if rozszerzenie == ".step":
        return eksport.zapisz_step(sciezka, [bryla])
    if rozszerzenie == ".stl":
        return eksport.zapisz_stl(sciezka, [bryla])
    return eksport.zapisz_3mf(sciezka, [plik_3mf.ObiektDruku(eksport.czesc(obj.Label, bryla))])


def zapisz_projekt_bambu(obj, sciezka):
    druk, material, proces = ustawienia(obj)
    return eksport.zapisz_projekt_bambu(sciezka, [obiekt_druku(obj)], druk, material, proces)


def zapisz_do_druku(obj, sciezka):
    """Komplet plików jednym poleceniem: ([ścieżka], czy TPU ma ustawienia druku).

    Część z TPU dostaje ustawienia Bambu Studio, jeżeli program jest
    zainstalowany. Sztywne części dźwigni idą do osobnego pliku, bo
    drukuje się je z innego materiału.
    """
    try:
        pliki, z_ustawieniami = [zapisz_projekt_bambu(obj, sciezka)], True
    except bambu.BrakProfili:
        pliki, z_ustawieniami = [zapisz_ksztalt(obj, sciezka)], False
    sztywne = [o for o in zalezne.czesci_dzwigni(obj) if o.Czesc != bryly_przyssawek.SWORZEN]
    if sztywne:
        w = obiekty.wartosci_specjalnej(obj)
        modele = [plik_3mf.ObiektDruku(eksport.czesc(o.Label, bryly_przyssawek.do_druku(o.Czesc, w))) for o in sztywne]
        podstawa, rozszerzenie = os.path.splitext(sciezka)
        pliki.append(eksport.zapisz_3mf(f"{podstawa} - czesci sztywne{rozszerzenie}", modele))
    return pliki, z_ustawieniami


def zapisz_profile(obj, katalog):
    druk, material, proces = ustawienia(obj)
    return eksport.zapisz_profile(katalog, nazwa_pliku(obj.Label), druk, material, proces)


def lista_ustawien(obj):
    druk, material, proces = ustawienia(obj)
    return eksport.lista_ustawien({**proces, **tech.ustawienia_filamentu(druk, material)})


# --- Próbki technologiczne ----------------------------------------------------

def wstaw_zestaw(dok, nazwa, lista, y):
    """Układa próbki w rzędzie i opisuje je we właściwościach; zwraca następne y."""
    x, glebokosc = 0.0, 0.0
    grupa = dok.addObject("App::DocumentObjectGroup", "Probki")
    grupa.Label = T(nazwa)
    for p in lista:
        b = p.bryla.BoundBox
        obj = dok.addObject("Part::Feature", "Probka")
        obj.Label = f"{p.identyfikator} – {p.opis}" if p.identyfikator else p.opis
        obj.Shape = p.bryla
        obj.Placement.Base = App.Vector(x - b.XMin, y - b.YMin, -b.ZMin)
        obj.addProperty("App::PropertyMap", "Parametry", "Próbka", "Parametry próbki.")
        obj.Parametry = {k: str(v) for k, v in p.parametry.items()}
        grupa.addObject(obj)
        x, glebokosc = x + b.XLength + 6, max(glebokosc, b.YLength)
    return y + glebokosc + 10


def zapisz_zestaw(katalog, nazwa, lista, material, druk):
    """3MF z próbkami i karta CSV; z ustawieniami, jeśli są profile Bambu Studio."""
    modele = [plik_3mf.ObiektDruku(eksport.czesc(p.identyfikator or p.opis, p.bryla, p.ustawienia)) for p in lista]
    podstawa = os.path.join(katalog, nazwa_pliku(nazwa))
    if lista[0].identyfikator:
        probki.zapisz_karte(podstawa + ".csv", lista, material, druk)
    profil = materialy.znajdz(material)
    proces = tech.ustawienia_procesu(druk, Projekt("prostokatny", {"szerokosc": 13.0}).przekroj, profil)
    try:
        if not lista[0].identyfikator:
            raise bambu.BrakProfili(T("Przyrządy drukuje się z innego, twardego materiału."))
        eksport.zapisz_projekt_bambu(podstawa + ".3mf", modele, druk, profil, proces)
        return T("{0}: projekt Bambu Studio z ustawieniami i karta CSV").format(T(nazwa))
    except bambu.BrakProfili:
        eksport.zapisz_3mf(podstawa + ".3mf", modele)
        return T("{0}: 3MF bez ustawień druku").format(T(nazwa))
