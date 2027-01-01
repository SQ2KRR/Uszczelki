# Stan projektu – Uszczelki 4.0

Stan na 2027-01-01. Dokumentację modelu, listy z rysunkami i pasek opisu ustawienia z wersji 4.0 sprawdzono tylko w FreeCAD 26.3.

- **Test** – sprawdza to test automatyczny.
- **Okno** – działanie sprawdzone w uruchomionym FreeCAD 1.1.3 i 26.3 (Linux, wirtualny ekran).
- **Próba** – wymaga wydruku albo pomiaru. Dotąd wydrukowano tylko pierścienie wargowe, a ich szczelności nie zmierzono.

| Funkcja | Test | Okno | Próba |
|---|---|---|---|
| Dobór z pomiarów (12 przypadków, O-ring pierwszy) | tak | tak | pasowanie |
| Panel: Prosty i Zaawansowany, szukanie, podpowiedzi, opis ustawienia, listy z rysunkami, wygląd, menu | tak | tak | – |
| Dokumentacja modelu: rysunek złożeniowy z numerami, widok rozstrzelony, przekrój, PDF i HTML | tak | tak | – |
| Interfejs po polsku, angielsku i rosyjsku | tak | tak | czytanie przez osoby, dla których to język ojczysty |
| Porada o podporach i druk na płasko | tak | tak | – |
| Przyssawki: trzy czasze, sześć zakończeń | tak | tak | **tak** – czy i ile trzymają |
| Mechanizm napinający: cięgno, pierścień, pokrętło, pięć nastaw skoku, montaż na sucho | tak | tak | **tak** – luzy, siła i trwałość; nikt go nie złożył |
| Dźwignia: pięć rączek, moletowanie, śruba albo pręt 3–5 mm, obrót bez kolizji, przeskok | tak | tak | **tak** – nikt nie złożył zestawu |
| Mocowanie szyjki w płytce: rowek na pierścień E albo seger, daszek | tak | tak | **tak** – pasowanie i siła wyrwania z TPU |
| Kapturek, korek, V-ring | tak | tak | **tak** – pasowanie i trwałość |
| Korek z gwintem w miejsce dławika: PG, M i G, rozcięty albo pełny | tak | tak | **tak** – pasowanie gwintu, rozchylanie na przewód, szczelność; nikt go nie wydrukował |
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

## Wyniki testów wersji 4.0

4.0 to 3.7 ze wspólnym układem panelu i dokumentacją modelu. FreeCAD 26.3 z oknem (Linux): uruchomiono 313 testów, wszystkie poprawne, 1 pominięty. Testy szły z kodu w repozytorium. W FreeCAD 1.1.3 ani bez FreeCAD nie były powtarzane.

## Wyniki testów wersji 3.7

Testy uruchomiono z paczki zainstalowanej w czystym profilu FreeCAD.

| Środowisko | Uruchomione | Wynik | Pominięte |
|---|---|---|---|
| FreeCAD 1.1.3 z oknem (Linux) | 309 | wszystkie poprawne | 1 |
| FreeCAD 26.3 z oknem (Linux) | 309 | wszystkie poprawne | 1 |
| Python bez FreeCAD | 309 | wszystkie poprawne | 152 (bryły, dokumenty, panel, kod Bambu Studio) |

Test pominięty w dwóch pierwszych wierszach porównuje nazwy ustawień z kodem źródłowym Bambu Studio. Przeszedł przy wersji 1.0, a nazwy się od tego czasu nie zmieniły.

Korek z gwintem sprawdzono też osobno, w obu wersjach FreeCAD:

- 208 odmian z różnym luzem i obrotem oraz 348 korków o losowych wymiarach: każdy dał jedną poprawną bryłę i zamkniętą siatkę do druku. W dwóch z losowych siatka przecinała samą siebie na mniej niż 0,001 mm, czego drukarka nie odda.
- 4580 korków o zwykłych wymiarach, połowa w każdej wersji i bez zwojów, żeby trwało to krócej: w każdym droga przewodu jest pusta, a zawias naprzeciw rozcięcia cały.
- Wszystkie korki z przykładu 14 wstawiono w model stacji BS z Generatora Anten 7.2, z gniazdem PG7 i PG9. Korek i przewód omijają maszt Ø32, siodło i obudowę, a w brzeg otworu wciska się tylko stożek.
- Przykład 14 pokrojono w PrusaSlicerze 2.7.2: warstwa 0,15 mm, wypełnienie koncentryczne 100%, bez podpór i bez ostrzeżeń. Cztery korki PG7 to 9 g i około 1 h 29 min, cztery PG9 to 14 g i około 2 h 14 min. Na obejrzanych warstwach rozcięcie i otwór są otwarte.

Starsze próby, których nie powtarzano:

