"""Karta techniczna uszczelki: SVG, PDF i strona TechDraw."""

import glob
import os
from dataclasses import dataclass, field
from datetime import date
from xml.sax.saxutils import escape

import FreeCAD as App

from . import WERSJA, bryly_przyssawek, obiekty, plaskie, przyssawki, rysunek, specjalne, wydruk
from . import obliczenia as obl
from .eksport import opis_masy
from .jezyk import T, przecinek
from .kontur import BladGeometrii
from .materialy import POLA, znajdz
from .projekt import DO_DRUKU, DO_WYWINIECIA
from .wywijanie import WZORY_WYWIJANIA

ZASTRZEZENIE = ("Uszczelka drukowana z TPU nie zastępuje fabrycznego uszczelnienia technicznego. Szczelność, odporność i trwałość trzeba "
                "potwierdzić próbą. Nie stosować do gazu, LPG, hydrauliki wysokociśnieniowej, hamulców, urządzeń medycznych ani innych "
                "zastosowań krytycznych.")


@dataclass
class Karta:
    """Treść dokumentu niezależna od formatu zapisu."""
    tytul: str
    rysunki: list = field(default_factory=list)     # [(podpis, svg)]
    wyniki: list = field(default_factory=list)      # [(nazwa, wartość)]
    material: list = field(default_factory=list)
    ustawienia: list = field(default_factory=list)  # [(nazwa, wartość)]
    uwagi: list = field(default_factory=list)
    wzory: list = field(default_factory=list)       # [(nazwa, wzór, źródło, zakres)]


def karta(obj):
    rodzina = obiekty.rodzina(obj)
    if rodzina == "profilowa":
        return _karta_profilowej(obj)
    if rodzina in ("płaska", "specjalna"):
        return _karta_prosta(obj, rodzina)
    raise BladGeometrii(T("Zaznacz uszczelkę utworzoną w tym dodatku."))


def dokument_modelu(obj):
    """Karta uszczelki w układzie wspólnym dla dodatków SQ2KRR: widoki z modelu, rysunki, wymiary, druk i ograniczenia."""
    from . import dokumentacja_wspolna as wspolna, zalezne
    k = karta(obj)
    # Mechanizm przyssawki to osobne, sztywne części: razem z nią dają rysunek złożeniowy i widok rozstrzelony.
    czesci = wspolna.czesci_z_obiektow([obj, *zalezne.czesci_dzwigni(obj)], tylko_widoczne=False)
    czesci[0].material = obj.Material
    return wspolna.Dokument(
        tytul=k.tytul, podtytul=T("Uszczelki {0}").format(WERSJA), czesci=czesci,
        rysunki=[(podpis, wspolna.obraz_svg(svg)) for podpis, svg in k.rysunki], parametry=k.wyniki, druk=k.material + k.ustawienia,
        tabele=[(T("Wzory i źródła"), (T("Wielkość"), T("Wzór"), T("Źródło"), T("Zakres stosowania")), k.wzory)],
        uwagi=[*k.uwagi, T(ZASTRZEZENIE)])


def _karta_profilowej(obj):
    p = obiekty.projekt_obiektu(obj)
    k = Karta(obj.Label, wyniki=_pary(obj.Wyniki), uwagi=list(obj.Uwagi))
    k.rysunki = [(T("Przekrój uszczelki"), rysunek.przekroj(p.przekroj, bezstykowy=p.bezstykowy))]
    if p.zabudowa.rodzaj != obl.SWOBODNA:
        k.rysunki.append((T("Rowek i złożenie"), rysunek.zabudowa(p)))
    k.rysunki.append((T("Położenie podczas druku"), rysunek.druk(p, DO_DRUKU)))
    if obj.Postac == DO_WYWINIECIA and p.wywiniecie:
        k.rysunki[-1] = (T("Przed i po wywinięciu"), rysunek.wywijanie(p))
    k.material = opis_materialu(p.material)
    k.ustawienia = [(n, w) for n, w, _ in wydruk.lista_ustawien(obj)]
    klucze = {w[0] for w in p.wyniki() if w[0]} | {"objetosc", "masa"} | ({"skurcz"} if p.w.skurcz_xy or p.w.skurcz_z else set())
    k.wzory = [(T(w.nazwa), T(w.wzor), f"{T(w.zrodlo)} [{T(w.rodzaj)}]", T(w.zakres)) for klucz, w in obl.WZORY.items() if klucz in klucze]
    if obj.Postac == DO_WYWINIECIA:
        k.wzory += [(T(n), T(w), T(z), T("Model geometryczny, przekrój do 25% promienia pierścienia.")) for n, w, z in WZORY_WYWIJANIA]
    return k


