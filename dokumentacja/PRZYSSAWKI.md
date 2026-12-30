# Przyssawki

Wszystkie przyssawki mają tę samą czaszę i tę samą szyjkę. Zmienia się tylko zakończenie. Żadna nie potrzebuje podpór.

![Przyssawki, model CAD](obrazy/przyssawki.png)

> **Przyssawek z tego dodatku nikt jeszcze nie wydrukował ani nie zmierzył.** Siła w programie wynika z samego ciśnienia i pola. Wydruk FDM powoli przepuszcza powietrze. Nie wieszaj niczego nad ludźmi ani niczego, co przy upadku się rozbije.

## Którą wybrać

| Chcesz | Zakończenie | Czasza |
|---|---|---|
| podnieść szybkę, pokrywę albo płytkę | ucho do ciągnięcia | płaska |
| przymocować wężyk albo przewód hamulcowy do szyby | uchwyt na wężyk lub rurkę | płaska |
| zostawić ją na dłużej bez pompki | dźwignia | płaska |
| wysysać powietrze pompką albo strzykawką, także w płytce chwytaka | przyłącze podciśnienia | płaska, a na wypukłym dzwonowa |
| złapać część chwytakiem w ciasnym miejscu | niskie, rurka z boku | płaska |
| wcisnąć nóżkę albo przyssawkę we własną część | grzybek w otwór | płaska |

Czaszę dobiera powierzchnia: **gładka i płaska** dostaje płaską tarczę, **lekko wypukła** dzwon, a **różna wysokość** mieszek. Dzwon i mieszek mają w środku dużo powietrza, więc naprawdę działają dopiero z pompką. Na tynku, drewnie i chropowatym plastiku nie będzie trzymać żadna.

## Dlaczego płaska tarcza

Zwykła przyssawka jest miseczką. W druku jej strop wisiałby w powietrzu, a podpory zostawiłyby ślady tam, gdzie ma być szczelnie. Płaska tarcza leży na stole całą powierzchnią, więc nie potrzebuje podpór, a jej spód łatwo wyszlifować. Podciśnienie powstaje dopiero wtedy, gdy ucho albo dźwignia uniesie jej środek.

## Wspólny szereg wymiarów

Program ustawia grubości według średnicy. W trybie zaawansowanym zmienisz każdą z nich.

| Średnica | Brzeg | Przy szyjce | Szyjka | Siła przy 30 kPa | Ciężar na próbę |
|---|---|---|---|---|---|
| 30 mm | 0,8 mm | 1,6 mm | 10 mm | 18 N | 0,9 kg |
| 40 mm | 1 mm | 1,9 mm | 14 mm | 34 N | 1,7 kg |
| 50 mm | 1 mm | 2,4 mm | 14 mm | 54 N | 2,8 kg |
| 60 mm | 1 mm | 2,9 mm | 14 mm | 79 N | 4 kg |
| 80 mm | 1 mm | 3,8 mm | 20 mm | 143 N | 7,3 kg |
| 100 mm | 1,2 mm | 4,8 mm | 20 mm | 226 N | 11,5 kg |

Szyjka rośnie sama, jeśli rurka albo ucho są od niej większe.

## Rurka i wężyk

Lista zawiera typowe średnice zewnętrzne, w tym przewód hamulcowy 4,75 mm (3/16 cala). Zmierz swoją rurkę i w razie różnicy wybierz „inna”.

- **Uchwyt** obejmuje rurkę od góry. Wlot ma 78% jej średnicy, więc rurka wskakuje i nie wypada.
- **Przyłącze** to gniazdo, w które wsuwasz rurkę albo wężyk. Trzy zadziory uszczelniają ją z zewnątrz, dlatego pasuje i miękki wężyk, i metalowa rurka. Bez mocowania w płytce szyjka ma rowek na opaskę zaciskową 2,5 mm.

Gniazdo jest tylko na podciśnienie. Nie podłączaj do niego sprężonego powietrza, paliwa ani płynu hamulcowego.

## Niska przyssawka z rurką z boku

Ma być płaska jak chwytak, do którego trafi. Rurkę wciskasz z boku, tuż nad tarczą, więc wysokość to niewiele więcej niż sama rurka. Tabela podaje wysokość do spodu płytki.

| Średnica | Rurka 4 mm | Rurka 6 mm |
|---|---|---|
| 30 mm | 6,8 mm, wchodzi na 10 mm | 8,8 mm, wchodzi na 9 mm |
| 40 mm | 7,1 mm, wchodzi na 12 mm | 9,1 mm, wchodzi na 12 mm |
| 50 mm | 7,6 mm, wchodzi na 12 mm | 9,6 mm, wchodzi na 12 mm |

