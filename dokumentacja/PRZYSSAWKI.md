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

Zestaw to tarcza z TPU, obudowa i dźwignia ze sztywnego materiału, na przykład PETG, oraz metalowa oś.

![Rączki dźwigni, model CAD](obrazy/dzwignie.png)

**Rączka.** Do wyboru są: prosta, łopatka, z noskiem, z kółkiem na palec i z poprzeczką. Wszystkie pasują do tej samej obudowy. Chwyt może być gładki, z rowkami w poprzek albo z moletowaniem krzyżowym, zawsze po obu stronach.

**Oś.** Program dobiera ją do przyssawki, ale możesz wymusić 3, 4 albo 5 mm. Razem z nią zmienia się grubość policzków, rączki i obudowy.

| Przyssawka | Oś | Śruba | Pręt lub gwóźdź uciąć na | Skok | Długość rączki |
|---|---|---|---|---|---|
| 30 mm | 3 mm | M3 × 25 | 16,5 mm | 1,5 mm | 34 mm |
| 40 mm | 3 mm | M3 × 30 | 20,5 mm | 2 mm | 41 mm |
| 50 mm | 4 mm | M4 × 30 | 22,5 mm | 2,5 mm | 50 mm |
| 60 mm | 4 mm | M4 × 30 | 22,5 mm | 3 mm | 59 mm |
| 80 mm | 4 mm | M4 × 35 | 28,5 mm | 4 mm | 77 mm |
| 100 mm | 5 mm | M5 × 40 | 30 mm | 4 mm | 95 mm |

- Śruba przechodzi na wylot i ma nakrętkę samohamowną.
- Pręt albo gwóźdź wciskasz z jednej strony. Drugi policzek ma dno, więc pręt nie wypadnie, i otworek 1,5 mm do wybicia. Jeśli po wydruku wchodzi luźno, wklej go kroplą kleju po stronie policzka; trzpień ma się obracać.
- Oś 4 mm mieści się od średnicy 33 mm, a 5 mm od 39 mm.

Złożenie:

1. Połóż tarczę na stole i nałóż obudowę na trzpień.
2. Nasuń dźwignię tak, żeby rączka stała pionowo, a trzpień był między policzkami.
3. Włóż oś przez dźwignię i trzpień. Śrubę dokręć lekko: dźwignia ma się swobodnie obracać.
4. Zwilż tarczę, dociśnij do szyby i opuść rączkę. Pod koniec lekko przeskoczy i zostanie.
5. Żeby zdjąć, podnieś rączkę i pociągnij za języczek.

Linkę, hak albo śrubę M6 zaczep o ucho z boku obudowy, a nie o rączkę.

Zestaw sprawdzono tylko w programie: wszystkie rączki obracają się bez kolizji, a oś przechodzi przez trzpień i policzki. **Nikt go jeszcze nie złożył.** Dlatego najpierw wydrukuj obudowę i jedną rączkę i przymierz do nich oś.

## Szlifowanie spodu

Tak robi autor dodatku. Jego wcześniejsze przyssawki z TPU, o średnicy tylko 3 cm, po wyszlifowaniu na drobnym papierze podnosiły kawałek blachy stalowej grubości 2,4 mm i boku około 20 cm.

To pasuje do obliczeń. Kwadrat 20 × 20 cm z takiej blachy waży 0,75 kg. Jednej przyssawce 30 mm wystarczy do tego podciśnienie około 12 kPa, a program zakłada 30 kPa.

1. W polu **Spód po druku** zostaw „szlifowany papierem”. Pod tarczą przybędzie 0,2 mm materiału do starcia.
2. Połóż drobny papier ścierny na szybie, żeby spód został płaski.
3. Szlifuj równo, aż zniknie faktura płyty i ślady ścieżek. Nie dociskaj samego środka, bo brzeg przestanie przylegać.
4. Umyj i osusz przyssawkę. Pył na brzegu też przepuszcza powietrze.

Gradacji papieru autor nie zapisał. Jeśli drukujesz na gładkiej płycie, wybierz „prosto z gładkiej płyty” i pomiń szlifowanie.

## Druk

| | Tarcza z TPU | Obudowa i dźwignia |
|---|---|---|
| Płyta | teksturowana, jeśli szlifujesz spód; bez szlifowania **gładka** i umyta | dowolna |
| Ułożenie | spodem na stole | wierzchem na stole; plik jest już odwrócony |
| Wypełnienie | 100%, wzór koncentryczny | 40% lub więcej, cztery obrysy |
| Szew | losowy, żeby początki pętli nie utworzyły rowka | dowolny |
| Podpory | żadne | żadne |

Na gładkiej płycie TPU potrafi się przykleić na stałe. Rozprowadź cieniutką warstwę kleju w sztyfcie; gruba popsuje powierzchnię.

Miększe TPU 85A powinno trzymać lepiej niż 95A, bo łatwiej układa się na nierównościach. Wymaga dyszy 0,6 mm, jeśli to Bambu TPU 85A.

## Pierwsza próba

Gotowe pliki są w folderze `przyklady`: `13_Przyssawki_TPU` (ucho 50 mm, uchwyt na rurkę 4,75 mm, przyłącze 50 mm z rowkiem na E12, niska 30 mm z rowkiem na E5 i tarcza dźwigni), `13_Przyssawki_niskie_rurka_4_mm` (trzy otwory do porównania) oraz `13_Przyssawki_czesci_sztywne` (obudowa 50 mm i pięć rączek na śrubę M4; niepotrzebne usuń przed krojeniem). Nie zawierają ustawień drukarki, więc nastaw je według tabeli wyżej.

1. Wydrukuj przyssawkę z uchem 50 mm.
2. Obejrzyj spód pod światło. Szpary między ścieżkami oznaczają za mały przepływ albo za wysoko ustawioną dyszę. Potem go wyszlifuj.
3. Zwilż ją, dociśnij do czystej szyby i pociągnij wagą haczykową. Zapisz siłę, przy której puściła.
4. Powieś połowę tego ciężaru i sprawdź po dobie.
5. Wynik zapisz w oknie **Próbki technologiczne**, w zakładce **Zapis wyników**, jako „Inna wielkość”.

## Skąd liczby

`F = p · π · R²`, gdzie `R` to promień wewnątrz wargi. Schmalz, producent przyssawek przemysłowych, zaleca współczynnik bezpieczeństwa co najmniej 2, dlatego „ciężar na próbę” to połowa siły. Dotyczy ona ciągnięcia prostopadle do powierzchni. Na pionowej szybie przyssawka się ześlizguje i trzyma wyraźnie mniej. Odnośniki są w [źródłach](ZRODLA.md).