def _karta_prosta(obj, rodzina):
    k = Karta(obj.Label, wyniki=_pary(obj.Wyniki), uwagi=list(obj.Uwagi), material=opis_materialu(znajdz(obj.Material)))
    parametry = plaskie.PARAMETRY if rodzina == "płaska" else specjalne.RODZAJE[obj.Kod].parametry
    k.wyniki = _opis_parametrow(obj, parametry) + k.wyniki
    if rodzina == "specjalna":
        k.rysunki = [(T("Przekrój"), przekroj_specjalnej(obj.Kod, obiekty.wartosci_specjalnej(obj)))]
    else:
        k.rysunki = [(T("Widok z góry"), obrys_z_gory(obj.Shape, otwory=obiekty.otwory_zrodla(obj)))]
    k.wzory = [(T(w.nazwa), T(w.wzor), T(w.zrodlo), T(w.zakres)) for w in (obl.WZORY["masa"],)]
    return k


def _opis_parametrow(obj, parametry):
    wynik = []
    for p in parametry:
        wartosc = obiekty.odczytaj(obj, [p])[p.nazwa]
        if wartosc in ("", 0, 0.0, False) or p.zaawansowany:
            continue
        tekst = obiekty.liczba(wartosc) if isinstance(wartosc, (int, float)) and not isinstance(wartosc, bool) else T(str(wartosc))
        jednostka = p.jednostka if p.jednostka in ("mm", "°", "%", "szt.") else ""
        wynik.append((T(p.etykieta), f"{tekst} {T(jednostka)}".strip()))
    return wynik


def obrys_z_gory(bryla, kolory=rysunek.JASNY, otwory=()):
    """Rzut krawędzi poziomych w układzie uszczelki, z numerami otworów z modelu."""
    # Uszczelka na skośnej ścianie nie ma krawędzi poziomych w układzie dokumentu.
    bryla = bryla.copy()
    bryla.Placement = App.Placement()
    r = rysunek.Plotno(460, 300, kolory, (20, 20, 20, 30))
    b = bryla.BoundBox
    for krawedz in bryla.Edges:
        if krawedz.BoundBox.ZLength < 1e-4:
            punkty = [(p.x, p.y) for p in krawedz.discretize(Number=2 if "Line" in krawedz.Curve.TypeId else 60)]
            for p, q in zip(punkty, punkty[1:]):
                r.odcinek(p, q, kolory["linia"], 1.0)
    for nr, (x, y, _) in enumerate(otwory, 1):
        r.napis((x, y), str(nr), kolory["akcent"])
    r.podpis(T("Gabaryt {0} × {1} × {2} mm").format(obiekty.liczba(b.XLength, 1), obiekty.liczba(b.YLength, 1), obiekty.liczba(b.ZLength, 1)))
    return r.svg()


def przekroj_specjalnej(kod, w, kolory=rysunek.JASNY):
    """Uszczelnienie rozcięte w płaszczyźnie osi. Bryłę, a nie sam profil, bo ucho
    i uchwyt przyssawki nie są obrotowe i na profilu by ich nie było."""
    if specjalne.RODZAJE[kod].rysunek:
        return specjalne.RODZAJE[kod].rysunek(w, kolory)
    r = rysunek.Plotno(460, 300, kolory, (24, 20, 56, 48))
    bryla = specjalne.zbuduj(specjalne.RODZAJE[kod], w)
    podpis = T("Przekrój przez oś")
    if kod == "przyssawka" and w.zakonczenie == przyssawki.DZWIGNIA:
        for ksztalt in _mechanizm_z_dwoch_stron(w):
            r.ksztalt(ksztalt, kolory["czesc"], kolory["linia_czesci"], 1.2)
        podpis = T("Szare części napinają przyssawkę; wydrukuj je ze sztywnego materiału")
    if kod == "przyssawka" and przyssawki.pierscien(w):
        for ksztalt in _plytka_i_pierscien(w):
            r.ksztalt([ksztalt, [(-x, z) for x, z in ksztalt]], kolory["czesc"], kolory["linia_czesci"], 1.2)
        podpis = T("Szara płytka i pierścień pokazują, jak ją zamocować")
    r.ksztalt(_ciecie(bryla), kolory["material"], kolory["linia"], 1.6)
    r.odcinek((bryla.BoundBox.XMin - 4, 0), (bryla.BoundBox.XMax + 4, 0), kolory["linia_czesci"], 2.5)
    b = bryla.BoundBox
    r.wymiar(rysunek.Wymiar((b.XMax, b.ZMin), (b.XMax, b.ZMax), "", "pionowy", 1), obiekty.liczba(b.ZLength, 1))
    if kod == "przyssawka":
        polowa = w.srednica_przyssawki / 2
        r.wymiar(rysunek.Wymiar((-polowa, 0), (polowa, 0), "", "poziomy", -1), f"D {obiekty.liczba(w.srednica_przyssawki, 1)}")
    r.podpis(podpis)
    return r.svg()


