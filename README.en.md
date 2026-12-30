<!-- Ten plik tworzy SQ2KRR/standard/zbuduj.py. Zmieniaj dane w SQ2KRR/standard/projekty/Uszczelki.json. -->
<p align="center"><img src="grafiki/naglowek.webp" width="100%" alt="Uszczelki"></p>

# Uszczelki 2.1

[Polski](README.md) · **English** · [Русский](README.ru.md)

**3D-printable TPU and TPE seals, matched to your measurements.**

Enter your caliper readings and the add-on selects the seal, groove and print settings. It works offline.

| Version | Status | Requires | Licence |
|:---:|:---:|:---:|:---:|
| 2.1 | for testing | FreeCAD 1.1+ | [MIT](LICENSE) |

### [⬇ Download version 2.1](https://github.com/SQ2KRR/Uszczelki/raw/main/wydania/Uszczelki-2.1.zip)

<table>
<tr>
<td width="33%" align="center"><img src="dokumentacja/obrazy/wydruki/dwa-pierscienie-prezentacja.webp" alt="Test prints of lip-seal rings"><br><sub>Test prints of lip-seal rings</sub></td>
<td width="33%" align="center"><img src="dokumentacja/obrazy/panel.png" alt="Seal selection panel"><br><sub>Seal selection panel</sub></td>
<td width="33%" align="center"><img src="dokumentacja/obrazy/wycinek.png" alt="Seal in its groove, CAD model"><br><sub>Seal in its groove, CAD model</sub></td>
</tr>
</table>

## Features

- 26 cross-sections: O-rings, lip, hollow, edge profiles and more
- Flat gaskets, grommets, plugs, diaphragms and bellows
- Grooves, test samples and calculations of squeeze, groove fill and stretch
- Fitting to a face, edge, sketch, shaft or bore
- 3MF, STL and STEP export, with profiles for Bambu Studio, OrcaSlicer and PrusaSlicer

## Installation

**From the FreeCAD Addon Manager.** Remove any copy you installed by hand from the `Mod` folder. In the manager settings, under **Custom repositories**, add `https://github.com/SQ2KRR/Uszczelki` with the branch `main`. Then find the add-on in the list and install it.

**By hand from the package:**

1. Run `App.getUserAppDataDir()` in the FreeCAD Python console to find the data folder.
2. Remove the old `Mod/Uszczelki` folder if there is one, then extract the package into `Mod`.
3. Restart FreeCAD and select the **Uszczelki** workbench.

## First steps

1. Open a new document. In **Dobór z pomiarów** (select from measurements), choose what you are sealing and enter your caliper readings.
2. Press **Dobierz uszczelkę** (select seal) and read the notes at the bottom of the panel.
3. Press **Utwórz uszczelkę** (create seal), then save a print file in the **Eksport** section.
4. Dry the TPU and print one small ring first. See [printing with TPU (Polish)](dokumentacja/DRUK_TPU.md) for settings.

## Before you use it

- **A printed seal does not replace a factory-made one.** Do not use it for gas, LPG, high-pressure hydraulics, brakes, medical devices or anything else where a leak could endanger people.
- The first rings were printed in ordinary TPU 95A. They show stringing and blobs at the seam, and leak tightness has not been tested yet.

## Documentation

- [User guide (Polish)](dokumentacja/INSTRUKCJA.md)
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
