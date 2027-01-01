# Dokumentacja techniczna

## Budowa

```
uszczelki_api.py        interfejs dla innych dodatków
uszczelki/
  parametry.py          jedna definicja parametru: właściwość, pole, podpowiedź, zakres
  jezyk.py jezyki/      tłumaczenia interfejsu: en.json, ru.json
  kontur.py             geometria 2D: odcinki, łuki, pole, momenty, samoprzecięcie, grubość
  przekroje.py          26 przekrojów
  elementy_przekroju.py części wspólne: gabaryt, wielokąt, warga, komora
  warga_osiowa.py       warga pod czapkę: kształt, ugięcie, docisk
  nakladki.py           nakładki na krawędź blachy
  dobor.py              od pomiarów do rodzaju i parametrów uszczelki
  przyssawki.py         przyssawki: czasze, zakończenia, krzywka dźwigni, siła
  pierscienie.py        pierścienie osadcze DIN 6799 i DIN 471 do szyjki przyssawki
  osiowe.py             kapturek, korek, V-ring
  korek_gwintowany.py   korek w miejsce dławika: wymiary, zagięcie przewodu, uwagi
  gwinty.py             wymiary gwintów PG, M i G
  podpory.py            czy potrzebne są podpory i co zmienić
  uklad.py              kierunki przekroju i kształty linii
  obliczenia.py         zgniot, rowek, siła, masa; słownik WZORY ze źródłami
  wywijanie.py          model geometryczny wywijania
  technologia.py        dysze, struktury, kontrola drukowalności, ustawienia druku
  materialy.py          biblioteka materiałów
  projekt.py            łączy wszystko: jedne liczby dla obiektu, panelu i API
  bryly.py kontury.py   bryły Open CASCADE i kontury
  plaskie_opis.py plaskie.py specjalne.py bryly_przyssawek.py bryly_raczek.py bryly_regulacji.py bryly_korka.py rowki.py
  dopasowanie.py        odczyt ścian, krawędzi, wałków i rowków z modelu
  wlasne_profile.py     szkic, DXF, SVG, biblioteka użytkownika
  obiekty.py zalezne.py obiekty FreeCAD
  plik_3mf.py bambu.py eksport.py wydruk.py
  probki.py zastosowania.py rysunek.py rysunek_korka.py dokumentacja.py widocznosc.py
  gui/                  panel i okna
dane/materialy/         profile wbudowane
```

Moduły od `parametry.py` do `projekt.py`, `dobor.py` oraz rysunki nie importują FreeCAD. Dzięki temu geometria i obliczenia mają szybkie testy w zwykłym Pythonie.

## Geometria

- Przekrój ma stały układ: `u` to szerokość liczona od środka, `v` wysokość od podstawy do strony roboczej. Podstawa na dole to jednocześnie położenie do druku.
- Kontur składa się z odcinków i łuków (także elips). Pole i momenty liczą się z twierdzenia Greena, a nie z wielokąta.
- Pierścienie powstają przez obrót ściany (`revolve`), a uszczelki po konturze przez `BRepOffsetAPI_MakePipeShell` ze stałą binormalną. Komory odejmuje się na końcu.
- Zaokrąglenie narożnika ścieżki musi być większe od połowy szerokości przekroju. Program sprawdza to przed budową bryły.

Zgodność objętości z regułą Pappusa–Guldina: różnica poniżej 10⁻⁷ dla 26 przekrojów w czterech kierunkach.

## Obiekty dokumentu

| Klasa | Zawartość |
|---|---|
| `UszczelkaProfilowa` | przekrój, linia, zabudowa, druk, model źródłowy |
| `UszczelkaPlaska` | obrys, otwory, linie wypukłe |
| `UszczelnienieSpecjalne` | przepust, przepust do przycięcia, zaślepka, korek z gwintem, przyssawka, kapturek, korek, V-ring, membrana, mieszek |
| `Rowek` | narzędzie rowka albo gniazdo przepustu |
| `CzescWspolpracujaca` | wycinek części do obejrzenia złożenia |
| `KopiaPostaci` | ta sama uszczelka przed wywinięciem albo po nim |
| `Tuleje` | tuleje dystansowe w otworach śrub |
| `CzescDzwigni` | jedna część mechanizmu napinającego przyssawkę |