- Rurka opiera się o próg, więc nie zatka otworu pod tarczą. Dalej powietrze idzie wąskim kanałem na spód.
- Za gniazdem zostaje co najmniej 3 mm wolnego brzegu. Tylko giętki brzeg uszczelnia.
- Z boku wejdzie rurka do 6 mm. Strop szerszego otworu mógłby się zapaść bez podpór, więc grubszą podłącz od góry.
- Języczka nie ma. Część puszcza, gdy wyłączysz podciśnienie i wpuścisz powietrze.

Rurkę trzyma sam ścisk, dlatego otwór jest domyślnie o 0,2 mm węższy od niej. Drukarki różnie oddają poziome otwory w TPU. Plik `13_Przyssawki_niskie_rurka_4_mm` zawiera trzy takie same przyssawki z otworem 3,8, 4 i 4,3 mm. Wydrukuj je i wybierz tę, w którą rurka wchodzi ciasno i nie daje się lekko obrócić. Potem wpisz różnicę w polu **Wcisk rurki** w trybie zaawansowanym.

Pomysł sprawdził autor dodatku. Zrobił wcześniej niską przyssawkę z bocznym otworem około 4–4,5 mm do niskoprofilowego chwytaka robota i próby wypadły dobrze. Był to inny model niż ten z dodatku.

## Mocowanie w płytce

Przyłącze i niska przyssawka mają nad kołnierzem szyjkę, która przechodzi przez otwór w płytce chwytaka. Od góry zakładasz pierścień osadczy, a **daszek** nad rowkiem nie pozwala mu się zsunąć.

![Przekrój przyssawek w płytce z pierścieniem E, model CAD](obrazy/mocowanie.png)

| Przyssawka | Rurka | Pierścień E | Otwór w płytce | Seger | Otwór w płytce |
|---|---|---|---|---|---|
| niska 30 mm | 4 mm | E5 | 7,4 mm | Z9 | 9,4 mm |
| niska 40 mm | 4 mm | E9 | 11,4 mm | Z12 | 12,4 mm |
| niska 50 mm | 4 lub 6 mm | E9 | 11,4 mm | Z12 | 12,4 mm |
| przyłącze 30 mm | 4 mm | E8 | 10,4 mm | Z10 | 10,4 mm |
| przyłącze 50 mm | 4,75 lub 6 mm | E12 | 14,4 mm | Z14 | 14,4 mm |
| przyłącze 80 mm | 8 mm | E15 | 20,4 mm | Z20 | 20,4 mm |

- Wpisz grubość płytki. Od niej zależy wysokość rowka.
- **Pierścień E** wsuwasz z boku, bez specjalnych szczypiec. Rowek ma co najmniej 1 mm głębokości.
- **Seger** zakładasz od góry szczypcami. Daszek jest nad nim szerszy od otworu, więc najpierw przeciśnij go przez płytkę i seger, a potem włóż rurkę.
- Nad niską przyssawką szyjka wystaje ponad płytkę o około 4,5 mm. Jeśli nie ma na to miejsca, wybierz „bez rowka”.
- Pierścień potrzebuje miejsca wokół szyjki. Średnicę tego kręgu podają uwagi w panelu.

Pasowanie sprawdzono tylko na modelu. Nie wiadomo jeszcze, przy jakiej sile pierścień wyrwie się z miękkiego TPU.

## Przyssawka z dźwignią

Sama rączka nie wystarczy. Tarczę napina cały mechanizm: dźwignia ciągnie jej środek do góry, a obudowa trzyma brzeg na szybie. Oprócz tarczy i osi wszystko drukujesz ze sztywnego materiału, na przykład PETG.

![Mechanizm napinający, model CAD](obrazy/mechanizm.png)

| Część | Do czego służy |
|---|---|
| tarcza z TPU | uszczelnia; ma na środku główkę |
| cięgno | łapie główkę od spodu i ciągnie ją do góry |
| pierścień ze schodkami | stoi na brzegu tarczy |
| pokrętło | stoi na schodkach; opiera się o nie dźwignia |
| dźwignia z krzywką | po opuszczeniu unosi oś z cięgnem i sama zostaje w dole |
| oś | śruba, pręt albo gwóźdź |

### Regulacja skoku

