# Biblioteka przekrojów – Uszczelki 4.0

Plik powstaje z kodu poleceniem `python3 narzedzia/zbuduj_dokumentacje.py`. Rysunki pokazują wymiary domyślne.

## O-ring

Kod: `o_ring`. Zwykły okrągły pierścień do rowka. Lekko ścięty spód pewniej trzyma się stołu.

![O-ring](obrazy/przekroj_o_ring.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Średnica przekroju | `srednica_przekroju` | 3 mm | 0,4–60 | Grubość sznura O-ringu. |
| Spłaszczenie spodu | `splaszczenie` | 0 mm | 0–20 | Ścięcie dołu przekroju, żeby pierścień miał płaski styk ze stołem. Zmniejsza wysokość o tę wartość. Zero daje pełny przekrój. |

## O-ring eliptyczny

Kod: `eliptyczny`. Elipsa: przy tej samej szerokości rowka większy zapas zgniotu.

![O-ring eliptyczny](obrazy/przekroj_eliptyczny.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Szerokość przekroju | `szerokosc` | 3 mm | 0,4–200 | Szerokość przekroju równolegle do podstawy. |
| Wysokość przekroju | `wysokosc` | 4 mm | 0,4–100 | Wysokość przekroju bez zgniotu, od podstawy do strony roboczej. |
| Spłaszczenie spodu | `splaszczenie` | 0 mm | 0–20 | Ścięcie dołu przekroju, żeby pierścień miał płaski styk ze stołem. Zmniejsza wysokość o tę wartość. Zero daje pełny przekrój. |

## Kwadratowy

Kod: `kwadratowy`. Stabilny w rowku, nie skręca się. Wymaga większego docisku niż O-ring.

![Kwadratowy](obrazy/przekroj_kwadratowy.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Bok przekroju | `bok` | 3 mm | 0,4–60 | Bok kwadratu. |
| Promień naroży | `promien` | 0,3 mm | 0–50 | Zaokrąglenie krawędzi przekroju. Za duża wartość jest zmniejszana do największej możliwej. |

## Prostokątny

Kod: `prostokatny`. Płaski pierścień lub taśma o dowolnych proporcjach.

![Prostokątny](obrazy/przekroj_prostokatny.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Szerokość przekroju | `szerokosc` | 5 mm | 0,4–200 | Szerokość przekroju równolegle do podstawy. |
| Wysokość przekroju | `wysokosc` | 2,5 mm | 0,4–100 | Wysokość przekroju bez zgniotu, od podstawy do strony roboczej. |
| Promień naroży | `promien` | 0,3 mm | 0–50 | Zaokrąglenie krawędzi przekroju. Za duża wartość jest zmniejszana do największej możliwej. |

## Profil D

Kod: `profil_d`. Płaska podstawa i zaokrąglona strona robocza. Drukuje się bez podpór.

![Profil D](obrazy/przekroj_profil_d.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Szerokość przekroju | `szerokosc` | 4 mm | 0,4–200 | Szerokość przekroju równolegle do podstawy. |
| Wysokość przekroju | `wysokosc` | 4 mm | 0,4–100 | Wysokość przekroju bez zgniotu, od podstawy do strony roboczej. |
| Wysokość prostej ścianki | `wysokosc_scianki` | 1 mm | 0–50 | Wysokość pionowych boków pod łukiem. |

## Profil D odwrócony

Kod: `profil_d_odwrocony`. Łuk od strony rowka, płaska strona robocza na całej szerokości.

![Profil D odwrócony](obrazy/przekroj_profil_d_odwrocony.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Szerokość przekroju | `szerokosc` | 4 mm | 0,4–200 | Szerokość przekroju równolegle do podstawy. |
| Wysokość przekroju | `wysokosc` | 4 mm | 0,4–100 | Wysokość przekroju bez zgniotu, od podstawy do strony roboczej. |
| Wysokość prostej ścianki | `wysokosc_scianki` | 1 mm | 0–50 | Wysokość pionowych boków nad łukiem. |

## Półokrągły

Kod: `polokragly`. Półkole na płaskiej podstawie; wysokość wynosi połowę szerokości.

![Półokrągły](obrazy/przekroj_polokragly.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Szerokość przekroju | `szerokosc` | 5 mm | 0,4–200 | Szerokość przekroju równolegle do podstawy. |

## X-ring (czterowargowy)

Kod: `x_ring`. Cztery płatki: dwie linie uszczelnienia z każdej strony i mniejsza skłonność do skręcania niż w O-ringu.

![X-ring (czterowargowy)](obrazy/przekroj_x_ring.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Szerokość przekroju | `szerokosc` | 4 mm | 0,4–200 | Szerokość przekroju równolegle do podstawy. |
| Wysokość przekroju | `wysokosc` | 4 mm | 0,4–100 | Wysokość przekroju bez zgniotu, od podstawy do strony roboczej. |
| Promień płatka | `promien_platka` | 0,8 mm | 0,1–20 | Promień czterech zaokrąglonych naroży. |
| Głębokość przewężenia | `glebokosc_przewezenia` | 0,45 mm | 0,05–20 | O ile środek boku cofa się względem płatków. |

## Trapezowy

Kod: `trapezowy`. Zwężony ku górze: rośnie nacisk, a bok nie zakleszcza się w rowku.

![Trapezowy](obrazy/przekroj_trapezowy.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Szerokość przekroju | `szerokosc` | 5 mm | 0,4–200 | Szerokość przekroju równolegle do podstawy. |
| Szerokość u góry | `szerokosc_gory` | 3 mm | 0,4–200 | Szerokość strony roboczej. |
| Wysokość przekroju | `wysokosc` | 3 mm | 0,4–100 | Wysokość przekroju bez zgniotu, od podstawy do strony roboczej. |
| Promień naroży | `promien` | 0,3 mm | 0–50 | Zaokrąglenie krawędzi przekroju. Za duża wartość jest zmniejszana do największej możliwej. |

## Soczewkowy

Kod: `soczewkowy`. Wypukły z obu stron. Kontakt zaczyna się linią na środku.

![Soczewkowy](obrazy/przekroj_soczewkowy.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Szerokość przekroju | `szerokosc` | 6 mm | 0,4–200 | Szerokość przekroju równolegle do podstawy. |
| Wysokość przekroju | `wysokosc` | 3 mm | 0,4–100 | Wysokość przekroju bez zgniotu, od podstawy do strony roboczej. |
| Grubość krawędzi | `grubosc_krawedzi` | 1,2 mm | 0,2–50 | Wysokość ściętego brzegu soczewki. Ostry brzeg byłby niedrukowalny. |

## Klinowy

Kod: `klinowy`. Jedna strona wyższa: do powierzchni nierównoległych i dociskanych z boku.

![Klinowy](obrazy/przekroj_klinowy.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Szerokość przekroju | `szerokosc` | 5 mm | 0,4–200 | Szerokość przekroju równolegle do podstawy. |
| Wysokość przekroju | `wysokosc` | 4 mm | 0,4–100 | Wysokość przekroju bez zgniotu, od podstawy do strony roboczej. |
| Wysokość niższej strony | `wysokosc_mniejsza` | 2 mm | 0,4–100 | Wysokość po prawej stronie przekroju. |
| Promień naroży | `promien` | 0,3 mm | 0–50 | Zaokrąglenie krawędzi przekroju. Za duża wartość jest zmniejszana do największej możliwej. |

## Jednowargowy

Kod: `wargowy_1`. Jedna podatna warga na mocnej podstawie.

![Jednowargowy](obrazy/przekroj_wargowy_1.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Szerokość przekroju | `szerokosc` | 4 mm | 0,4–200 | Szerokość przekroju równolegle do podstawy. |
| Wysokość przekroju | `wysokosc` | 5 mm | 0,4–100 | Wysokość przekroju bez zgniotu, od podstawy do strony roboczej. |
| Grubość podstawy | `grubosc_podstawy` | 1,6 mm | 0,4–50 | Grubość pełnej stopy, z której wyrastają wargi. |
| Grubość wargi u nasady | `grubosc_wargi` | 1,2 mm | 0,2–20 | Grubość wargi przy podstawie. Druk wymaga zwykle co najmniej dwóch ścieżek dyszy. |
| Grubość wargi na końcu | `grubosc_konca` | 0,9 mm | 0,2–20 | Grubość przy czubku. Cieńszy koniec lepiej układa się na powierzchni. |
| Pochylenie warg | `kat_wargi` | 20 ° | 0–55 | Kąt odchylenia wargi od prostopadłej do podstawy. Warga pochylona w stronę ciśnienia jest przez nie dociskana. |
| Promień przy nasadzie | `promien_przejscia` | 0,5 mm | 0–20 | Zaokrąglenie między wargą i podstawą. Zmniejsza spiętrzenie naprężeń i ryzyko oderwania wargi. |
| Promień spodu podstawy | `promien_podstawy` | 0 mm | 0–10 | Zaokrąglenie dolnych krawędzi. Zostaw zero, jeśli uszczelka ma leżeć płasko na stole. |
| Kierunek wargi | `kierunek_warg` | w prawo | w prawo; w lewo | W którą stronę pochylona jest warga patrząc na przekrój. |

## Dwuwargowy

Kod: `wargowy_2`. Dwie wargi: podwójna linia uszczelnienia.

![Dwuwargowy](obrazy/przekroj_wargowy_2.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Szerokość przekroju | `szerokosc` | 6 mm | 0,4–200 | Szerokość przekroju równolegle do podstawy. |
| Wysokość przekroju | `wysokosc` | 5 mm | 0,4–100 | Wysokość przekroju bez zgniotu, od podstawy do strony roboczej. |
| Grubość podstawy | `grubosc_podstawy` | 1,6 mm | 0,4–50 | Grubość pełnej stopy, z której wyrastają wargi. |
| Grubość wargi u nasady | `grubosc_wargi` | 1,2 mm | 0,2–20 | Grubość wargi przy podstawie. Druk wymaga zwykle co najmniej dwóch ścieżek dyszy. |
| Grubość wargi na końcu | `grubosc_konca` | 0,9 mm | 0,2–20 | Grubość przy czubku. Cieńszy koniec lepiej układa się na powierzchni. |
| Pochylenie warg | `kat_wargi` | 20 ° | 0–55 | Kąt odchylenia wargi od prostopadłej do podstawy. Warga pochylona w stronę ciśnienia jest przez nie dociskana. |
| Promień przy nasadzie | `promien_przejscia` | 0,5 mm | 0–20 | Zaokrąglenie między wargą i podstawą. Zmniejsza spiętrzenie naprężeń i ryzyko oderwania wargi. |
| Promień spodu podstawy | `promien_podstawy` | 0 mm | 0–10 | Zaokrąglenie dolnych krawędzi. Zostaw zero, jeśli uszczelka ma leżeć płasko na stole. |
| Kierunek warg | `kierunek_warg` | w prawo | w prawo; w lewo; rozbieżne; zbieżne; naprzemienne | W którą stronę pochylone są wargi patrząc na przekrój. Rozbieżne działają w obie strony. |
| Rozstaw warg | `rozstaw_warg` | 0 mm | 0–100 | Odległość między osiami warg u nasady. Zero rozkłada je równo. |
| Margines podstawy | `margines` | 0,8 mm | 0–50 | Odległość skrajnej wargi od krawędzi podstawy. |

## Trójwargowy

Kod: `wargowy_3`. Trzy wargi: środkowa uszczelnia, skrajne chronią przed brudem.

![Trójwargowy](obrazy/przekroj_wargowy_3.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Szerokość przekroju | `szerokosc` | 9 mm | 0,4–200 | Szerokość przekroju równolegle do podstawy. |
| Wysokość przekroju | `wysokosc` | 5 mm | 0,4–100 | Wysokość przekroju bez zgniotu, od podstawy do strony roboczej. |
| Grubość podstawy | `grubosc_podstawy` | 1,6 mm | 0,4–50 | Grubość pełnej stopy, z której wyrastają wargi. |
| Grubość wargi u nasady | `grubosc_wargi` | 1,2 mm | 0,2–20 | Grubość wargi przy podstawie. Druk wymaga zwykle co najmniej dwóch ścieżek dyszy. |
| Grubość wargi na końcu | `grubosc_konca` | 0,9 mm | 0,2–20 | Grubość przy czubku. Cieńszy koniec lepiej układa się na powierzchni. |
| Pochylenie warg | `kat_wargi` | 20 ° | 0–55 | Kąt odchylenia wargi od prostopadłej do podstawy. Warga pochylona w stronę ciśnienia jest przez nie dociskana. |
| Promień przy nasadzie | `promien_przejscia` | 0,5 mm | 0–20 | Zaokrąglenie między wargą i podstawą. Zmniejsza spiętrzenie naprężeń i ryzyko oderwania wargi. |
| Promień spodu podstawy | `promien_podstawy` | 0 mm | 0–10 | Zaokrąglenie dolnych krawędzi. Zostaw zero, jeśli uszczelka ma leżeć płasko na stole. |
| Kierunek warg | `kierunek_warg` | w prawo | w prawo; w lewo; rozbieżne; zbieżne; naprzemienne | W którą stronę pochylone są wargi patrząc na przekrój. Rozbieżne działają w obie strony. |
| Rozstaw warg | `rozstaw_warg` | 0 mm | 0–100 | Odległość między osiami warg u nasady. Zero rozkłada je równo. |
| Margines podstawy | `margines` | 0,8 mm | 0–50 | Odległość skrajnej wargi od krawędzi podstawy. |

## Wielowargowy

Kod: `wielowargowy`. Dowolna liczba warg o wspólnych wymiarach.

![Wielowargowy](obrazy/przekroj_wielowargowy.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Szerokość przekroju | `szerokosc` | 14 mm | 0,4–200 | Szerokość przekroju równolegle do podstawy. |
| Wysokość przekroju | `wysokosc` | 5 mm | 0,4–100 | Wysokość przekroju bez zgniotu, od podstawy do strony roboczej. |
| Liczba warg | `liczba_warg` | 5 szt. | 1–20 | Ile warg umieścić na podstawie. |
| Grubość podstawy | `grubosc_podstawy` | 1,6 mm | 0,4–50 | Grubość pełnej stopy, z której wyrastają wargi. |
| Grubość wargi u nasady | `grubosc_wargi` | 1,2 mm | 0,2–20 | Grubość wargi przy podstawie. Druk wymaga zwykle co najmniej dwóch ścieżek dyszy. |
| Grubość wargi na końcu | `grubosc_konca` | 0,9 mm | 0,2–20 | Grubość przy czubku. Cieńszy koniec lepiej układa się na powierzchni. |
| Pochylenie warg | `kat_wargi` | 20 ° | 0–55 | Kąt odchylenia wargi od prostopadłej do podstawy. Warga pochylona w stronę ciśnienia jest przez nie dociskana. |
| Promień przy nasadzie | `promien_przejscia` | 0,5 mm | 0–20 | Zaokrąglenie między wargą i podstawą. Zmniejsza spiętrzenie naprężeń i ryzyko oderwania wargi. |
| Promień spodu podstawy | `promien_podstawy` | 0 mm | 0–10 | Zaokrąglenie dolnych krawędzi. Zostaw zero, jeśli uszczelka ma leżeć płasko na stole. |
| Kierunek warg | `kierunek_warg` | w prawo | w prawo; w lewo; rozbieżne; zbieżne; naprzemienne | W którą stronę pochylone są wargi patrząc na przekrój. Rozbieżne działają w obie strony. |
| Rozstaw warg | `rozstaw_warg` | 0 mm | 0–100 | Odległość między osiami warg u nasady. Zero rozkłada je równo. |
| Margines podstawy | `margines` | 0,8 mm | 0–50 | Odległość skrajnej wargi od krawędzi podstawy. |

## Profil U

Kod: `profil_u`. Dwa ramiona na brzegach podstawy; ciśnienie od strony otwarcia rozchyla je na boki.

![Profil U](obrazy/przekroj_profil_u.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Szerokość przekroju | `szerokosc` | 6 mm | 0,4–200 | Szerokość przekroju równolegle do podstawy. |
| Wysokość przekroju | `wysokosc` | 5 mm | 0,4–100 | Wysokość przekroju bez zgniotu, od podstawy do strony roboczej. |
| Grubość podstawy | `grubosc_podstawy` | 1,6 mm | 0,4–50 | Grubość pełnej stopy, z której wyrastają wargi. |
| Grubość wargi u nasady | `grubosc_wargi` | 1,2 mm | 0,2–20 | Grubość wargi przy podstawie. Druk wymaga zwykle co najmniej dwóch ścieżek dyszy. |
| Grubość wargi na końcu | `grubosc_konca` | 0,9 mm | 0,2–20 | Grubość przy czubku. Cieńszy koniec lepiej układa się na powierzchni. |
| Promień przy nasadzie | `promien_przejscia` | 0,5 mm | 0–20 | Zaokrąglenie między wargą i podstawą. Zmniejsza spiętrzenie naprężeń i ryzyko oderwania wargi. |
| Promień spodu podstawy | `promien_podstawy` | 0 mm | 0–10 | Zaokrąglenie dolnych krawędzi. Zostaw zero, jeśli uszczelka ma leżeć płasko na stole. |
| Rozchylenie ramion | `kat_wargi` | 8 ° | 0–45 | Kąt odchylenia ramion na zewnątrz. |

## Profil V

Kod: `profil_v`. Dwa ramiona zbiegające się w stopce. Można układać jeden na drugim.

![Profil V](obrazy/przekroj_profil_v.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Szerokość przekroju | `szerokosc` | 8 mm | 0,4–200 | Szerokość przekroju równolegle do podstawy. |
| Wysokość przekroju | `wysokosc` | 5 mm | 0,4–100 | Wysokość przekroju bez zgniotu, od podstawy do strony roboczej. |
| Grubość ramion | `grubosc_scianki` | 1,2 mm | 0,2–20 | Stała grubość ramion profilu. |
| Szerokość stopki | `szerokosc_stopki` | 1,2 mm | 0,2–20 | Płaskie dno zgięcia, którym profil stoi na stole. |
| Promień zgięcia | `promien_przejscia` | 0,5 mm | 0–20 | Wewnętrzny promień w zgięciach. |

## Profil W

Kod: `profil_w`. Dwa połączone V: trzy linie styku i duża podatność.

![Profil W](obrazy/przekroj_profil_w.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Szerokość przekroju | `szerokosc` | 14 mm | 0,4–200 | Szerokość przekroju równolegle do podstawy. |
| Wysokość przekroju | `wysokosc` | 5 mm | 0,4–100 | Wysokość przekroju bez zgniotu, od podstawy do strony roboczej. |
| Grubość ramion | `grubosc_scianki` | 1,2 mm | 0,2–20 | Stała grubość ramion profilu. |
| Szerokość stopki | `szerokosc_stopki` | 1,2 mm | 0,2–20 | Płaskie dno zgięcia, którym profil stoi na stole. |
| Promień zgięcia | `promien_przejscia` | 0,5 mm | 0–20 | Wewnętrzny promień w zgięciach. |
| Wysokość środka | `wysokosc_srodka` | 85 % | 20–100 | Wysokość środkowego grzbietu względem ramion. |

## Warga pod czapkę

Kod: `wargowy_osiowy`. Pierścień w rowku z cienką wargą leżącą wzdłuż osi. Miękko uszczelnia nasuwaną czapkę, osłonę anteny albo rurę; mieści się już w rowku 1,7 mm.

![Warga pod czapkę](obrazy/przekroj_wargowy_osiowy.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Szerokość pierścienia | `szerokosc` | 2,1 mm | 1,2–60 | Wymiar wzdłuż osi, czyli wysokość wydruku. Ma być o około 0,2 mm mniejszy od szerokości rowka. |
| Wysokość luzem | `wysokosc` | 2,2 mm | 0,8–60 | Od podstawy do czubka wargi przed założeniem. Nadwyżka ponad miejsce między dnem rowka i czapką to ugięcie wargi. |
| Układ warg | `uklad_warg` | jedna | jedna; dwie w jedną stronę; trzy w jedną stronę; dwie rozchylone | Jedna warga wystarcza w wąskim rowku. Dwie w jedną stronę potrzebują rowka od około 4 mm. Rozchylone działają w obie strony i nie trzeba pilnować, którą stroną założyć pierścień. |
| Grubość podstawy | `grubosc_podstawy` | 0,84 mm | 0,2–50 | Grubość pierścienia, który leży na dnie rowka. |
| Grubość wargi | `grubosc_wargi` | 0,45 mm | 0,2–10 | Mierzona w poprzek pierścienia: jedna ścieżka dyszy 0,4 to około 0,45 mm. Dwa razy grubsza warga jest osiem razy sztywniejsza. |
| Wygięcie wargi | `wygiecie_wargi` | 10 ° | 0–40 | O ile bardziej odchylony jest czubek niż nasada. Dzięki temu po ugięciu styka się czubek, a nie środek wargi. |
| Szczelina przy nasadzie | `szczelina_wargi` | 0,25 mm | 0,1–10 | Odstęp wargi od podstawy u nasady. Mniejszy niż połowa ścieżki skleiłby się w druku. |
| Grubość nasady | `grubosc_nasady` | 0,45 mm | 0,2–20 | Pełny materiał, z którego wyrasta warga. |

## Komorowy

Kod: `komorowy`. Jedna komora: duże ugięcie przy małym docisku.

![Komorowy](obrazy/przekroj_komorowy.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Szerokość przekroju | `szerokosc` | 6 mm | 0,4–200 | Szerokość przekroju równolegle do podstawy. |
| Wysokość przekroju | `wysokosc` | 6 mm | 0,4–100 | Wysokość przekroju bez zgniotu, od podstawy do strony roboczej. |
| Obrys zewnętrzny | `obrys` | D | D; prostokąt | Kształt zewnętrzny profilu z komorą. |
| Grubość ścianki | `grubosc_scianki` | 1,2 mm | 0,2–50 | Grubość ścianki wokół komory. Decyduje o miękkości profilu. |
| Grubość dna | `grubosc_dna` | 1,2 mm | 0,2–50 | Grubość materiału między komorą a podstawą. |
| Kształt komory | `ksztalt_komory` | kropla (bez podpór) | kropla (bez podpór); zgodna ze ścianką; okrągła | Kropla ma dach 45° i zamyka się w druku bez podpór. Komora zgodna ze ścianką jest największa, ale wymaga mostkowania. |
| Wysokość prostej ścianki | `wysokosc_scianki` | 1 mm | 0–50 | Wysokość pionowych boków profilu D pod łukiem. |
| Promień naroży | `promien` | 0,8 mm | 0–50 | Zaokrąglenie krawędzi przekroju. Za duża wartość jest zmniejszana do największej możliwej. |

## Wielokomorowy

Kod: `wielokomorowy`. Kilka komór obok siebie, rozdzielonych żebrami.

![Wielokomorowy](obrazy/przekroj_wielokomorowy.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Szerokość przekroju | `szerokosc` | 12 mm | 0,4–200 | Szerokość przekroju równolegle do podstawy. |
| Wysokość przekroju | `wysokosc` | 5 mm | 0,4–100 | Wysokość przekroju bez zgniotu, od podstawy do strony roboczej. |
| Liczba komór | `liczba_komor` | 3 szt. | 1–12 | Ile komór w przekroju. |
| Grubość ścianki | `grubosc_scianki` | 1 mm | 0,2–20 | Grubość ścianek zewnętrznych, dna i stropu. |
| Grubość żebra | `grubosc_zebra` | 0,9 mm | 0,2–20 | Grubość ścianek między komorami. |
| Dach dwuspadowy | `dach_komory` | tak | tak/nie | Skośny strop komory drukuje się bez podpór. |
| Promień naroży | `promien` | 0,6 mm | 0–50 | Zaokrąglenie krawędzi przekroju. Za duża wartość jest zmniejszana do największej możliwej. |

## Taśma z wypukłymi liniami

Kod: `z_przetloczeniami`. Płaska uszczelka, której nacisk skupiają wypukłe linie.

![Taśma z wypukłymi liniami](obrazy/przekroj_z_przetloczeniami.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Szerokość przekroju | `szerokosc` | 8 mm | 0,4–200 | Szerokość przekroju równolegle do podstawy. |
| Grubość taśmy | `grubosc` | 1,6 mm | 0,4–50 | Grubość płaskiej części. |
| Liczba linii | `liczba_linii` | 2 szt. | 1–10 | Ile wypukłych linii biegnie wzdłuż uszczelki. |
| Szerokość linii | `szerokosc_linii` | 1,8 mm | 0,4–50 | Szerokość wypukłej linii u podstawy. |
| Wysokość linii | `wysokosc_linii` | 0,8 mm | 0,1–20 | Wysokość wypukłej linii ponad taśmę. |

## Z ogranicznikiem zgniotu

Kod: `z_ogranicznikiem`. Po zgnieceniu garbu docisk przejmują barki, więc nie da się przekręcić śrub.

![Z ogranicznikiem zgniotu](obrazy/przekroj_z_ogranicznikiem.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Szerokość przekroju | `szerokosc` | 9 mm | 0,4–200 | Szerokość przekroju równolegle do podstawy. |
| Wysokość przekroju | `wysokosc` | 4 mm | 0,4–100 | Wysokość przekroju bez zgniotu, od podstawy do strony roboczej. |
| Zgniot graniczny | `zgniot_graniczny` | 25 % | 5–60 | Zgniot garbu, przy którym pokrywa siada na barkach. |
| Szerokość garbu | `szerokosc_garbu` | 3 mm | 0,4–100 | Szerokość części uszczelniającej. |
| Szerokość barku | `szerokosc_barku` | 1,8 mm | 0,4–50 | Szerokość każdego z dwóch ograniczników. |
| Grubość podstawy | `grubosc_podstawy` | 1,2 mm | 0,4–50 | Grubość dna między garbem i barkami. |

## Nakładka na krawędź

Kod: `krawedziowy`. Zaciska się na krawędzi blachy lub ścianki. Garb albo warga uszczelnia pokrywę lub drzwiczki.

![Nakładka na krawędź](obrazy/przekroj_krawedziowy.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Grubość blachy lub ścianki | `grubosc_krawedzi_panelu` | 2 mm | 0,4–30 | Grubość krawędzi, na którą wchodzi profil. Zmierz razem z lakierem. |
| Głębokość osadzenia | `glebokosc_osadzenia` | 7 mm | 1–60 | Jak głęboko krawędź wchodzi w profil. |
| Grubość ścianki profilu | `grubosc_scianki` | 1,6 mm | 0,4–20 | Grubość ramion obejmujących krawędź. |
| Liczba zadziorów | `liczba_zadziorow` | 2 szt. | 0–8 | Zadziory na każdym ramieniu. |
| Długość zadzioru | `dlugosc_zadzioru` | 0,6 mm | 0,1–5 | O ile zadzior wystaje do szczeliny. |
| Część uszczelniająca | `dodatek_nakladki` | garb na górze | garb na górze; garb z boku; warga na górze; warga z boku; bez dodatku | Garb na górze uszczelnia pokrywę dociskaną z góry, garb z boku drzwiczki, które zamykają się obok krawędzi. Warga potrzebuje mniejszego docisku. Bez dodatku zostaje sama osłona ostrej krawędzi. |
| Wielkość garbu lub wargi | `srednica_garbu` | 6 mm | 0–60 | Średnica pustej rurki albo wysięg wargi. Zero usuwa dodatek. |
| Ścianka garbu lub grubość wargi | `grubosc_garbu` | 1 mm | 0,2–10 | Grubość ścianki rurki albo wargi. Decyduje o miękkości. |

## Wciskany w rowek

Kod: `wciskany`. Trzpień z zadziorami trzyma się rowka, np. w pokrywie zatrzaskowej.

![Wciskany w rowek](obrazy/przekroj_wciskany.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Szerokość przekroju | `szerokosc` | 5 mm | 0,4–200 | Szerokość główki uszczelniającej. |
| Wysokość główki | `wysokosc_glowki` | 2,5 mm | 0,4–60 | Wysokość zaokrąglonej główki. |
| Szerokość trzpienia | `szerokosc_trzpienia` | 2 mm | 0,4–60 | Szerokość trzpienia bez zadziorów. |
| Długość trzpienia | `glebokosc_trzpienia` | 4,5 mm | 1–60 | Długość trzpienia wchodzącego w rowek. |
| Liczba zadziorów | `liczba_zadziorow` | 2 szt. | 0–8 | Zadziory po każdej stronie trzpienia. |
| Wysięg zadzioru | `zadzior` | 0,4 mm | 0,1–5 | O ile zadzior wystaje z trzpienia. |

## Labiryntowy

Kod: `labiryntowy`. Bezstykowe zęby przeciw pyłowi i zachlapaniu. Nie zatrzyma wody pod ciśnieniem.

![Labiryntowy](obrazy/przekroj_labiryntowy.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Wysokość przekroju | `wysokosc` | 5 mm | 0,4–100 | Wysokość zębów z podstawą. |
| Grubość podstawy | `grubosc_podstawy` | 1,6 mm | 0,4–50 | Grubość pierścienia pod zębami. |
| Liczba zębów | `liczba_zebow` | 3 szt. | 1–12 | Ile zębów ma pierścień. |
| Grubość zęba | `grubosc_zeba` | 1,2 mm | 0,4–20 | Grubość pojedynczego zęba. |
| Luz między zębami | `luz_labiryntu` | 0,5 mm | 0,1–10 | Szczelina między zębami obu połówek. |
| Promień przy nasadzie | `promien_przejscia` | 0,3 mm | 0–10 | Zaokrąglenie u nasady zębów. |
| Margines podstawy | `margines` | 0,8 mm | 0–50 | Szerokość podstawy poza skrajnymi zębami. |

## Kształt, zabudowa i druk – wspólne dla wszystkich przekrojów

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Kształt uszczelki | `ksztalt_drogi` | okrąg | okrąg; owal; elipsa; prostokąt; wielokąt; kontur z modelu; odcinek prosty | Linia, wzdłuż której biegnie przekrój. „Kontur z modelu” bierze obrys z zaznaczonej ściany, krawędzi albo szkicu. „Odcinek prosty” to taśma do przycięcia. |
| Wymiar nadrzędny | `wymiar_nadrzedny` | średnica wewnętrzna | średnica wewnętrzna; średnica zewnętrzna; średnica podziałowa | Która średnica jest zadana. Pozostałe program przeliczy. |
| Średnica | `srednica` | 40 mm | 1–2000 | Średnica pierścienia według wybranego wymiaru nadrzędnego. |
| Długość konturu | `dlugosc_konturu` | 80 mm | 2–2000 | Długość linii środkowej uszczelki; dla wielokąta średnica okręgu przez wierzchołki, dla odcinka prostego długość taśmy. |
| Szerokość konturu | `szerokosc_konturu` | 60 mm | 2–2000 | Szerokość linii środkowej uszczelki. |
| Promień naroży | `promien_konturu` | 8 mm | 0–1000 | Promień linii środkowej w narożach. Musi być większy od połowy szerokości przekroju. |
| Liczba boków | `liczba_bokow` | 6 szt. | 3–24 | Liczba boków wielokąta. |
| Odsunięcie od konturu | `odsuniecie_konturu` | -4 mm | -500–500 | Odległość środka uszczelki od konturu z modelu. Ujemna prowadzi ją do wewnątrz, dodatnia na zewnątrz. |
| Sposób zabudowy | `zabudowa` | czołowa (w płaszczyźnie) | czołowa (w płaszczyźnie); na wałku; w otworze; bez zabudowy | Czołowa: uszczelka w płaskiej powierzchni, dociskana pokrywą. Na wałku: podstawa na wałku, praca na zewnątrz. W otworze: podstawa w otworze, praca do środka. |
| Strona robocza | `kierunek_swobodny` | w górę | w górę; w dół; na zewnątrz; do środka | Dokąd patrzy strona robocza, gdy nie ma zabudowy. |
| Rodzaj pracy | `praca` | spoczynkowa | spoczynkowa; ruch posuwisty; ruch obrotowy | Spoczynkowa: części się nie poruszają. Ruchowa jest eksperymentem. |
| Średnica wałka | `srednica_walka` | 40 mm | 1–2000 | Średnica wałka albo czopa. |
| Średnica otworu | `srednica_otworu` | 40,4 mm | 1–2000 | Średnica otworu, w który wchodzi wałek. |
| Bez rowka | `bez_rowka` | nie | tak/nie | Podstawa leży wprost na wałku, w otworze albo na powierzchni. Zgniot wynika wtedy ze szczeliny. |
| Zgniot | `zgniot` | 20 % | 0–60 | O ile procent wysokość przekroju maleje po złożeniu. Dla twardego TPU zacznij od 10–20% i sprawdź próbką. |
| Wypełnienie rowka | `wypelnienie_rowka` | 80 % | 40–110 | Ile wolnego pola rowka zajmuje uszczelka. Producenci podają najwyżej 85%. |
| Naciąg pierścienia | `naciag` | 3 % | 0–30 | Rozciągnięcie pierścienia na wałku. W otworze to nadwyżka średnicy zewnętrznej. |
| Szczelina między częściami | `szczelina` | 0 mm | 0–20 | Odległość powierzchni po złożeniu. Zero: pokrywa siada na obudowie. |
| Głębokość istniejącego rowka | `glebokosc_rowka` | 0 mm | 0–100 | Zero: rowek wynika ze zgniotu. Wartość większa od zera: zgniot wynika z tej głębokości. |
| Szerokość istniejącego rowka | `szerokosc_rowka` | 0 mm | 0–200 | Zero: szerokość wynika z wypełnienia rowka. |
| Obroty wałka | `obroty` | nie | obr/min | Do obliczenia prędkości obwodowej. |
| Odpowietrzenia komór | `liczba_odpowietrzen` | 0 szt. | 0–200 | Ile otworków łączy komorę ze spodem. Bez nich zamknięte powietrze usztywnia uszczelkę. |
| Średnica odpowietrzeń | `srednica_odpowietrzen` | 1 mm | 0,2–10 | Średnica otworków w dnie komory. |
| Materiał | `material` | Bambu TPU 95A HF | tekst | Profil z biblioteki materiałów. Decyduje o masie, ostrzeżeniach i ustawieniach druku. |
| Dysza | `dysza` | 0,4 | 0,4; 0,2; 0,6; 0,8 | Średnica dyszy w milimetrach. Od niej zależy najcieńsza warga i ścianka. |
| Wysokość warstwy | `warstwa` | 0,2 mm | 0–0,6 | Zero wybiera typową dla dyszy. Wartość jest przycinana do zakresu dyszy. |
| Budowa wnętrza | `struktura` | szczelna | szczelna; miękka z wypełnieniem; komorowa; wzmocniona; hybrydowa | Szczelna: pełny materiał z ciągłych obrysów. Miękka: rzadkie wypełnienie w zamkniętej powłoce. |
| Liczba obrysów | `obrysy` | 2 szt. | 1–20 | Obrysy zewnętrzne w strukturze miękkiej i hybrydowej. |
| Wypełnienie | `wypelnienie_druku` | 15 % | 5–100 | Gęstość wypełnienia w strukturze miękkiej i hybrydowej. |
| Skurcz w poziomie | `skurcz_xy` | 0 % | -5–10 | Z pomiaru próbki kalibracyjnej. Geometria do druku jest o tyle powiększana. |
| Skurcz w pionie | `skurcz_z` | 0 % | -5–10 | Z pomiaru próbki kalibracyjnej, dla wysokości. |
| Korekta średnicy | `korekta_srednicy` | 0 mm | -5–5 | Dodawana do średnicy pierścienia w geometrii do druku, gdy drukarka stale myli wymiar. |

## Uszczelki płaskie

- **Okrągła** (`plaska_okragla`): Płaski pierścień lub krążek.
- **Owalna** (`plaska_owalna`): Boki proste i półokrągłe końce.
- **Eliptyczna** (`plaska_eliptyczna`): Obrys w kształcie elipsy.
- **Prostokątna** (`plaska_prostokatna`): Prostokąt o ostrych narożach.
- **Prostokątna zaokrąglona** (`plaska_zaokraglona`): Prostokąt z promieniami w narożach.
- **Wielokątna** (`plaska_wielokatna`): Wielokąt foremny.
- **Kołnierzowa** (`plaska_kolnierzowa`): Pierścień z otworami na okręgu.
- **Według konturu z modelu** (`plaska_z_konturu`): Obrys i otwory ze wskazanej ściany pokrywy.

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Kształt obrysu | `ksztalt_obrysu` | okrąg | okrąg; owal; elipsa; prostokąt; wielokąt; kontur z modelu | Zewnętrzny obrys uszczelki. |
| Długość | `dlugosc` | 90 mm | 2–2000 | Długość zewnętrzna; dla okręgu i wielokąta średnica. |
| Szerokość | `szerokosc` | 70 mm | 2–2000 | Szerokość zewnętrzna. |
| Promień naroży | `promien_narozy` | 8 mm | 0–1000 | Zewnętrzny promień naroży. Zero daje ostre naroża. |
| Liczba boków | `liczba_bokow` | 6 szt. | 3–24 | Liczba boków wielokąta. |
| Cofnięcie od krawędzi | `cofniecie` | 0 mm | -50–200 | O ile obrys uszczelki cofa się od krawędzi wskazanej ściany. |
| Szerokość pasa | `szerokosc_pasa` | 8 mm | 0–500 | Szerokość materiału wokół otworu środkowego. Zero daje pełną płytkę. |
| Grubość | `grubosc` | 2 mm | 0,2–50 | Grubość płaskiej części. |
| Otwory na śruby | `uklad_otworow` | brak | brak; w narożach; na okręgu; lista współrzędnych | Rozmieszczenie otworów. Otwory z modelu dodają się osobno. |
| Średnica otworów | `srednica_otworow` | 3,4 mm | 0,5–200 | Otwór przelotowy: 3,4 mm pod M3 i 4,5 mm pod M4 (ISO 273, szereg średni). |
| Rozstaw w długości | `rozstaw_x` | 81 mm | 0–2000 | Odległość otworów wzdłuż długości. |
| Rozstaw w szerokości | `rozstaw_y` | 61 mm | 0–2000 | Odległość otworów wzdłuż szerokości. |
| Liczba otworów | `liczba_otworow` | 4 szt. | 1–64 | Liczba otworów na okręgu. |
| Średnica rozstawu | `srednica_rozstawu` | 80 mm | 1–2000 | Średnica okręgu, na którym leżą otwory. |
| Kąt pierwszego otworu | `kat_otworow` | 45 ° | -360–360 | Położenie pierwszego otworu na okręgu. |
| Lista otworów | `lista_otworow` | – | tekst | Własne otwory w postaci „x; y; średnica”, każdy oddzielony znakiem |. Przykład: 10; 20; 3,4 | -10; 20; 4,5. |
| Naddatek otworów | `naddatek_otworow` | 0 mm | 0–50 | Powiększenie wszystkich otworów, np. pod tuleje dystansowe ograniczające zgniot. |
| Wypukłe linie | `liczba_linii` | 0 szt. | 0–6 | Ile wypukłych linii biegnie wzdłuż pasa. Skupiają nacisk śrub. |
| Szerokość linii | `szerokosc_linii` | 1,6 mm | 0,4–20 | Szerokość wypukłej linii. |
| Wysokość linii | `wysokosc_linii` | 0,6 mm | 0,1–10 | Wysokość ponad płaską część. |
| Położenie linii od środka | `polozenie_linii` | 0 mm | 0–200 | Odległość pierwszej linii od krawędzi wewnętrznej. Zero rozkłada linie równo na pasie. |
| Linie wokół otworów | `linie_wokol_otworow` | nie | tak/nie | Dodaje wypukły pierścień wokół każdego otworu śruby. |
| Szerokość grubszej strefy | `szerokosc_strefy` | 0 mm | 0–200 | Pogrubiony pas przy krawędzi wewnętrznej. Zero go wyłącza. |
| Dodatkowa grubość strefy | `dodatek_strefy` | 0,6 mm | 0,1–20 | O ile strefa jest grubsza. |
| Kołki ustalające | `liczba_kolkow` | 0 szt. | 0–40 | Kołki wchodzące w otwory pokrywy; trzymają uszczelkę podczas składania. |
| Średnica kołka | `srednica_kolka` | 2,5 mm | 0,5–20 | Średnica kołka ustalającego. |
| Wysokość kołka | `wysokosc_kolka` | 2 mm | 0,2–30 | Wysokość kołka ponad uszczelkę. |

## Przyssawka

Kod: `przyssawka`. Czasza i szyjka wspólne dla sześciu zakończeń. Opis i dobór: [Przyssawki](PRZYSSAWKI.md).

![Przyssawka](obrazy/osiowy_przyssawka.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Czasza | `ksztalt_czaszy` | płaska | płaska; dzwonowa; mieszkowa | Płaska: szkło, płytki, gładka blacha. Dzwonowa: powierzchnie wypukłe i nierówne. Mieszkowa: jak dzwonowa, a do tego nadrabia różnicę wysokości. |
| Zakończenie | `zakonczenie` | ucho do ciągnięcia | ucho do ciągnięcia; uchwyt na wężyk lub rurkę; dźwignia; przyłącze podciśnienia; niskie, rurka z boku; grzybek w otwór | Co wyrasta z szyjki. Czasza i szyjka są w każdym wariancie takie same. |
| Średnica przyssawki | `srednica_przyssawki` | 50 mm | 15–220 | Średnica zewnętrzna czaszy. Siła rośnie z kwadratem średnicy. |
| Grubość brzegu | `grubosc_brzegu` | 1 mm | 0,4–6 | Cienki brzeg lepiej układa się na powierzchni. Poniżej czterech warstw łatwo przecieka. |
| Naddatek na szlifowanie | `naddatek_szlifowania` | 0 mm | 0–2 | Dodatkowy materiał pod spodem. Zetrzesz go drobnym papierem, a brzeg zachowa swoją grubość. Zero, gdy drukujesz na gładkiej płycie. |
| Grubość przy szyjce | `grubosc_srodka` | 2,4 mm | 0,8–15 | Grubość płaskiej tarczy przy szyjce. Grubsza trudniej się unosi. |
| Ścianka czaszy | `grubosc_czaszy` | 1,2 mm | 0,6–8 | Grubość ścianki dzwonu i mieszka. |
| Szerokość wargi | `szerokosc_wargi` | 3 mm | 0–25 | Płaski, miękki pierścień wokół dzwonu. To on uszczelnia. |
| Liczba fałd | `liczba_fald_czaszy` | 1 szt. | 1–6 | Każda fałda dodaje skok i miękkość. |
| Głębokość fałdy | `glebokosc_faldy` | 4 mm | 1,5–25 | Wysięg fałdy. Wysokość jest dwa razy większa, żeby druk nie potrzebował podpór. |
| Średnica szyjki | `srednica_szyjki` | 14 mm | 6–60 | Wspólna dla wszystkich zakończeń. Program ją powiększa, gdy zakończenie jest większe. |
| Języczek do odklejania | `jezyczek` | tak | tak/nie | Pociągnij za niego, żeby wpuścić powietrze i zdjąć przyssawkę. |
| Otwór ucha | `otwor_ucha` | 20 mm | 4–60 | Na palec, linkę albo karabińczyk. Ma spiczasty dach, żeby wydrukował się bez podpór. |
| Grubość ucha | `grubosc_ucha` | 6 mm | 2–25 | Ucho pracuje w poprzek warstw, więc nie rób go cienkiego. |
| Średnica rurki lub wężyka | `srednica_rurki` | 4,75 mm | 2–40 | Średnica zewnętrzna. Przewód hamulcowy ma zwykle 4,75 mm. |
| Długość uchwytu | `dlugosc_uchwytu` | 12 mm | 6–60 | Na jakiej długości uchwyt albo gniazdo obejmuje rurkę. |
| Wcisk rurki | `wcisk_rurki` | 0,2 mm | -0,5–1 | O tyle boczny otwór jest węższy od rurki. Rurka ma wchodzić ciasno, bo sam ścisk ją trzyma i uszczelnia. Poziome otwory z TPU często wychodzą mniejsze, więc zacznij od próbki. |
| Mocowanie w płytce | `mocowanie` | bez rowka | bez rowka; pierścień E; seger | Szyjka przechodzi przez otwór w płytce chwytaka, a pierścień blokuje ją od góry. Nad rowkiem zostaje daszek, o który pierścień się opiera. |
| Trzpień | `trzpien` | z TPU, w jednym kawałku z tarczą | z TPU, w jednym kawałku z tarczą; sztywne cięgno | Za trzpień dźwignia napina tarczę. Sztywne cięgno trzyma ją za główkę i się nie rozciąga. Trzpień z TPU to o jedną część mniej, ale oddaje część skoku. |
| Regulacja skoku | `regulacja` | stały | stały; pokrętłem | Pokrętło unosisz i obracasz o ząbek, a dźwignia ciągnie mocniej albo słabiej. Większy skok pomaga na nierównej powierzchni i daje zapas, gdy powietrze powoli wchodzi. Za duży odrywa brzeg. |
| Kształt rączki | `ksztalt_raczki` | prosta | prosta; łopatka; z noskiem; z kółkiem na palec; z poprzeczką | Łopatka jest szeroka na końcu. Nosek i kółko dają oparcie palcowi przy podnoszeniu. Za poprzeczkę ciągniesz dwoma palcami. |
| Chwyt rączki | `chwyt_raczki` | gładki | gładki; rowki w poprzek; krzyżowe | Moletowanie po obu stronach rączki. Rowki mają ścianki pod 45°, więc drukują się bez podpór. |
| Oś dźwigni | `rodzaj_osi` | śruba z nakrętką | śruba z nakrętką; pręt lub gwóźdź | Śruba przechodzi na wylot. Pręt albo gwóźdź wciskasz z jednej strony; z drugiej otwór jest ślepy, z małym otworkiem do wybicia. |
| Średnica osi | `srednica_sworznia` | 4 mm | 2,5–8 | Typowe są 3, 4 i 5 mm. Od osi zależy grubość policzków, rączki i obudowy. |
| Skok dźwigni | `skok` | 2,5 mm | 1–10 | O ile dźwignia unosi środek tarczy. Z pokrętłem jest to największa nastawa. |
| Długość dźwigni | `dlugosc_dzwigni` | 50 mm | 30–150 | Od sworznia do końca rączki. |
| Otwór w uchu obudowy | `otwor_zaczepu` | 6,5 mm | 0–20 | Ucho z boku obudowy na hak, linkę albo śrubę M6. Zero je usuwa. |
| Otwór w mocowanej części | `otwor_grzybka` | 8 mm | 4–30 | Otwór, w który wciskasz grzybek. |
| Grubość mocowanej części | `grubosc_plytki` | 3 mm | 0,8–20 | Grubość ścianki z tym otworem. |
| Zakładane podciśnienie | `podcisnienie` | 30 kPa | 5–95 | Do obliczenia siły. Prawdziwą wartość pokaże próba; 100 kPa to próżnia. |

## Kapturek na rurkę

Kod: `kapturek`. Zakrywa koniec rurki, śruby albo wałka.

![Kapturek na rurkę](obrazy/osiowy_kapturek.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Średnica rurki | `srednica_rurki` | 4,75 mm | 1,5–200 | Średnica zewnętrzna rurki, śruby albo wałka. Przewód hamulcowy ma zwykle 4,75 mm. |
| Zacisk | `zacisk` | 5 % | 0–25 | O ile procent wnętrze jest mniejsze od rurki. |
| Długość | `dlugosc` | 14 mm | 3–200 | Głębokość nasunięcia na rurkę. |
| Grubość ścianki | `grubosc_scianki` | 1,3 mm | 0,4–15 | Trzy ścieżki dyszy 0,4 to 1,26 mm. |
| Grubość dna | `grubosc_dna` | 1,6 mm | 0,4–30 | Zamknięty koniec, który leży na stole. |

## Korek do rury

Kod: `korek`. Miękkie żebra uszczelniają rurę od środka.

![Korek do rury](obrazy/osiowy_korek.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Średnica wewnętrzna rury | `srednica_wewnetrzna` | 16 mm | 3–300 | Wnętrze rury albo otworu. |
| Wcisk żeber | `wcisk` | 0,4 mm | 0–3 | O ile żebro jest większe od otworu na promieniu. Żebra się uginają, a rdzeń wchodzi luźno. |
| Długość | `dlugosc` | 12 mm | 3–200 | Część wchodząca do rury. |
| Liczba żeber | `liczba_zeber` | 3 szt. | 1–12 | Każde żebro to osobna linia uszczelnienia. |
| Średnica kołnierza | `srednica_kolnierza` | 20 mm | 4–350 | Kołnierz opiera się na czole rury. |
| Grubość kołnierza | `grubosc_kolnierza` | 2 mm | 0,4–20 | Kołnierz leży na stole. |

## V-ring na wałek

Kod: `v_ring`. Obraca się z wałkiem, a warga opiera się o ściankę.

![V-ring na wałek](obrazy/osiowy_v_ring.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Średnica wałka | `srednica_walka` | 12 mm | 3–500 | Wałek, na który naciągasz pierścień. Obraca się razem z nim. |
| Naciąg | `naciag_v` | 5 % | 0–20 | O ile procent otwór jest mniejszy od wałka. Naciąg trzyma pierścień na miejscu. |
| Szerokość korpusu | `szerokosc_korpusu` | 3 mm | 1,2–40 | Wymiar od wałka na zewnątrz. |
| Wysokość korpusu | `wysokosc_korpusu` | 4 mm | 1,5–40 | Wymiar wzdłuż wałka, bez wargi. |
| Wysięg wargi | `wysieg_wargi` | 3 mm | 1–40 | O ile warga wystaje poza korpus. Biegnie pod 45°. |
| Grubość wargi | `grubosc_wargi` | 0,9 mm | 0,4–8 | Dwie ścieżki dyszy 0,4 to 0,84 mm. |

## Korek z gwintem

Kod: `korek_gwintowany`. Wkręcany w otwór po dławiku, pełny albo rozcięty i zakładany na przewód z boku. Opis i montaż: [Instrukcja](INSTRUKCJA.md).

![Korek z gwintem](obrazy/osiowy_korek_gwintowany.svg)

| Parametr | Nazwa w API | Domyślnie | Zakres | Opis |
|---|---|---|---|---|
| Gwint | `gwint_korka` | PG7 | PG7; PG9; PG11; PG13,5; PG16; PG21; PG29; M12×1,5; M16×1,5; M20×1,5; M25×1,5; M32×1,5; G 3/8; G 1/2; G 3/4; inny (wpisz niżej) | Taki sam jak w dławiku, który tam był. PG i M wyglądają podobnie, ale do siebie nie pasują: PG7 ma na zwojach 12,5 mm, a M12 12 mm. |
| Średnica gwintu | `srednica_gwintu` | 10 mm | 8–100 | Zmierz na zwojach śruby albo dławika. Liczy się, gdy na liście wyżej jest „inny”. |
| Skok gwintu | `skok_gwintu` | 1 mm | 0,7–6 | Odległość między sąsiednimi zwojami: zmierz dziesięć zwojów i podziel przez dziesięć. Zarys jest metryczny, 60°. |
| Długość gwintu | `dlugosc_gwintu` | 8 mm | 4–60 | Część, która wchodzi w ściankę. W cienkiej ściance wystaje w środku obudowy, więc zostaw tam miejsce. |
| Luz gwintu | `luz_gwintu` | 0 mm | -0,6–1,2 | Różnica średnic. Zero daje ciasny gwint, który trzyma rozcięcie zamknięte. Dodaj 0,1–0,2 mm, gdy korek nie chce wejść, a około 0,3 mm, gdy drukujesz go z twardego materiału. |
| Wersja korka | `wersja_korka` | rozcięty, na przewód | rozcięty, na przewód; pełny, bez otworu; z otworem, bez rozcięcia | Rozcięty zakładasz na przewód z boku, więc wtyczka może zostać, ale rozcięcie to dodatkowa droga przecieku. Bez niego przewód trzeba przewlec przez korek. |
| Średnica przewodu | `srednica_przewodu` | 4 mm | 1,5–60 | Zmierzona średnica zewnętrzna przewodu. |
| Zacisk na przewodzie | `zacisk` | 10 % | 0–40 | O ile procent żebra w otworze są węższe od przewodu. |
| Wyjście przewodu | `wyjscie_przewodu` | w bok, w rowku łba | w bok, w rowku łba; na wprost | W bok: przewód skręca w rowku łba i nic więcej nie wystaje. Na wprost: łeb jest niższy, ale przewód potrzebuje przed ścianką miejsca na łuk. |
| Łeb | `ksztalt_lba` | sześciokąt | sześciokąt; moletowany | Sześciokąt złapiesz kluczem albo palcami. Moletowany wkręcisz samą ręką. |
| Rozmiar łba | `rozmiar_lba` | 0 mm | 0–130 | Wymiar klucza albo średnica moletu. Zero dobiera go do gwintu i przewodu. |
| Wysokość łba | `wysokosc_lba` | 0 mm | 0–40 | Zero daje najniższy możliwy łeb. Wyższy łatwiej chwycić. |
| Stożek pod łbem | `stozek_lba` | 0,85 mm | 0–3 | O ile stożek jest szerszy od gwintu, na stronę. Wciska się w sfazowany brzeg otworu i tam uszczelnia. Zero daje płaski spód łba. |
| Szerokość rozcięcia | `szerokosc_rozciecia` | 0,2 mm | 0,1–1 | Jeśli szczelina sklei się w druku, przetnij ją nożem. Szerszą trudniej zamknąć. |
| Obrót rowka | `obrot_rowka` | 0 ° | -180–180 | Gdy po dokręceniu przewód nie wychodzi w dół, wpisz, o ile stopni ma się przestawić. Patrzysz na łeb: na plus w prawo, jak wskazówki zegara. |