Wymiary są we właściwościach FreeCAD, więc działają wyrażenia i arkusze. Klasy nie trzymają własnego stanu. `onDocumentRestored` dodaje właściwości, których nie znała starsza wersja. Dokument otwarty bez dodatku zachowa bryły, ale nie przeliczy ich.

Wycięcie rowka to `Part::Cut`. Oryginał pozostaje w dokumencie.

## Standard panelu

Panel ma ten sam układ i zachowanie co Generator Pudełek i Modelarstwo. Nowy element panelu musi go zachować.

1. **Nagłówek:** znak, nazwa i wersja, a po prawej **?**, **Wygląd** i **Menu**.
2. **Dwa tryby:** Prosty jest domyślny i ma ponumerowane kroki. Zaawansowany pokazuje wszystko. Wybór jest zapamiętany.
3. **Ręczne zmiany:** tryb prosty mówi, co zmieniono w zaawansowanym, i nie nadpisuje tego bez zmiany pomiaru.
4. **Szukanie** otwiera właściwą sekcję i obrysowuje pole. Spis powstaje z istniejących kontrolek, więc nie trzeba go uzupełniać.
5. **Podpowiedź** na każdej kontrolce. Przycisk **?** wyłącza je tylko w tym panelu.
6. **Główny przycisk** i zapis do druku są zawsze widoczne na dole, nad nimi wynik kontroli.
7. **Kółko myszy** nie zmienia wartości, przecinek i kropka działają tak samo, a liczba spoza zakresu staje się najbliższą dozwoloną.
8. **Stan** poznaje się po znaku, a nie tylko po kolorze: ● gotowe, ▲ ostrzeżenie, ■ błąd, ○ informacja.
9. **Lista z rysunkami:** każda pozycja wyboru rodzaju i przypadku ma rysunek z prawdziwego kształtu.
10. **Co robi to ustawienie?** Pasek nad wynikiem kontroli opisuje pole pod myszą albo kursorem, także przy wyłączonych dymkach.
11. **Dokumentacja…** stoi w rzędzie pomocniczych przycisków pod głównym i otwiera wspólne okno dokumentacji modelu.

Przełącznik trybu, nagłówki kroków, listy z rysunkami i pasek opisu pochodzą ze wspólnego modułu `panel_wspolny.py`, a okno dokumentacji z `dokumentacja_wspolna.py`. Oba są kopiami z `SQ2KRR/standard` i nie poprawia się ich ręcznie.

Punkty 1–7 i 9–11 sprawdza `testy/test_panel.py`.

## Języki

`jezyk.T` zamienia polskie zdanie na zdanie w języku sesji, a bez tłumaczenia oddaje oryginał. Tłumaczenia są w `uszczelki/jezyki/en.json` i `ru.json`. Język ustala się raz na uruchomienie FreeCAD.

Do dokumentu trafiają polskie nazwy opcji i właściwości, więc projekt otwiera się tak samo w każdym języku. Etykiety obiektów w drzewie, pola `Wyniki` i `Uwagi` oraz karta techniczna są w języku sesji, która je zapisała. Znak dziesiętny zmienia `uwagi.liczba`.

## Przyssawki i mechanizm napinający

Czasza jest obrotowa i powstaje z przekroju, a ucho, uchwyt i języczek dokleja `bryly_przyssawek.py`. Każda ścianka ma najwyżej 45° od pionu. Test `zwisajace` w `testy/pomoc.py` sprawdza to na siatce gotowej bryły, a nie na parametrach.

