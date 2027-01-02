<!-- Ten plik tworzy SQ2KRR/standard/zbuduj.py. Zmieniaj dane w SQ2KRR/standard/projekty/Uszczelki.json. -->
<p align="center"><img src="grafiki/naglowek.webp" width="100%" alt="Uszczelki"></p>

# Uszczelki (Dichtungen) 4.0

[Polski](README.md) · [English](README.en.md) · **Deutsch** · [Français](README.fr.md) · [Русский](README.ru.md)

**3D-druckbare Dichtungen und Saugnäpfe aus TPU, passend zu deinen Messwerten.**

Gib deine Messschieberwerte ein, und das Add-on wählt Dichtung, Nut und Druckeinstellungen. Es arbeitet offline, auf Englisch, Polnisch und Russisch.

| Version | Stand | Voraussetzungen | Lizenz |
|:---:|:---:|:---:|:---:|
| 4.0 | zum Testen | FreeCAD 1.1+ | [MIT](LICENSE) |

### [⬇ Herunterladen: Version 4.0](https://github.com/SQ2KRR/Uszczelki/raw/main/wydania/Uszczelki-4.0.zip)

<table>
<tr>
<td width="33%" align="center"><img src="dokumentacja/obrazy/wydruki/dwa-pierscienie-prezentacja.webp" alt="Probedrucke von Lippendichtringen"><br><sub>Probedrucke von Lippendichtringen</sub></td>
<td width="33%" align="center"><img src="dokumentacja/obrazy/panel.png" alt="Panel zur Auswahl der Dichtung"><br><sub>Panel zur Auswahl der Dichtung</sub></td>
<td width="33%" align="center"><img src="dokumentacja/obrazy/przyssawki.png" alt="Saugnäpfe und Hebelsatz, CAD-Modell"><br><sub>Saugnäpfe und Hebelsatz, CAD-Modell</sub></td>
</tr>
</table>

## Funktionen

- Auswahl nach Messung: O-Ringe, Kappen, Deckel, Wellen, Kabel, Blechkanten, Rohre und Saugnäpfe
- 26 Querschnitte, Flachdichtungen, Kabeltüllen, Rohrkappen, V-Ringe, Membranen, Faltenbälge und Stopfen, auch mit Gewinde als Ersatz für eine Kabelverschraubung
- Saugnäpfe mit Zugöse, Schlauchhalter oder Vakuumanschluss; in der Greiferplatte hält sie ein E-Ring oder Sicherungsring
- Hebelspannmechanik für Saugnäpfe mit Knopf zur Hubeinstellung, fünf Griffen und einem Stift von 3, 4 oder 5 mm aus Schraube, Stange oder Nagel
- Das Panel sagt, ob ein Druck Stützen braucht; Nuten sowie Berechnung von Verpressung, Nutfüllung und Dehnung
- Export als 3MF, STL und STEP, mit Profilen für Bambu Studio, OrcaSlicer und PrusaSlicer
- Einfacher und erweiterter Modus, eine Beschreibung zu jeder Einstellung und Modelldokumentation: Baugruppenzeichnung mit Teilenummern, Explosionsansicht und Schnitt, gespeichert als PDF oder HTML

## Installation

**Über den Addon-Manager von FreeCAD.** Entferne eine von Hand installierte Kopie aus dem Ordner `Mod`. Trage in den Einstellungen des Managers unter **Custom repositories** die Adresse `https://github.com/SQ2KRR/Uszczelki` und den Branch `main` ein. Suche dann das Add-on in der Liste und installiere es.

**Von Hand aus dem Paket:**

1. Führe `App.getUserAppDataDir()` in der Python-Konsole von FreeCAD aus, um den Datenordner zu finden.
2. Entferne den alten Ordner `Mod/Uszczelki`, falls vorhanden, und entpacke das Paket nach `Mod`.
3. Starte FreeCAD neu und wähle den Arbeitsbereich **Uszczelki (Seals and Gaskets)**.

## Erste Schritte

1. Öffne ein neues Dokument. Wähle im Modus **Simple**, was du abdichten willst, und gib deine Messwerte ein. Die Dichtung wird automatisch ausgewählt.
2. Wähle dein Filament und lies die Hinweise unten im Panel.
3. Klicke auf **Save for printing…** oder auf **Create the seal**, wenn du den Körper im Modell brauchst.
4. Trockne das TPU und drucke zuerst einen kleinen Ring. Einstellungen stehen unter [Drucken mit TPU (Polnisch)](dokumentacja/DRUK_TPU.md).

## Vor der Verwendung

- **Eine gedruckte Dichtung ersetzt keine werkseitig hergestellte.** Verwende sie nicht für Gas, LPG, Hochdruckhydraulik, Bremsen, Medizinprodukte und überall dort, wo ein Leck Menschen gefährden könnte.
- Die ersten Ringe wurden aus gewöhnlichem TPU 95A gedruckt. Sie zeigen Fäden und Verdickungen an der Naht, und ihre Dichtheit wurde noch nicht geprüft.
- Saugnäpfe, Rohrkappen, Stopfen und V-Ringe dieses Add-ons hat noch niemand gedruckt. Die angezeigte Haltekraft ist berechnet, nicht gemessen; hänge nichts über Menschen auf.
- Die Oberfläche dieser Version gibt es auf Englisch, Polnisch und Russisch. Eine deutsche Oberfläche ist geplant; bis dahin stehen hier die englischen Bezeichnungen der Schaltflächen.

## Dokumentation

- [Benutzerhandbuch (Polnisch)](dokumentacja/INSTRUKCJA.md)
- [Saugnäpfe (Polnisch)](dokumentacja/PRZYSSAWKI.md)
- [Drucken mit TPU (Polnisch)](dokumentacja/DRUK_TPU.md)
- [Bibliothek der Querschnitte (Polnisch)](dokumentacja/BIBLIOTEKA_PRZEKROJOW.md)
- [Prüfstand (Polnisch)](STAN_PROJEKTU.md)
- [Änderungsverlauf (Polnisch)](CHANGELOG.md)
- [Ausführliche Beschreibung (Polnisch)](dokumentacja/OPIS_SZCZEGOLOWY.md)
- [Fehler melden](https://github.com/SQ2KRR/Uszczelki/issues)

## Lizenz

Code und Dokumentation des Projekts: [MIT](LICENSE). Bibliotheken und Materialien anderer Urheber behalten ihre eigenen Lizenzen.

---

<p align="center"><a href="https://github.com/SQ2KRR">Alle Projekte</a> · <a href="https://github.com/SQ2KRR/SQ2KRR/blob/main/KONSTYTUCJA.md">Projektstandard (Polnisch)</a></p>
