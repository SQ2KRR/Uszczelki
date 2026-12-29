# Stan projektu – Uszczelki 1.1

## Poprawka 1.1 (29.12.2026)

Panel ustawień otwiera się w czytelnym rozmiarze po prawej stronie; nie zmienia położenia pozostałych paneli. Test układu doków wykonano w Qt poza FreeCAD; pełna weryfikacja FreeCAD 1.1 pozostaje do wykonania. Silnik geometryczny bez zmian.

Stan na 2026-12-27.

- **Test** – sprawdza to test automatyczny.
- **Okno** – działanie sprawdzone w uruchomionym FreeCAD 1.1.3 i 26.3 (Linux, wirtualny ekran).
- **Próba** – wymaga wydruku albo pomiaru. Żadnej takiej próby jeszcze nie było.

| Funkcja | Test | Okno | Próba |
|---|---|---|---|
| 25 przekrojów, pierścienie i kontury | tak | tak | wymiary po druku |
| Uszczelki płaskie, otwory, linie wypukłe | tak | tak | docisk |
| Przepust, membrana, mieszek | tak | tak | montaż, trwałość fałd |
| Obiekty parametryczne, zapis i odczyt, wyrażenia | tak | tak | – |
| Dopasowanie do ściany, krawędzi, szkicu, wałka, otworu, rowka | tak | tak | – |
| Rowki, wycięcie bez niszczenia oryginału, gniazdo przepustu | tak | tak | luzy drukarki |
| Złożenie, porównanie, tuleje dystansowe | tak | tak | – |
| Zgniot, wypełnienie rowka, rozciągnięcie, masa | tak | tak | – |
| Siła docisku O-ringu (wzór Lindleya) | tak | tak | **tak** – rząd wielkości |
| Wywijanie: odkształcenia, naciąg, ryzyko pofalowania | tak | tak | **tak** – model geometryczny |
| Kontrola drukowalności | tak | tak | **tak** – progi to wytyczne dodatku |
| Biblioteka materiałów, własne profile | tak | tak | uzupełnienie brakujących danych |
| Struktury: szczelna, komorowa, wzmocniona, hybrydowa, miękka | tak | tak | **tak** – miękkość i szczelność |
| 3MF, STL, STEP | tak | tak | – |
| Projekt Bambu Studio dla X2D | tak | częściowo: wczytany i pokrojony silnikiem Bambu Studio 02.09.02, bez okna programu | pierwszy wydruk |
| Profile dla OrcaSlicera | budowa pliku | nie | import |
| Konfiguracja PrusaSlicera 2.7.2 | tak | wczytana i pokrojona z wiersza poleceń | – |
| Próbki, przyrządy, zapis wyników | tak | tak | **tak** |
| Karta PDF, SVG, TechDraw | tak | tak | – |
| Własne przekroje: szkic, DXF, SVG, biblioteka | tak | tak | – |
| API | tak | – | – |

## Wyniki testów

| Środowisko | Uruchomione | Wynik | Pominięte |
|---|---|---|---|
| FreeCAD 1.1.3 z oknem (Linux) | 147 | wszystkie poprawne | 1 |
| FreeCAD 26.3 z oknem (Linux) | 147 | wszystkie poprawne | 1 |
| FreeCAD 26.3 bez okna | 128 | wszystkie poprawne | 20 (panel, kod Bambu Studio) |
| Python bez FreeCAD, z kodem źródłowym Bambu Studio | 63 | wszystkie poprawne | 85 (bryły, dokumenty, panel) |

Test pominięty w dwóch pierwszych wierszach porównuje nazwy ustawień z kodem źródłowym Bambu Studio. Przeszedł w ostatnim wierszu.

## Czego nie sprawdzono

- Fizycznego wydruku, szczelności, siły, trwałości i odporności na temperaturę.
- Windows, Flatpaka i AppImage. Kod używa ścieżek podanych przez FreeCAD, ale nie był tam uruchomiony.
- Okna Bambu Studio i OrcaSlicera oraz wysłania zadania do drukarki.
- Bambu Handy. Nie wiadomo, czy zachowa ustawienia z projektu 3MF.

## Znane ograniczenia

- Program nie symuluje odkształcenia. Żółta strefa na rysunku pokazuje materiał do zgniecenia, a nie jego kształt po zgnieceniu.
- Uszczelka po konturze musi leżeć w jednej płaszczyźnie i mieć zaokrąglone naroża.
- Uszczelka powiązana ze ścianą traci ją, gdy FreeCAD przenumeruje ściany po dużej zmianie modelu. Trzeba wtedy wskazać ścianę jeszcze raz.
- Profile druku i projekt 3MF są przygotowane dla Bambu Lab X2D. Inna drukarka wymaga zwykłego 3MF i ręcznych ustawień.
- Czcionka i rozmieszczenie wymiarów na stronie TechDraw mogą wymagać poprawek ręcznych.

## Co dalej

1. Wydrukować kalibrację wymiarów i jeden zestaw warg, wpisać wyniki do profilu materiału.
2. Wydrukować pierścienie do wywijania i porównać z obliczonym naciągiem.
3. Na podstawie wyników poprawić progi kontroli drukowalności.
4. Sprawdzić dodatek w Windows i we Flatpaku.

## Odbiór publikacyjny 28.12.2026

Python bez FreeCAD: 62 testów zaliczonych, 86 pominiętych, bez błędów. W środowisku odbiorczym był FreeCAD 1.0, dlatego nie powtarzano testów CAD/GUI wymagających co najmniej 1.1. Kod działania nie został zmieniony.
