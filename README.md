<!-- Ten plik tworzy SQ2KRR/standard/zbuduj.py. Zmieniaj dane w SQ2KRR/standard/projekty/Uszczelki.json. -->
<p align="center"><img src="grafiki/naglowek.webp" width="100%" alt="Uszczelki"></p>

# Uszczelki 2.0

**Polski** · [English](README.en.md) · [Русский](README.ru.md)

**Uszczelki z TPU i TPE do druku 3D, dobrane do Twoich pomiarów.**

Wpisujesz wymiary z suwmiarki, a dodatek dobiera uszczelkę, rowek i ustawienia druku. Działa bez internetu.

| Wersja | Stan | Wymagania | Licencja |
|:---:|:---:|:---:|:---:|
| 2.0 | do prób | FreeCAD 1.1+ | [MIT](LICENSE) |

### [⬇ Pobierz wersję 2.0](https://github.com/SQ2KRR/Uszczelki/releases)

<table>
<tr>
<td width="33%" align="center"><img src="dokumentacja/obrazy/wydruki/dwa-pierscienie-prezentacja.webp" alt="Próbne wydruki pierścieni wargowych"><br><sub>Próbne wydruki pierścieni wargowych</sub></td>
<td width="33%" align="center"><img src="dokumentacja/obrazy/panel.png" alt="Panel doboru uszczelki"><br><sub>Panel doboru uszczelki</sub></td>
<td width="33%" align="center"><img src="dokumentacja/obrazy/wycinek.png" alt="Uszczelka w rowku, model CAD"><br><sub>Uszczelka w rowku, model CAD</sub></td>
</tr>
</table>

## Możliwości

- 26 przekrojów: O-ringi, profile wargowe, komorowe, krawędziowe i inne
- Uszczelki płaskie, przepusty, zaślepki, membrany i mieszki
- Rowki, próbki i obliczenia zgniotu, wypełnienia oraz rozciągnięcia
- Dopasowanie do ściany, krawędzi, szkicu, wałka lub otworu
- Eksport 3MF, STL i STEP oraz profile dla Bambu Studio, OrcaSlicera i PrusaSlicera

## Instalacja

1. W konsoli Pythona FreeCAD wpisz `App.getUserAppDataDir()`, żeby poznać folder danych.
2. Usuń stary folder `Mod/Uszczelki`, jeśli istnieje, i rozpakuj paczkę do `Mod`.
3. Uruchom FreeCAD ponownie i wybierz środowisko **Uszczelki**.

## Zanim użyjesz

- **Uszczelka z drukarki nie zastępuje fabrycznej.** Nie nadaje się do gazu, LPG, hydrauliki wysokociśnieniowej, hamulców, urządzeń medycznych ani innych zastosowań, w których przeciek zagraża ludziom.
- Pierwsze pierścienie wydrukowano. Próby szczelności jeszcze nie było.

## Dokumentacja

- [Instrukcja](dokumentacja/INSTRUKCJA.md)
- [Biblioteka przekrojów](dokumentacja/BIBLIOTEKA_PRZEKROJOW.md)
- [Co sprawdzono](STAN_PROJEKTU.md)
- [Historia zmian](CHANGELOG.md)
- [Szczegółowy opis](dokumentacja/OPIS_SZCZEGOLOWY.md)
- [Zgłoś błąd](https://github.com/SQ2KRR/Uszczelki/issues)

## Licencja

Kod i dokumentacja projektu: [MIT](LICENSE). Biblioteki i materiały innych autorów zachowują własne licencje.

---

<p align="center"><a href="https://github.com/SQ2KRR">Wszystkie projekty</a> · <a href="https://github.com/SQ2KRR/SQ2KRR/blob/main/KONSTYTUCJA.md">Zasady projektów</a></p>