def _mechanizm_z_dwoch_stron(w):
    """Z boku widać, jak wszystko się łączy, a kształt rączki dopiero z przodu, więc obok stoi drugi rzut."""
    raczka = bryly_przyssawek.czesc_dzwigni(bryly_przyssawek.DZWIGNIA, w, z_moletem=False)
    reszta = [bryly_przyssawek.czesc_dzwigni(nazwa, w) for nazwa in bryly_przyssawek.potrzebne_czesci(w)
              if nazwa not in (bryly_przyssawek.DZWIGNIA, bryly_przyssawek.SWORZEN)]
    m = przyssawki.mechanizm(w)
    srodek_plyty = -m.pod_raczka - (w.srednica_sworznia + 1) / 2
    obok = min(-w.srednica_przyssawki / 2, *(b.BoundBox.XMin for b in reszta)) - 8 - raczka.BoundBox.YMax
    z_przodu = [[(p.y + obok, p.z) for p in d.discretize(Deflection=0.05)] for d in raczka.slice(App.Vector(1, 0, 0), srodek_plyty)]
    # Cięgno na końcu, bo zasłania podłużnym otworem policzek dźwigni.
    return [_ciecie(raczka), _ciecie(raczka, m.szerokosc / 2 - 1), z_przodu, *(_ciecie(b) for b in reversed(reszta))]


def _plytka_i_pierscien(w):
    """Prawe połowy obu części; pierścień leży na płytce."""
    p = przyssawki.pierscien(w)
    dol = przyssawki.oparcie_plytki(w)
    gora = dol + w.grubosc_plytki

    def prostokat(od, do, z0, z1):
        return [(od, z0), (do, z0), (do, z1), (od, z1)]
    return (prostokat(przyssawki.otwor_w_plytce(w) / 2, w.srednica_przyssawki / 2, dol, gora),
            prostokat(p.rowek / 2, p.wolne / 2, gora + przyssawki.LUZ_PLYTKI, gora + przyssawki.LUZ_PLYTKI + p.grubosc))


def _ciecie(bryla, y=0.0):
    return [[(p.x, p.z) for p in drut.discretize(Deflection=0.05)] for drut in bryla.slice(App.Vector(0, 1, 0), y)]


def _pary(teksty):
    return [tuple(t.split(": ", 1)) for t in teksty if ": " in t]


def opis_materialu(material):
    if not material:
        return [(T("Materiał"), T("nieznany – wybierz profil z biblioteki"))]
    wynik = []
    for klucz, etykieta, jednostka, _ in POLA:
        wartosc = material.get(klucz)
        if wartosc in (None, ""):
            continue
        tekst = obiekty.liczba(wartosc, 3) if isinstance(wartosc, (int, float)) else T(str(wartosc))
        if klucz == "dysze":
            tekst = przecinek(tekst.replace(";", "; "))
        wynik.append((T(etykieta), f"{tekst} {T(jednostka)}".strip()))
    return wynik


# --- HTML i PDF ------------------------------------------------------------------

def _tabela(naglowki, wiersze):
    glowa = "".join(f'<th align="left" style="padding:3px 8px">{escape(n)}</th>' for n in naglowki)
    tresc = "".join("<tr>" + "".join(f'<td style="padding:2px 8px">{escape(str(k))}</td>' for k in w) + "</tr>" for w in wiersze)
    return f'<table width="100%" cellspacing="0" border="1" style="border-collapse:collapse;border-color:#D3D8DE"><tr>{glowa}</tr>{tresc}</table>'


