# Stan projektu – Uszczelki 3.0

Stan na 2026-12-30.

- **Test** – sprawdza to test automatyczny.
- **Okno** – działanie sprawdzone w uruchomionym FreeCAD 1.1.3 i 26.3 (Linux, wirtualny ekran).
- **Próba** – wymaga wydruku albo pomiaru. Dotąd wydrukowano tylko pierścienie wargowe, a ich szczelności nie zmierzono.

| Funkcja | Test | Okno | Próba |
|---|---|---|---|
| Dobór z pomiarów (10 przypadków) | tak | tak | pasowanie |
| Panel: Prosty i Zaawansowany, szukanie, podpowiedzi, wygląd, menu | tak | tak | – |
| Porada o podporach i druk na płasko | tak | tak | – |
| Przyssawki: trzy czasze, pięć zakończeń | tak | tak | **tak** – czy i ile trzymają |
| Dźwignia: obrót bez kolizji, przeskok, śruba przez trzpień | tak | tak | **tak** – nikt nie złożył zestawu |
| Kapturek, korek, V-ring | tak | tak | **tak** – pasowanie i trwałość |
| Warga pod czapkę: kształt, ugięcie, docisk | tak | tak | **tak** – siła nasuwania i szczelność |
| Nakładki na krawędź blachy, taśma prosta | tak | tak | trzymanie na blasze |
| 26 przekrojów, pierścienie i kontury | tak | tak | wymiary po druku |
| Uszczelki płaskie, otwory, linie wypukłe | tak | tak | docisk |
| Przepust, przepust do przycięcia, zaślepka, membrana na spodzie, mieszek | tak | tak | montaż, trwałość fałd |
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

## Wyniki testów wersji 3.0

Testy uruchomiono z paczki zainstalowanej w czystym profilu FreeCAD.

| Środowisko | Uruchomione | Wynik | Pominięte |
|---|---|---|---|
| FreeCAD 1.1.3 z oknem (Linux) | 230 | wszystkie poprawne | 1 |
| FreeCAD 26.3 z oknem (Linux) | 230 | wszystkie poprawne | 1 |
| Python bez FreeCAD | 230 | wszystkie poprawne | 124 (bryły, dokumenty, panel, kod Bambu Studio) |

Test pominięty w dwóch pierwszych wierszach porównuje nazwy ustawień z kodem źródłowym Bambu Studio. Przeszedł przy wersji 1.0, a nazwy się od tego czasu nie zmieniły.

Krojenie w PrusaSlicerze 2.7.2 z konfiguracją z dodatku i wyłączonymi podporami: siedem przyssawek, kapturek, korek, V-ring i membrana, a do tego obudowa i dźwignia z ogólnymi ustawieniami. Program tnący nie zgłosił potrzeby podpór. Pierwsze warstwy przyssawek, korka i V-ringu obejrzano na ścieżkach.

## Czego nie sprawdzono

- Wydruku przyssawek, kapturka, korka i V-ringu. Siła przyssawki wynika z samego ciśnienia i pola.
- Szczelności, siły, trwałości i odporności na temperaturę.
- Windows, Flatpaka i AppImage. Kod używa ścieżek podanych przez FreeCAD, ale nie był tam uruchomiony.
- Okna Bambu Studio i OrcaSlicera oraz wysłania zadania do drukarki. Nowych kształtów z wersji 2.0 i 3.0 nie krojono silnikiem Bambu Studio.
- Pliku `przyklady/11_Oslona_anteny_warga-2.0.3mf` w Bambu Studio. Ustawienia drukarki i filamentu ma z przykładu 02, który tam krojono; zmienione są warstwa i liczba obrysów.
- Bambu Handy. Nie wiadomo, czy zachowa ustawienia z projektu 3MF.

## Znane ograniczenia

- Interfejs jest tylko po polsku. Zasada o trzech językach z rozdziału 5 konstytucji czeka na następną wersję.
- Podpór z drugiego materiału program nie ustawia. Nie sprawdzono, który materiał odchodzi czysto od TPU na X2D.
- Uszczelka płaska eliptyczna z wypukłą linią przy domyślnych wymiarach kończy się komunikatem o błędzie. Bez linii działa.
- Program nie symuluje odkształcenia. Żółta strefa na rysunku pokazuje materiał do zgniecenia, a nie jego kształt po zgnieceniu.
- Uszczelka po konturze musi leżeć w jednej płaszczyźnie i mieć zaokrąglone naroża.
- Uszczelka powiązana ze ścianą traci ją, gdy FreeCAD przenumeruje ściany po dużej zmianie modelu. Trzeba wtedy wskazać ścianę jeszcze raz.
- Profile druku i projekt 3MF są przygotowane dla Bambu Lab X2D. Inna drukarka wymaga zwykłego 3MF i ręcznych ustawień.
- Czcionka i rozmieszczenie wymiarów na stronie TechDraw mogą wymagać poprawek ręcznych.

## Co dalej

1. Wydrukować przyssawkę z uchem 50 mm i zmierzyć siłę wagą haczykową. Potem złożyć zestaw z dźwignią.
2. Wydrukować trzy pierścienie osłony anteny (przykład 11) i zapisać, który docisk pasuje.
3. Wydrukować kalibrację wymiarów i jeden zestaw warg, wpisać wyniki do profilu materiału.
4. Na podstawie wyników poprawić ugięcie wargi w `dobor.py` i progi kontroli drukowalności.
5. Sprawdzić dodatek w Windows i we Flatpaku.
