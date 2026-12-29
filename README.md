# Uszczelki 1.1

**Nowość 1.1:** Panel ustawień otwiera się w czytelnym rozmiarze po prawej stronie; nie zmienia położenia pozostałych paneli.

Dodatek do FreeCAD 1.1 i nowszych. Projektuje uszczelki z TPU i TPE do druku FDM: 25 przekrojów, uszczelki płaskie, przepusty, membrany i mieszki, razem z rowkami, obliczeniami, próbkami i ustawieniami druku. Działa bez internetu.

**Uszczelka z drukarki nie zastępuje fabrycznej.** Nie nadaje się do gazu, LPG, hydrauliki wysokociśnieniowej, hamulców, urządzeń medycznych ani innych zastosowań, w których przeciek zagraża ludziom.

**[Pobierz paczkę instalacyjną z GitHub Releases](https://github.com/SQ2KRR/Uszczelki/releases/tag/v1.1)**

## Instalacja

1. W konsoli Pythona FreeCAD wpisz `App.getUserAppDataDir()`, żeby poznać folder danych.
2. Usuń stary folder `Mod/Uszczelki`, jeśli istnieje, i rozpakuj paczkę do `Mod`.
3. Uruchom FreeCAD ponownie i wybierz środowisko **Uszczelki**.

[Instrukcja PDF do pobrania](https://github.com/SQ2KRR/Uszczelki/releases/latest).

## Gdzie co jest

| Plik lub folder | Zawartość |
|---|---|
| `dokumentacja/INSTRUKCJA.md` | instrukcja; w programie pod przyciskiem **?** |
| `dokumentacja/BIBLIOTEKA_PRZEKROJOW.md` | rysunki i parametry przekrojów |
| `dokumentacja/DOKUMENTACJA_TECHNICZNA.md` | budowa, model wywijania, wyniki krojenia, testy |
| `dokumentacja/API.md` | użycie z innych dodatków |
| `dokumentacja/ZRODLA.md`, `WZORY.md` | źródła i wzory |
| `przyklady/` | 10 projektów FreeCAD i 5 plików 3MF dla Bambu Lab X2D |
| `profile_druku/` | gotowe profile dla Bambu Studio, OrcaSlicera i PrusaSlicera |
| `STAN_PROJEKTU.md` | co działa, co sprawdzono, czego nie |
| `AGENTS.md` | zasady dla osób i programów rozwijających kod |

Licencja: [MIT](LICENSE).