Skok to wysokość, na którą dźwignia unosi środek tarczy. Pokrętło ma trzy stopy, a pierścień schodki różnej wysokości. Podnieś rączkę, unieś pokrętło, obróć je o ząbek i opuść. Dźwignia zawsze dociska pokrętło do pierścienia, więc nastawa nie zmieni się sama. Po najwyższym schodku wracasz na najniższy.

Czy większy skok pomaga? Do pewnego miejsca tak:

- Na gładkiej szybie wystarczy mały, bo pod tarczą prawie nie ma powietrza.
- Na lekko nierównej powierzchni zostaje go więcej, więc trzeba je bardziej rozrzedzić.
- Większy skok daje zapas, gdy powietrze powoli wchodzi.
- Siły nie da się zwiększać bez końca. Ogranicza ją ciśnienie powietrza razy pole tarczy.
- Za duży skok ciągnie brzeg do środka i może go oderwać.

Zacznij od najmniejszego i dodawaj po jednym ząbku. Gdy brzeg się odrywa, cofnij.

| Przyssawka | Skok | Śruba | Pręt lub gwóźdź uciąć na | Długość rączki | Wysokość po zamknięciu |
|---|---|---|---|---|---|
| 30 mm | 1,2 / 2,1 / 3 mm | M3 × 25 | 18,5 mm | 34 mm | 32 mm |
| 40 mm | 1,6–4 mm co 0,6 | M3 × 25 | 19,5 mm | 41 mm | 35 mm |
| 50 mm | 2–5 mm co 0,75 | M4 × 35 | 24,5 mm | 50 mm | 43 mm |
| 60 mm | 2,3–5,8 mm co 0,87 | M4 × 35 | 26 mm | 59 mm | 47 mm |
| 80 mm | 2,4–6 mm co 0,9 | M4 × 40 | 30 mm | 77 mm | 51 mm |
| 100 mm | 2,6–6,6 mm co 0,99 | M5 × 45 | 37 mm | 95 mm | 59 mm |

Jeśli wystarczy Ci jeden skok, w polu **Regulacja skoku** wybierz „stały”. Zamiast pierścienia i pokrętła będzie wtedy jedna obudowa, a zestaw będzie niższy.

### Dlaczego cięgno jest sztywne

W wersji 3.2 oś przechodziła przez trzpień z TPU. Taki trzpień rozciąga się, zanim uniesie tarczę. Z obliczeń dla modułu 9,8 MPa i podciśnienia 30 kPa wychodzi, że przyssawka 50 mm traciła tak około 0,9 mm z 2,5 mm skoku, a 100 mm około 2,4 mm z 4 mm. Z cięgnem rozciąga się tylko krótka szyjka, około 0,4 mm. To szacunek, a nie pomiar.

Trzpień z TPU nadal możesz wybrać w polu **Trzpień**. Zestaw ma wtedy o jedną część mniej, ale tylko stały skok.

### Rączka i oś

![Rączki dźwigni, model CAD](obrazy/dzwignie.png)

Rączka może być prosta, z łopatką, z noskiem, z kółkiem na palec albo z poprzeczką. Wszystkie pasują do tego samego mechanizmu. Chwyt jest gładki, z rowkami w poprzek albo moletowany krzyżowo, zawsze po obu stronach.

Oś program dobiera do przyssawki, ale możesz wymusić 3, 4 albo 5 mm. Razem z nią zmienia się grubość pozostałych części.

- Śruba przechodzi na wylot i ma nakrętkę samohamowną.
- Pręt albo gwóźdź wciskasz z jednej strony. Drugi policzek ma dno, więc pręt nie wypadnie, i otworek 1,5 mm do wybicia. Jeśli wchodzi luźno, wklej go kroplą kleju w policzku; w cięgnie ma się przesuwać.
- Oś 4 mm mieści się od średnicy 33 mm, a 5 mm od 36 mm (ze stałym skokiem od 38 mm).

### Złożenie

1. Połóż tarczę na stole. Wsuń jej główkę z boku w cięgno.
2. Nałóż pierścień schodkami do góry, a na niego pokrętło. Teraz cięgno nie zsunie się z główki.
3. Nasuń dźwignię tak, żeby rączka stała pionowo, a cięgno było między policzkami.
4. Włóż oś przez dźwignię i podłużny otwór w cięgnie. Śrubę dokręć lekko: dźwignia ma się swobodnie obracać.
5. Zwilż tarczę, dociśnij do szyby i opuść rączkę. Pod koniec lekko przeskoczy i zostanie.
6. Żeby zdjąć, podnieś rączkę i pociągnij za języczek.

