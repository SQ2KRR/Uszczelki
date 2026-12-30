# Przyssawki

Wszystkie przyssawki mają tę samą czaszę i tę samą szyjkę. Zmienia się tylko zakończenie. Żadna nie potrzebuje podpór.

![Przyssawki, model CAD](obrazy/przyssawki.png)

> **Nikt jeszcze nie zmierzył, ile trzymają.** Siła w programie wynika z samego ciśnienia i pola. Wydruk FDM powoli przepuszcza powietrze. Nie wieszaj niczego nad ludźmi ani niczego, co przy upadku się rozbije.

## Którą wybrać

| Chcesz | Zakończenie | Czasza |
|---|---|---|
| podnieść szybkę, pokrywę albo płytkę | ucho do ciągnięcia | płaska |
| przymocować wężyk albo przewód hamulcowy do szyby | uchwyt na wężyk lub rurkę | płaska |
| zostawić ją na dłużej bez pompki | dźwignia | płaska |
| wysysać powietrze pompką albo strzykawką | przyłącze podciśnienia | płaska, a na wypukłym dzwonowa |
| wcisnąć nóżkę albo przyssawkę we własną część | grzybek w otwór | płaska |

Czaszę dobiera powierzchnia: **gładka i płaska** dostaje płaską tarczę, **lekko wypukła** dzwon, a **różna wysokość** mieszek. Dzwon i mieszek mają w środku dużo powietrza, więc naprawdę działają dopiero z pompką. Na tynku, drewnie i chropowatym plastiku nie będzie trzymać żadna.

## Dlaczego płaska tarcza

Zwykła przyssawka jest miseczką. W druku jej strop wisiałby w powietrzu, a podpory zostawiłyby ślady tam, gdzie ma być szczelnie. Płaska tarcza leży na stole całą powierzchnią i przejmuje jego gładkość. Podciśnienie powstaje dopiero wtedy, gdy ucho albo dźwignia uniesie jej środek.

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
- **Przyłącze** to gniazdo, w które wsuwasz rurkę albo wężyk. Trzy zadziory uszczelniają ją z zewnątrz, dlatego pasuje i miękki wężyk, i metalowa rurka. Rowek na szyjce mieści opaskę zaciskową 2,5 mm.

Gniazdo jest tylko na podciśnienie. Nie podłączaj do niego sprężonego powietrza, paliwa ani płynu hamulcowego.

## Przyssawka z dźwignią

Zestaw to tarcza z TPU, obudowa i dźwignia ze sztywnego materiału oraz śruba M4 z nakrętką samohamowną. Długość śruby podaje panel; dla średnicy 50 mm jest to M4 × 30.

1. Połóż tarczę na stole i nałóż obudowę na trzpień.
2. Nasuń dźwignię tak, żeby rączka stała pionowo, a trzpień był między policzkami.
3. Włóż śrubę przez dźwignię i trzpień. Dokręć ją lekko: dźwignia ma się swobodnie obracać.
4. Zwilż tarczę, dociśnij do szyby i opuść rączkę. Pod koniec lekko przeskoczy i zostanie.
5. Żeby zdjąć, podnieś rączkę i pociągnij za języczek.

Linkę, hak albo śrubę M6 zaczep o ucho z boku obudowy, a nie o rączkę.

Zestaw sprawdzono tylko w programie: obrót rączki co 10° bez kolizji, śruba przechodzi przez trzpień i policzki. **Nikt go jeszcze nie złożył.** Dlatego najpierw wydrukuj obudowę i dźwignię, bo są szybkie, i przymierz do nich śrubę.

## Druk

| | Tarcza z TPU | Obudowa i dźwignia |
|---|---|---|
| Płyta | **gładka**, umyta; faktura PEI przepuszcza powietrze | dowolna |
| Ułożenie | spodem na stole | wierzchem na stole; plik jest już odwrócony |
| Wypełnienie | 100%, wzór koncentryczny | 40% lub więcej, cztery obrysy |
| Szew | losowy, żeby początki pętli nie utworzyły rowka | dowolny |
| Podpory | żadne | żadne |

Na gładkiej płycie TPU potrafi się przykleić na stałe. Rozprowadź cieniutką warstwę kleju w sztyfcie; gruba popsuje powierzchnię.

Miększe TPU 85A powinno trzymać lepiej niż 95A, bo łatwiej układa się na nierównościach. Wymaga dyszy 0,6 mm, jeśli to Bambu TPU 85A.

## Pierwsza próba

Gotowe pliki są w folderze `przyklady`: `13_Przyssawki_TPU` (ucho 50 mm, uchwyt na rurkę 4,75 mm i tarcza dźwigni) oraz `13_Przyssawki_czesci_sztywne` (obudowa i dźwignia). Nie zawierają ustawień drukarki, więc nastaw je według tabeli wyżej.

1. Wydrukuj przyssawkę z uchem 50 mm.
2. Obejrzyj spód pod światło. Szpary między ścieżkami oznaczają za mały przepływ albo za wysoko ustawioną dyszę.
3. Zwilż ją, dociśnij do czystej szyby i pociągnij wagą haczykową. Zapisz siłę, przy której puściła.
4. Powieś połowę tego ciężaru i sprawdź po dobie.
5. Wynik zapisz w oknie **Próbki technologiczne**, w zakładce **Zapis wyników**, jako „Inna wielkość”.

## Skąd liczby

`F = p · π · R²`, gdzie `R` to promień wewnątrz wargi. Schmalz, producent przyssawek przemysłowych, zaleca współczynnik bezpieczeństwa co najmniej 2, dlatego „ciężar na próbę” to połowa siły. Dotyczy ona ciągnięcia prostopadle do powierzchni. Na pionowej szybie przyssawka się ześlizguje i trzyma wyraźnie mniej. Odnośniki są w [źródłach](ZRODLA.md).
