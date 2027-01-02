<!-- Ten plik tworzy SQ2KRR/standard/zbuduj.py. Zmieniaj dane w SQ2KRR/standard/projekty/Uszczelki.json. -->
<p align="center"><img src="grafiki/naglowek.webp" width="100%" alt="Uszczelki"></p>

# Uszczelki (Seals and Gaskets) 4.0

**Polski** · [English](README.en.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Русский](README.ru.md)

**Uszczelki i przyssawki z TPU do druku 3D, dobrane do Twoich pomiarów.**

Wpisujesz wymiary z suwmiarki, a dodatek dobiera uszczelkę, rowek i ustawienia druku. Działa bez internetu, po polsku, angielsku i rosyjsku.

| Wersja | Stan | Wymagania | Licencja |
|:---:|:---:|:---:|:---:|
| 4.0 | do prób | FreeCAD 1.1+ | [MIT](LICENSE) |

### [⬇ Pobierz wersję 4.0](https://github.com/SQ2KRR/Uszczelki/raw/main/wydania/Uszczelki-4.0.zip)

<table>
<tr>
<td width="33%" align="center"><img src="dokumentacja/obrazy/wydruki/dwa-pierscienie-prezentacja.webp" alt="Próbne wydruki pierścieni wargowych"><br><sub>Próbne wydruki pierścieni wargowych</sub></td>
<td width="33%" align="center"><img src="dokumentacja/obrazy/panel.png" alt="Panel doboru uszczelki"><br><sub>Panel doboru uszczelki</sub></td>
<td width="33%" align="center"><img src="dokumentacja/obrazy/przyssawki.png" alt="Przyssawki i zestaw z dźwignią, model CAD"><br><sub>Przyssawki i zestaw z dźwignią, model CAD</sub></td>
</tr>
</table>

## Możliwości

- Dobór z pomiarów: O-ringi, czapki, pokrywy, wałki, przewody, krawędzie blachy, rurki i przyssawki
- 26 przekrojów, uszczelki płaskie, przepusty, zaślepki, kapturki, V-ringi, membrany, mieszki i korki, także z gwintem w miejsce dławika
- Przyssawki z uchem, uchwytem na wężyk lub przyłączem podciśnienia; do chwytaka mocujesz je pierścieniem E albo segerem
- Mechanizm napinający przyssawkę z pokrętłem do regulacji skoku; pięć rączek i oś ze śruby, pręta albo gwoździa 3, 4 lub 5 mm
- Panel mówi, czy wydruk obejdzie się bez podpór; rowki i obliczenia zgniotu, wypełnienia oraz rozciągnięcia
- Eksport 3MF, STL i STEP oraz profile dla Bambu Studio, OrcaSlicera i PrusaSlicera
- Tryb prosty i zaawansowany, opis każdego ustawienia oraz dokumentacja modelu: rysunek złożeniowy z numerami części, widok rozstrzelony i przekrój, do PDF albo HTML

## Instalacja

**Z menedżera dodatków FreeCAD.** Usuń z katalogu `Mod` kopię zainstalowaną ręcznie. W ustawieniach menedżera, w tabeli **Custom repositories**, dodaj adres `https://github.com/SQ2KRR/Uszczelki` i gałąź `main`. Potem znajdź dodatek na liście i zainstaluj go.

**Ręcznie z paczki:**

1. W konsoli Pythona FreeCAD wpisz `App.getUserAppDataDir()`, żeby poznać folder danych.
2. Usuń stary folder `Mod/Uszczelki`, jeśli istnieje, i rozpakuj paczkę do `Mod`.
3. Uruchom FreeCAD ponownie i wybierz środowisko **Uszczelki**.

## Pierwsze kroki

1. Otwórz nowy dokument. W trybie **Prosty** wybierz, co uszczelniasz, i wpisz wymiary z suwmiarki. Uszczelka dobierze się sama.
2. Wybierz filament i przeczytaj uwagi na dole panelu.
3. Naciśnij **Zapisz do druku…**, a jeśli chcesz mieć bryłę w modelu, **Utwórz uszczelkę**.
4. Wysusz TPU i wydrukuj najpierw jeden mały pierścień. Ustawienia opisuje [druk z TPU](dokumentacja/DRUK_TPU.md).

## Zanim użyjesz

- **Uszczelka z drukarki nie zastępuje fabrycznej.** Nie nadaje się do gazu, LPG, hydrauliki wysokociśnieniowej, hamulców, urządzeń medycznych ani innych zastosowań, w których przeciek zagraża ludziom.
- Pierwsze pierścienie wydrukowano ze zwykłego TPU 95A. Mają nitki i zgrubienia przy szwie, a szczelności jeszcze nie sprawdzono.
- Przyssawek, kapturków, korków i V-ringów z tego dodatku jeszcze nikt nie wydrukował. Siła przyssawki w programie to obliczenie, a nie pomiar; nie wieszaj na niej niczego nad ludźmi.

## Dokumentacja

- [Instrukcja](dokumentacja/INSTRUKCJA.md)
- [Przyssawki](dokumentacja/PRZYSSAWKI.md)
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