Dźwignia jest mimośrodem. Odległość od sworznia do obudowy po obrocie o kąt `α` od pionu:

`h(α) = (h₁ − r)·cos α + (h₂ − r)·sin α + r`

`h₁` to położenie otwarte, `h₂ = h₁ + skok` zamknięte, a promień `r` dobrano tak, żeby największa wartość była o 0,3 mm większa od `h₂`. Dlatego dźwignia przeskakuje i nie otwiera się sama. Test obraca ją co 10° i sprawdza kolizje z obudową i trzpieniem.

Od średnicy osi `d` zależy reszta: policzek `0,9·(d + 1)`, rączka `d + 1`, strop obudowy `d`, materiał nad osią `d + 2,5`. Dla `d = 4` wychodzą wymiary z wersji 3.1. Oś, skok i długość rączki dla danej średnicy przyssawki podaje `przyssawki.proporcje_dzwigni`.

Kształty rączki buduje `bryly_raczek.py`. Nowy kształt to jedna funkcja, która zwraca bryłę oraz początek i koniec pola chwytu, wpis w `_KSZTALTY` i nazwa w `przyssawki.RACZKI`. Moletowanie to rowki V ze ściankami pod 45°, głębokie na 15% grubości rączki z każdej strony. Rysunek w panelu je pomija, bo wycięcie krzyżowych trwa od jednej do trzech sekund.

### Cięgno i regulacja skoku

Główkę tarczy i gniazdo w cięgnie wyznacza `przyssawki.glowka`. Obie powierzchnie są pod 45°, więc tarcza drukuje się bez podpór, a cięgno odwrócone wierzchem na stół też. Szyjka ma 16% średnicy przyssawki, co przy 30 kPa daje około 1 MPa.

Skok rzeczywisty to skok krzywki minus luz osi w podłużnym otworze cięgna. Luz ustawia wysokość pokrętła na schodkach pierścienia. Siła krzywki zawsze dociska pokrętło w dół, dlatego nie ma tu gwintu, a grzbiety 0,6 mm między schodkami blokują obrót. `przyssawki.schodki` liczy wysokości dla najwyższej nastawy, w której luzu nie ma; w tym położeniu stoją też części w modelu.

Ograniczenia, których pilnują testy: uniesiona tarcza nie dotyka tulei ani stóp w żadnej nastawie, tuleja zasłania główkę z boku, a rączka omija cięgno także wtedy, gdy przy najniższej nastawie stoi ono wyżej względem osi.

Rozciągnięcie trzpienia policzono jako `F·L/(E·A)` od wierzchu tarczy do osi, dla `E = 9,8 MPa` i siły przy 30 kPa.

### Mocowanie szyjki w płytce

Od dołu: kołnierz szerszy o 1,5 mm na stronę, płytka z luzem 0,2 mm, rowek z luzem 0,25 mm, ścięcie 45° i daszek. Ścięcie zastępuje płaski spód daszka, który wisiałby w druku. Pierścień wybiera `pierscienie.dobierz`:

- pierścień E: najcieńsza szyjka z zakresu normy, przy której rowek ma co najmniej 1 mm głębokości,
- seger: szyjka równa wałkowi z normy. Rowek ma średnicę wewnętrzną segera bez naprężenia, bo normowe 0,2–0,5 mm głębokości to za mało dla TPU, a daszek wystaje 0,6 mm na stronę ponad szyjkę.

Gdy w szyjce biegnie rurka, pod rowkiem zostaje co najmniej 1,6 mm ścianki.

## Korek z gwintem

Uszczelnia stożek pod łbem, który wciska się w sfazowany brzeg otworu i jednocześnie ściska rozcięcie. Zwoje tylko trzymają. Zarys zwoju to trapez z normy bez zaokrągleń 0,15 mm, bo drukarka i tak ich nie odda. Dziesiąte części milimetra luzu zmniejszają cały zarys, więc boki zwojów też się odsuwają.