Linkę, hak albo śrubę M6 zaczep o ucho z boku pokrętła, a nie o rączkę.

**Nikt jeszcze nie wydrukował ani nie złożył tego mechanizmu.** W programie sprawdzono, że każda część ma drogę na swoje miejsce, że rączka obraca się bez kolizji w najniższej i najwyższej nastawie, a pokrętło stoi na trzech stopach w każdej. Zanim wydrukujesz wszystko, przymierz pierścień z pokrętłem i główkę z cięgnem, bo tam liczy się luz drukarki.

## Szlifowanie spodu

Tak robi autor dodatku. Jego wcześniejsze przyssawki z TPU, o średnicy tylko 3 cm, po wyszlifowaniu na drobnym papierze podnosiły kawałek blachy stalowej grubości 2,4 mm i boku około 20 cm.

To pasuje do obliczeń. Kwadrat 20 × 20 cm z takiej blachy waży 0,75 kg. Jednej przyssawce 30 mm wystarczy do tego podciśnienie około 12 kPa, a program zakłada 30 kPa.

1. W polu **Spód po druku** zostaw „szlifowany papierem”. Pod tarczą przybędzie 0,2 mm materiału do starcia.
2. Połóż drobny papier ścierny na szybie, żeby spód został płaski.
3. Szlifuj równo, aż zniknie faktura płyty i ślady ścieżek. Nie dociskaj samego środka, bo brzeg przestanie przylegać.
4. Umyj i osusz przyssawkę. Pył na brzegu też przepuszcza powietrze.

Gradacji papieru autor nie zapisał. Jeśli drukujesz na gładkiej płycie, wybierz „prosto z gładkiej płyty” i pomiń szlifowanie.

## Druk

| | Tarcza z TPU | Sztywne części |
|---|---|---|
| Płyta | teksturowana, jeśli szlifujesz spód; bez szlifowania **gładka** i umyta | dowolna |
| Ułożenie | spodem na stole | plik ma je już ustawione: pierścień schodkami do góry, reszta wierzchem na stole |
| Wypełnienie | 100%, wzór koncentryczny | 40% lub więcej, cztery obrysy |
| Szew | losowy, żeby początki pętli nie utworzyły rowka | dowolny |
| Podpory | żadne | żadne |

Na gładkiej płycie TPU potrafi się przykleić na stałe. Rozprowadź cieniutką warstwę kleju w sztyfcie; gruba popsuje powierzchnię.

Miększe TPU 85A powinno trzymać lepiej niż 95A, bo łatwiej układa się na nierównościach. Wymaga dyszy 0,6 mm, jeśli to Bambu TPU 85A.

## Pierwsza próba

Gotowe pliki są w folderze `przyklady`: `13_Przyssawki_TPU` (ucho 50 mm, uchwyt na rurkę 4,75 mm, przyłącze 50 mm z rowkiem na E12, niska 30 mm z rowkiem na E5 i tarcza dźwigni), `13_Przyssawki_niskie_rurka_4_mm` (trzy otwory do porównania) oraz `13_Przyssawki_czesci_sztywne` (cięgno, pierścień, pokrętło i pięć rączek na śrubę M4 × 35; niepotrzebne usuń przed krojeniem). Nie zawierają ustawień drukarki, więc nastaw je według tabeli wyżej.

1. Wydrukuj przyssawkę z uchem 50 mm.
2. Obejrzyj spód pod światło. Szpary między ścieżkami oznaczają za mały przepływ albo za wysoko ustawioną dyszę. Potem go wyszlifuj.
3. Zwilż ją, dociśnij do czystej szyby i pociągnij wagą haczykową. Zapisz siłę, przy której puściła.
4. Powieś połowę tego ciężaru i sprawdź po dobie.
5. Wynik zapisz w oknie **Próbki technologiczne**, w zakładce **Zapis wyników**, jako „Inna wielkość”.

## Skąd liczby

`F = p · π · R²`, gdzie `R` to promień wewnątrz wargi. Schmalz, producent przyssawek przemysłowych, zaleca współczynnik bezpieczeństwa co najmniej 2, dlatego „ciężar na próbę” to połowa siły. Dotyczy ona ciągnięcia prostopadle do powierzchni. Na pionowej szybie przyssawka się ześlizguje i trzyma wyraźnie mniej. Odnośniki są w [źródłach](ZRODLA.md).
