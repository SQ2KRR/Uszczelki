"""Zapis plików 3MF: zwykłego oraz projektu Bambu Studio.

Zwykły 3MF zawiera tylko kształt. Ustawienia druku niesie dopiero projekt:
`project_settings.config` (całość) i `model_settings.config` (obiekty
oraz obszary z własnymi ustawieniami). Format sprawdzono w kodzie Bambu
Studio 02.09.02 (plik bbs_3mf.cpp).
"""

import json
import zipfile
from dataclasses import dataclass, field
from xml.sax.saxutils import escape, quoteattr

from . import WERSJA

_TYPY = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
 <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
 <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
 <Default Extension="config" ContentType="text/plain"/>
</Types>
"""
_RELACJE = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
 <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>
"""


@dataclass
class Czesc:
    """Siatka z nazwą; dla obszaru modyfikującego także z ustawieniami."""
    nazwa: str
    wierzcholki: list
    trojkaty: list
    ustawienia: dict = field(default_factory=dict)


@dataclass
class ObiektDruku:
    czesc: Czesc
    x: float = 0.0
    y: float = 0.0
    obszary: list = field(default_factory=list)  # [Czesc]

    @property
    def nazwa(self):
        return self.czesc.nazwa


def zapisz(sciezka, obiekty, ustawienia_projektu=None, tytul="Uszczelki"):
    """Z ustawieniami powstaje projekt Bambu Studio, bez nich zwykły 3MF."""
    projekt = ustawienia_projektu is not None
    numery = _numeruj(obiekty, projekt)
    with zipfile.ZipFile(sciezka, "w", zipfile.ZIP_DEFLATED) as plik:
        plik.writestr("[Content_Types].xml", _TYPY)
        plik.writestr("_rels/.rels", _RELACJE)
        plik.writestr("3D/3dmodel.model", _model(obiekty, numery, projekt, tytul))
        if projekt:
            plik.writestr("Metadata/project_settings.config", json.dumps(ustawienia_projektu, ensure_ascii=False, indent=4))
            plik.writestr("Metadata/model_settings.config", _ustawienia_modelu(obiekty, numery))
    return sciezka


def _numeruj(obiekty, projekt):
    """[(numer obiektu nadrzędnego, [numery siatek])] – numery 3MF od 1."""
    wynik, nastepny = [], 1
    for obiekt in obiekty:
        ile = 1 + (len(obiekt.obszary) if projekt else 0)
        siatki = list(range(nastepny, nastepny + ile))
        wynik.append((siatki[-1] + 1, siatki))
        nastepny = siatki[-1] + 2
    return wynik


def _model(obiekty, numery, projekt, tytul):
    czesci = ['<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="pl-PL" '
              'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">\n',
              f' <metadata name="Title">{escape(tytul)}</metadata>\n',
              # Bambu Studio czyta ustawienia tylko z plików o tym oznaczeniu;
              # to nazwa formatu, a prawdziwego autora podaje opis poniżej.
              f' <metadata name="Application">{"BambuStudio-02.09.02.62" if projekt else "Uszczelki " + WERSJA}</metadata>\n',
              f' <metadata name="Description">Utworzono w dodatku Uszczelki {WERSJA} do FreeCAD</metadata>\n <resources>\n']
    for obiekt, (nadrzedny, siatki) in zip(obiekty, numery):
        for czesc, numer in zip([obiekt.czesc, *obiekt.obszary], siatki):
            czesci.append(_siatka(numer, czesc))
        skladniki = "".join(f'<component objectid="{n}"/>' for n in siatki)
        czesci.append(f'  <object id="{nadrzedny}" type="model" name={quoteattr(obiekt.nazwa)}><components>{skladniki}</components></object>\n')
    czesci.append(" </resources>\n <build>\n")
    for obiekt, (nadrzedny, _) in zip(obiekty, numery):
        czesci.append(f'  <item objectid="{nadrzedny}" transform="1 0 0 0 1 0 0 0 1 {obiekt.x:.4f} {obiekt.y:.4f} 0" printable="1"/>\n')
    czesci.append(" </build>\n</model>\n")
    return "".join(czesci)


def _siatka(numer, czesc):
    wierzcholki = "".join(f'<vertex x="{x:.5f}" y="{y:.5f}" z="{z:.5f}"/>' for x, y, z in czesc.wierzcholki)
    trojkaty = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in czesc.trojkaty)
    return (f'  <object id="{numer}" type="model" name={quoteattr(czesc.nazwa)}><mesh><vertices>{wierzcholki}</vertices>'
            f"<triangles>{trojkaty}</triangles></mesh></object>\n")


def _ustawienia_modelu(obiekty, numery):
    linie = ['<?xml version="1.0" encoding="UTF-8"?>', "<config>"]
    for obiekt, (nadrzedny, siatki) in zip(obiekty, numery):
        linie += [f'  <object id="{nadrzedny}">', _para("name", obiekt.nazwa, 4), _para("extruder", "1", 4)]
        linie += [_para(k, v, 4) for k, v in obiekt.czesc.ustawienia.items()]
        rodzaje = ["normal_part"] + ["modifier_part"] * len(obiekt.obszary)
        for czesc, numer, rodzaj in zip([obiekt.czesc, *obiekt.obszary], siatki, rodzaje):
            linie += [f'    <part id="{numer}" subtype="{rodzaj}">', _para("name", czesc.nazwa, 6),
                      _para("matrix", "1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1", 6)]
            if rodzaj == "modifier_part":
                linie += [_para(k, v, 6) for k, v in czesc.ustawienia.items()]
            linie.append("    </part>")
        linie.append("  </object>")
    linie += _plyta(numery) + ["</config>", ""]
    return "\n".join(linie)


def _plyta(numery):
    linie = ["  <plate>", _para("plater_id", "1", 4), _para("plater_name", "", 4), _para("locked", "false", 4),
             _para("filament_map_mode", "Manual", 4), _para("filament_maps", "1", 4)]
    for nadrzedny, _ in numery:
        linie += ["    <model_instance>", _para("object_id", str(nadrzedny), 6), _para("instance_id", "0", 6), "    </model_instance>"]
    return linie + ["  </plate>"]


def _para(klucz, wartosc, wciecie):
    return f"{' ' * wciecie}<metadata key={quoteattr(klucz)} value={quoteattr(str(wartosc))}/>"