Łeb leży na stole. Dach rowka na przewód ma skosy 45° i płaski środek. Rozcięcie dzieli go na dwa daszki bez podparcia, dlatego w korku rozciętym płaskie zostaje tylko 0,5 mm na stronę, a rowek jest trochę głębszy.

Naprzeciw rozcięcia łeb i zwoje są nacięte z zewnątrz, tak że od przewodu do nacięcia zostaje najwyżej 3,5 mm i korek da się rozchylić. Samego rozcięcia nie przedłużamy poza przewód, bo szpara biegłaby wzdłuż niego przez wszystkie żebra. Pierścień przy ściance, ze stożkiem, przecina tylko rozcięcie.

Promień zagięcia przewodu to najmniejsza z czterech wartości: trzy średnice przewodu, miejsce w łbie, długość gwintu bez 4 mm na prosty odcinek z żebrami oraz `S + a + √(2aS)`. Ta ostatnia pilnuje, żeby za pierwszym zwojem został 1 mm ścianki; `a` to wysokość zwoju nad rowkiem, a `S` miejsce od dachu rowka do tej ścianki.

Kolejność cięć w `bryly_korka.py`: łeb, rowek i rozcięcie, na końcu zwoje. Open CASCADE potrafi bez błędu oddać bryłę, z której nic nie wyciął albo wyciął tylko część, dlatego ubytek porównujemy z objętością rowka policzoną wzorem. Krawędź narzędzia nie może leżeć dokładnie na walcu, stąd zakład równy 3% skoku. Z tego samego powodu rowek w łbie jest o 0,02 mm na stronę szerszy od otworu, a jego dach zaczyna się dopiero za zagięciem: powierzchnie, które tylko się stykały, potrafiły skasować całe cięcie.

Zwoje liczą się od ścianki, a nie od końca stożka. Zmiana luzu nie przestawia więc rowka, a **Obrót rowka** działa tak samo w każdym korku.

Rysunek w panelu powstaje z wymiarów, bo cięcie zwojów trwa ponad sekundę. Test porównuje go z przekrojem gotowej bryły.

Na długich krawędziach gwintu dwie sąsiednie ściany dawały w siatce dwa zestawy punktów, różne o ułamek mikrometra. Siatka miała wtedy szpary bez szerokości i nie dawała się zapisać do 3MF. `eksport.siatka` skleja punkty bliższe niż 0,0001 mm.

## Warga pod czapkę

Zwykła warga stoi prostopadle do podstawy. W rowku 2,3 mm miałaby długość około 1 mm, a w położeniu roboczym wisiałaby w powietrzu. Warga osiowa leży wzdłuż osi pierścienia, więc ma prawie całą szerokość rowka i rośnie ze stołu z pochyleniem około 20°.

Ugięcie liczy się jak dla wspornika o szerokości 1 mm:

`F/L = E/(1 − ν²)·t³·y/(4·l³) + 0,24·E·t·l·y/R²`

Pierwszy człon to zginanie, drugi ściskanie wargi na obwodzie; liczy się dopiero przy małych średnicach. Test porównuje wzór z całką energii odkształcenia. Model zakłada małe ugięcia i materiał liniowy, więc daje rząd wielkości, a nie pomiar.

Przykład: rowek 58,4 / 61,3 / 62 mm, szerokość 2,3 mm, TPU 95A HF (E = 9,8 MPa):

| Pierścień | Docisk na obwodzie |
|---|---|
| O-ring drukowany, sznur 2,05 mm | około 180 N |
| warga 0,45 mm, ugięcie 0,38 mm | około 5 N |

### Ścieżki

PrusaSlicer 2.7.2 z konfiguracją z dodatku (dysza 0,4, warstwa 0,15, Arachne): każda z 46 ścieżek jest pełną pętlą, warga to jedna pętla o szerokości 0,45 mm w każdej warstwie, a szczelina pod wargą jest otwarta od 0,6 mm. W Bambu Studio tego przekroju nie krojono.

