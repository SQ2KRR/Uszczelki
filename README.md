<!-- Ten plik tworzy SQ2KRR/standard/zbuduj.py. Zmieniaj dane w SQ2KRR/standard/projekty/Uszczelki.json. -->
<p align="center"><img src="grafiki/naglowek.webp" width="100%" alt="Uszczelki"></p>

# Uszczelki 2.1

**Polski** · [English](README.en.md) · [Русский](README.ru.md)

**Uszczelki z TPU i TPE do druku 3D, dobrane do Twoich pomiarów.**

Wpisujesz wymiary z suwmiarki, a dodatek dobiera uszczelkę, rowek i ustawienia druku. Działa bez internetu.

| Wersja | Stan | Wymagania | Licencja |
|:---:|:---:|:---:|:---:|
| 2.1 | do prób | FreeCAD 1.1+ | [MIT](LICENSE) |

### [⬇ Pobierz wersję 2.1](https://github.com/SQ2KRR/Uszczelki/raw/main/wydania/Uszczelki-2.1.zip)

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

**Z menedżera dodatków FreeCAD.** Usuń z katalogu `Mod` kopię zainstalowaną ręcznie. W ustawieniach menedżera, w tabeli **Custom repositories**, dodaj adres `https://github.com/SQ2KRR/Uszczelki` i gałąź `main`. Potem znajdź dodatek na liście i zainstaluj go.

**Ręcznie z paczki:**

1. W konsoli Pythona FreeCAD wpisz `App.getUserAppDataDir()`, żeby poznać folder danych.
2. Usuń stary folder `Mod/Uszczelki`, jeśli istnieje, i rozpakuj paczkę do `Mod`.
3. Uruchom FreeCAD ponownie i wybierz środowisko **Uszczelki**.

## Pierwsze kroki

1. Otwórz nowy dokument. W sekcji **Dobór z pomiarów** wybierz, co uszczelniasz, i wpisz wymiary z suwmiarki.
2. Naciśnij **Dobierz uszczelkę** i przeczytaj uwagi na dole panelu.
3. Naciśnij **Utwórz uszczelkę**, a w sekcji **Eksport** zapisz plik do druku.
4. Wysusz TPU i wydrukuj najpierw jeden mały pierścień. Ustawienia opisuje [druk z TPU](dokumentacja/DRUK_TPU.md).

## Zanim użyjesz

- **Uszczelka z drukarki nie zastępuje fabrycznej.** Nie nadaje się do gazu, LPG, hydrauliki wysokociśnieniowej, hamulców, urządzeń medycznych ani innych zastosowań, w których przeciek zagraża ludziom.
- Pierwsze pierścienie wydrukowano ze zwykłego TPU 95A. Mają nitki i zgrubienia przy szwie, a szczelności jeszcze nie sprawdzono.

## Dokumentacja

- [Instrukcja](dokumentacja/INSTRUKCJA.md)
- [Druk z TPU i rozwiązywanie problemów](dokumentacja/DRUK_TPU.md)
- [Biblioteka przekrojów](dokumentacja/BIBLIOTEKA_PRZEKROJOW.md)
- [Co sprawdzono](STAN_PROJEKTU.md)
- [Historia zmian](CHANGELOG.md)
- [Szczegółowy opis](dokumentacja/OPIS_SZCZEGOLOWY.md)
- [Zgłoś błąd](https://github.com/SQ2KRR/Uszczelki/issues)

## Licencja

Kod i dokumentacja projektu: [MIT](LICENSE). Biblioteki i materiały innych autorów zachowują własne licencje.

---

<p align="center"><a href="https://github.com/SQ2KRR">Wszystkie projekty</a> · <a href="https://github.com/SQ2KRR/SQ2KRR/blob/main/KONSTYTUCJA.md">Zasady projektów</a></p>
