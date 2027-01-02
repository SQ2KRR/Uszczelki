<!-- Ten plik tworzy SQ2KRR/standard/zbuduj.py. Zmieniaj dane w SQ2KRR/standard/projekty/Uszczelki.json. -->
<p align="center"><img src="grafiki/naglowek.webp" width="100%" alt="Uszczelki"></p>

# Uszczelki (Seals and Gaskets) 4.0

[Polski](README.md) · **English** · [Deutsch](README.de.md) · [Français](README.fr.md) · [Русский](README.ru.md)

**3D-printable TPU seals and suction cups, matched to your measurements.**

Enter your caliper readings and the add-on selects the seal, groove and print settings. It works offline, in English, Polish and Russian.

| Version | Status | Requires | Licence |
|:---:|:---:|:---:|:---:|
| 4.0 | for testing | FreeCAD 1.1+ | [MIT](LICENSE) |

### [⬇ Download version 4.0](https://github.com/SQ2KRR/Uszczelki/raw/main/wydania/Uszczelki-4.0.zip)

<table>
<tr>
<td width="33%" align="center"><img src="dokumentacja/obrazy/wydruki/dwa-pierscienie-prezentacja.webp" alt="Test prints of lip-seal rings"><br><sub>Test prints of lip-seal rings</sub></td>
<td width="33%" align="center"><img src="dokumentacja/obrazy/panel.png" alt="Seal selection panel"><br><sub>Seal selection panel</sub></td>
<td width="33%" align="center"><img src="dokumentacja/obrazy/przyssawki.png" alt="Suction cups and the lever set, CAD model"><br><sub>Suction cups and the lever set, CAD model</sub></td>
</tr>
</table>

## Features

- Selection from measurements: O-rings, caps, covers, shafts, cables, sheet edges, tubes and suction cups
- 26 cross-sections, flat gaskets, grommets, tube caps, V-rings, diaphragms, bellows and plugs, including threaded ones that replace a cable gland
- Suction cups with a pull loop, a hose holder or a vacuum port; an E-ring or circlip secures them in a gripper plate
- Lever tensioning mechanism for suction cups with a stroke-adjusting knob, five handles and a 3, 4 or 5 mm pin made from a screw, rod or nail
- The panel tells you whether a print needs supports; grooves and calculations of squeeze, groove fill and stretch
- 3MF, STL and STEP export, with profiles for Bambu Studio, OrcaSlicer and PrusaSlicer
- Simple and advanced mode, a description of every setting, and model documentation: an assembly drawing with numbered parts, an exploded view and a section, saved as PDF or HTML

## Installation

**From the FreeCAD Addon Manager.** Remove any copy you installed by hand from the `Mod` folder. In the manager settings, under **Custom repositories**, add `https://github.com/SQ2KRR/Uszczelki` with the branch `main`. Then find the add-on in the list and install it.

**By hand from the package:**

1. Run `App.getUserAppDataDir()` in the FreeCAD Python console to find the data folder.
2. Remove the old `Mod/Uszczelki` folder if there is one, then extract the package into `Mod`.
3. Restart FreeCAD and select the **Uszczelki (Seals and Gaskets)** workbench.

## First steps

1. Open a new document. In **Simple** mode, choose what you are sealing and enter your caliper readings. The seal is selected automatically.
2. Pick your filament and read the notes at the bottom of the panel.
3. Press **Save for printing…**, or **Create the seal** if you want the solid in your model.
4. Dry the TPU and print one small ring first. See [printing with TPU (Polish)](dokumentacja/DRUK_TPU.md) for settings.

## Before you use it

- **A printed seal does not replace a factory-made one.** Do not use it for gas, LPG, high-pressure hydraulics, brakes, medical devices or anything else where a leak could endanger people.
- The first rings were printed in ordinary TPU 95A. They show stringing and blobs at the seam, and leak tightness has not been tested yet.
- Nobody has printed this add-on's suction cups, tube caps, plugs or V-rings yet. The holding force shown is calculated, not measured; never hang anything above people.

## Documentation

- [User guide (Polish)](dokumentacja/INSTRUKCJA.md)
- [Suction cups (Polish)](dokumentacja/PRZYSSAWKI.md)
- [Printing with TPU (Polish)](dokumentacja/DRUK_TPU.md)
- [Section library (Polish)](dokumentacja/BIBLIOTEKA_PRZEKROJOW.md)
- [Test status (Polish)](STAN_PROJEKTU.md)
- [Changelog (Polish)](CHANGELOG.md)
- [Detailed description (Polish)](dokumentacja/OPIS_SZCZEGOLOWY.md)
- [Report a problem](https://github.com/SQ2KRR/Uszczelki/issues)

## Licence

Project code and documentation: [MIT](LICENSE). Third-party libraries and materials keep their own licences.

---

<p align="center"><a href="https://github.com/SQ2KRR">All projects</a> · <a href="https://github.com/SQ2KRR/SQ2KRR/blob/main/KONSTYTUCJA.md">Project standard (Polish)</a></p>