def _tytul(tekst):
    return f"<h2>{escape(tekst)}</h2>"


def tresc_html(k):
    """Część opisowa dokumentu, bez rysunków."""
    czesci = [_tytul(T("Wymiary i obliczenia")), _tabela((T("Wielkość"), T("Wartość")), k.wyniki)]
    if k.uwagi:
        czesci += [_tytul(T("Uwagi")), *(f"<p>{escape(u)}</p>" for u in k.uwagi)]
    if k.ustawienia:
        czesci += [_tytul(T("Ustawienia druku")), _tabela((T("Ustawienie"), T("Wartość")), k.ustawienia)]
    czesci += [_tytul(T("Materiał")), _tabela((T("Cecha"), T("Wartość")), k.material)]
    if k.wzory:
        czesci += [_tytul(T("Wzory i źródła")), _tabela((T("Wielkość"), T("Wzór"), T("Źródło"), T("Zakres stosowania")), k.wzory)]
    return "".join(czesci) + f"{_tytul(T('Ograniczenia'))}<p>{escape(T(ZASTRZEZENIE))}</p>"


def zapisz_svg(sciezka, k):
    """Wszystkie rysunki karty jeden pod drugim w jednym pliku."""
    wysokosc = 330 * len(k.rysunki)
    czesci = [f'<svg xmlns="http://www.w3.org/2000/svg" width="460" height="{wysokosc}" viewBox="0 0 460 {wysokosc}">',
              f'<rect width="460" height="{wysokosc}" fill="#FFFFFF"/>']
    for i, (podpis, svg) in enumerate(k.rysunki):
        srodek = svg[svg.index(">") + 1:svg.rindex("</svg>")]
        czesci.append(f'<text x="12" y="{330 * i + 20}" font-family="{rysunek.PISMO}" font-size="13" font-weight="600">{escape(podpis)}</text>'
                      f'<g transform="translate(0,{330 * i + 28})">{srodek}</g>')
    with open(sciezka, "w", encoding="utf-8") as plik:
        plik.write("".join(czesci) + "</svg>")
    return sciezka


def zapisz_pdf(sciezka, k):
    from PySide import QtCore, QtGui
    pisarz = QtGui.QPdfWriter(sciezka)
    pisarz.setPageSize(QtGui.QPageSize(QtGui.QPageSize.PageSizeId.A4))
    pisarz.setResolution(300)
    pisarz.setTitle(k.tytul)
    pisarz.setPageMargins(QtCore.QMarginsF(15, 15, 15, 15), QtGui.QPageLayout.Unit.Millimeter)
    malarz = QtGui.QPainter(pisarz)
    try:
        # Jednostką rysowania jest 1/96 cala, taka sama jak w HTML i SVG.
        malarz.scale(300 / 96, 300 / 96)
        obszar = pisarz.pageLayout().paintRectPixels(96)
        szer, wys = float(obszar.width()), float(obszar.height())
        _strona_rysunkow(malarz, k, szer)
        _strony_opisu(malarz, pisarz, k, szer, wys)
    finally:
        malarz.end()
    return sciezka