## Wywijanie

Przekrój obraca się o kąt φ jak sztywna figura. Włókno w odległości `a` (promieniowo) i `b` (osiowo) od środka ciężkości, leżącego na promieniu `R`, ma odkształcenie

`ε = [δ + a(cos φ − 1) − b sin φ] / (R + a)`

Z energii sprężystej wynika moment powrotny. Przy φ = 90° nie znika, dlatego pierścień zawsze chce wrócić. Podstawa zatrzyma go, gdy nacisk od naciągu daje większy moment; moduł E się wtedy skraca, więc wynik nie zależy od niepewnej wartości. Osobno sprawdzane są pofalowanie wargi i wyboczenie pierścienia ściskanego.

Model nie obejmuje dużych odkształceń, pełzania, tarcia, rozwarstwienia ani odkształcenia samego przekroju. Do tego trzeba analizy nieliniowej albo próby. Program pokazuje to zastrzeżenie przy każdym wyniku.

## Plik Bambu Studio

Projekt to 3MF z plikami `Metadata/project_settings.config` (komplet ustawień) i `Metadata/model_settings.config` (obiekty i obszary). Komplet powstaje z profili zainstalowanego Bambu Studio: profil procesu X2D, profil filamentu i nasze zmiany. Lista zmian trafia do `different_settings_to_system`, więc Bambu Studio pokaże je jako odstępstwa od profilu.

Obszar o własnych ustawieniach (struktura hybrydowa) to część typu `modifier_part`.

### Sprawdzone w silniku Bambu Studio 02.09.02

Pliki wczytał i pokroił silnik zbudowany z kodu źródłowego Bambu Studio (bez okna programu). „Pętla” to linia, której koniec spotyka początek, czyli biegnąca nieprzerwanie dookoła.

| Wydruk | Obrysy (pętle / wszystkie) | Inne linie | Krótsze niż 5 mm |
|---|---|---|---|
| Profil D, pierścień Ø50 | 167 / 167 | brak | 0 |
| Trójwargowa, prostokąt 90 × 60 | 316 / 316 | brak | 0 |
| Profil D, obudowa elektroniki | 96 / 96 | brak | 0 |
| Komorowa, prostokąt 90 × 60, 4 odpowietrzenia | 277 / 357 | brak | 60, wszystkie przy odpowietrzeniach |

Porównanie ustawień dla trójwargowej 90 × 60:

| Ustawienia | Skutek |
|---|---|
| obrysy na całej szerokości, Arachne (domyślne w dodatku) | same pętle, 44 min 47 s |
| to samo, generator klasyczny | dochodzi 49 linii wypełniania szczelin, 47 min 42 s |
| 2 obrysy i wypełnienie prostoliniowe 100% | 496 osobnych odcinków w górnej powierzchni, żaden nie biegnie dookoła |
| 2 obrysy i wypełnienie koncentryczne | pętle, ale podzielone na pięć rodzajów linii |

Dlatego dodatek wybiera Arachne i same obrysy. Wniosek dotyczy ułożenia ścieżek. Szczelności nikt tu nie zmierzył.

## Testy

```
python3 testy/uruchom_testy.py          # geometria i obliczenia, bez FreeCAD
freecadcmd testy/uruchom_testy.py       # także bryły i dokumenty
```

W oknie FreeCAD: Makro → Makra…, wskaż `testy/uruchom_testy.py` i wykonaj. Wtedy działają też testy panelu. Testy zapisują profile w folderze tymczasowym i nie ruszają Twoich.

## Format danych

`WERSJA_FORMATU` w `uszczelki/__init__.py` to numer zapisu profili i obiektów. Profile materiałów i przekrojów są plikami JSON w folderze `Uszczelki` w danych użytkownika FreeCAD. Plik o wyższym numerze formatu program odrzuca z opisem, zamiast czytać go częściowo.