- Wersja 3.3: przykłady z poprzednich wersji, także przyssawki z 3.1 i 3.2, otwarto i przeliczono z interfejsem rosyjskim w FreeCAD 1.1.3. Żaden ze 129 obiektów nie zmienił objętości.
- Wersja 3.3, krojenie w PrusaSlicerze 2.7.2 z wyłączonymi podporami: pięć części z TPU, trzy niskie przyssawki z szyjką oraz cięgno, pierścień, pokrętło i pięć rączek. Program tnący nie zgłosił potrzeby podpór.
- Wcześniej, z konfiguracją z dodatku: osiem przyssawek, kapturek, korek, V-ring i membrana, a do tego obudowa i dźwignia z ogólnymi ustawieniami. Program tnący nie zgłosił potrzeby podpór. Pierwsze warstwy przyssawek, korka i V-ringu obejrzano na ścieżkach.

## Czego nie sprawdzono

- Wydruku korka z gwintem. Nie wiadomo, czy zerowy luz pasuje do wydrukowanego gniazda, czy korek da się rozchylić palcami i jak przewód zniesie zagięcie o promieniu 5 mm. Szczelności nikt nie zmierzył.
- Wydruku O-ringu, przyssawek, rączek, kapturka, korka i V-ringu z tego dodatku. Siła przyssawki wynika z samego ciśnienia i pola. Autor drukował wcześniej inne modele: przyssawki 3 cm po wyszlifowaniu podnosiły kawałek blachy 2,4 mm, a niska z bocznym otworem 4–4,5 mm do chwytaka też wypadła dobrze.
- Mechanizmu napinającego. Rozciągnięcie trzpienia i wpływ skoku to obliczenia. Nie wiadomo, przy którym skoku brzeg zaczyna się odrywać.
- Pierścienia E i segera w szyjce z TPU. Wymiary rowka pochodzą z tabel norm, ale miękki materiał ugina się inaczej niż stal. Nie wiadomo, przy jakiej sile pierścień się wyrwie i czy daszek pod seger łatwo przejdzie przez otwór.
- Tłumaczeń przez osobę, dla której angielski albo rosyjski to język ojczysty. Testy sprawdzają komplet zdań, liczby i pola, a nie styl.
- Szczelności, siły, trwałości i odporności na temperaturę.
- Windows, Flatpaka i AppImage. Kod używa ścieżek podanych przez FreeCAD, ale nie był tam uruchomiony.
- Okna Bambu Studio i OrcaSlicera oraz wysłania zadania do drukarki. Nowych kształtów od wersji 2.0 nie krojono silnikiem Bambu Studio.
- Pliku `przyklady/11_Oslona_anteny_warga-2.0.3mf` w Bambu Studio. Ustawienia drukarki i filamentu ma z przykładu 02, który tam krojono; zmienione są warstwa i liczba obrysów.
- Bambu Handy. Nie wiadomo, czy zachowa ustawienia z projektu 3MF.

## Znane ograniczenia

- Instrukcja i nazwy właściwości w zakładce Dane są tylko po polsku.
- Podpór z drugiego materiału program nie ustawia. Nie sprawdzono, który materiał odchodzi czysto od TPU na X2D.
- Uszczelka płaska eliptyczna z wypukłą linią przy domyślnych wymiarach kończy się komunikatem o błędzie. Bez linii działa.
- Program nie symuluje odkształcenia. Żółta strefa na rysunku pokazuje materiał do zgniecenia, a nie jego kształt po zgnieceniu.
- Uszczelka po konturze musi leżeć w jednej płaszczyźnie i mieć zaokrąglone naroża.
- Uszczelka powiązana ze ścianą traci ją, gdy FreeCAD przenumeruje ściany po dużej zmianie modelu. Trzeba wtedy wskazać ścianę jeszcze raz.
- Profile druku i projekt 3MF są przygotowane dla Bambu Lab X2D. Inna drukarka wymaga zwykłego 3MF i ręcznych ustawień.
- Czcionka i rozmieszczenie wymiarów na stronie TechDraw mogą wymagać poprawek ręcznych.

## Co dalej

1. Wydrukować korek PG7 na przewód 4 mm (przykład 14), wkręcić go w stację BS, sprawdzić luz i kierunek rowka, a potem polać wodą.
2. Wydrukować trzy niskie przyssawki z rurką 4 mm, wybrać wcisk i sprawdzić, jak trzyma pierścień E5.
3. Wydrukować przyssawkę z uchem 50 mm i zmierzyć siłę wagą haczykową. Potem złożyć mechanizm napinający 50 mm, zmierzyć siłę w każdej z pięciu nastaw i wybrać najwygodniejszą rączkę.
4. Wydrukować trzy pierścienie osłony anteny (przykład 11) i zapisać, który docisk pasuje.
5. Wydrukować kalibrację wymiarów i jeden zestaw warg, wpisać wyniki do profilu materiału.
6. Na podstawie wyników poprawić ugięcie wargi w `dobor.py` i progi kontroli drukowalności.
7. Sprawdzić dodatek w Windows i we Flatpaku.