def _strona_rysunkow(malarz, k, szer):
    from PySide import QtCore, QtGui, QtSvg
    opis = T("Karta techniczna, {0}. Uszczelki {1} dla FreeCAD.").format(date.today().isoformat(), WERSJA)
    _dokument(f"<h1>{escape(k.tytul)}</h1><p>{opis}</p>",
              szer).drawContents(malarz)
    ramka = szer / 2 - 6 if len(k.rysunki) > 1 else szer * 0.8
    pismo = QtGui.QFont("IBM Plex Sans")
    pismo.setPixelSize(12)
    malarz.setFont(pismo)
    for i, (podpis, svg) in enumerate(k.rysunki):
        x, y = (i % 2) * (ramka + 12), 100 + (i // 2) * (ramka * 0.652 + 40)
        malarz.drawText(QtCore.QPointF(x, y), podpis)
        QtSvg.QSvgRenderer(QtCore.QByteArray(svg.encode("utf-8"))).render(malarz, QtCore.QRectF(x, y + 8, ramka, ramka * 0.652))


def _strony_opisu(malarz, pisarz, k, szer, wys):
    from PySide import QtCore
    dokument = _dokument(tresc_html(k), szer)
    dokument.setPageSize(QtCore.QSizeF(szer, wys))
    for strona in range(dokument.pageCount()):
        pisarz.newPage()
        malarz.save()
        malarz.translate(0, -strona * wys)
        dokument.drawContents(malarz, QtCore.QRectF(0, strona * wys, szer, wys))
        malarz.restore()


def _dokument(html, szer):
    from PySide import QtGui
    dokument = QtGui.QTextDocument()
    dokument.setDefaultFont(QtGui.QFont("IBM Plex Sans", 8))
    dokument.setDefaultStyleSheet("h1{font-size:16pt} h2{font-size:11pt;margin-top:12px} td,th{font-size:8pt} p{margin:3px 0}")
    # Bez tego dokument liczy punkty dla ekranu i tekst w PDF ma zły rozmiar.
    dokument.documentLayout().setPaintDevice(QtGui.QImage(1, 1, QtGui.QImage.Format.Format_RGB32))
    dokument.setDocumentMargin(0)
    dokument.setHtml(html)
    dokument.setTextWidth(szer)
    return dokument


# --- TechDraw -----------------------------------------------------------------------

def strona_techdraw(obj, szablon=None):
    """Strona z rzutem, przekrojem osiowym i zwymiarowanym profilem."""
    dokument, bb = obj.Document, obj.Shape.BoundBox
    szablon = szablon or _szablon()
    strona = dokument.addObject("TechDraw::DrawPage", "RysunekUszczelki")
    strona.Label = T("Rysunek – {0}").format(obj.Label)
    ramka = dokument.addObject("TechDraw::DrawSVGTemplate", "Szablon")
    ramka.Template = szablon
    strona.Template = ramka
    skala = _skala(max(bb.XLength, bb.YLength), 90)
    widok = _rzut(dokument, strona, obj, skala, (80, 125))
    przekroj = dokument.addObject("TechDraw::DrawViewSection", "PrzekrojOsiowy")
    strona.addView(przekroj)
    przekroj.Source, przekroj.BaseView = [obj], widok
    przekroj.SectionNormal, przekroj.SectionOrigin = App.Vector(0, -1, 0), bb.Center
    przekroj.Direction, przekroj.SectionSymbol = App.Vector(0, -1, 0), "A"
    przekroj.ScaleType, przekroj.Scale = "Custom", skala
    przekroj.X, przekroj.Y = 80, 45
    _symbole(dokument, strona, karta(obj))
    dokument.recompute()
    return strona


def _rzut(dokument, strona, obj, skala, polozenie):
    widok = dokument.addObject("TechDraw::DrawViewPart", "RzutZGory")
    strona.addView(widok)
    widok.Source, widok.Direction = [obj], App.Vector(0, 0, 1)
    widok.XDirection = App.Vector(1, 0, 0)
    widok.ScaleType, widok.Scale = "Custom", skala
    widok.X, widok.Y = polozenie
    dokument.recompute()
    return widok


def _symbole(dokument, strona, k):
    for i, (podpis, svg) in enumerate(k.rysunki[:2]):
        symbol = dokument.addObject("TechDraw::DrawViewSymbol", "RysunekProfilu")
        symbol.Label = podpis
        symbol.Symbol = svg
        symbol.ScaleType, symbol.Scale = "Custom", 0.75
        strona.addView(symbol)
        symbol.X, symbol.Y = 215, 150 - 75 * i


def _skala(wymiar, miejsce):
    """Największa skala z szeregu ISO 5455, która mieści wymiar w miejscu."""
    for skala in (10, 5, 2, 1, 0.5, 0.2, 0.1, 0.05, 0.02):
        if wymiar * skala <= miejsce:
            return skala
    return 0.01


def _szablon():
    katalog = os.path.join(App.getResourceDir(), "Mod", "TechDraw", "Templates")
    znalezione = sorted(glob.glob(os.path.join(katalog, "**", "*A4*andscape*.svg"), recursive=True))
    czyste = [s for s in znalezione if "blank" in s.lower()] or znalezione
    if not czyste:
        raise BladGeometrii(T("Nie znaleziono szablonu A4 środowiska TechDraw."))
    return czyste[0]


def opis_masy_obiektu(obj):
    return opis_masy(obj.Shape, znajdz(obj.Material), obj.Struktura)
