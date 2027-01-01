# Historia zmian

## 4.0 — 1.01.2027

Numer 4.0, bo dochodzi dokumentacja modelu i wspólny układ panelu. Uszczelki, rowki i obliczenia są takie same jak w 3.7.

- **Dokumentacja…** Nowy przycisk na dole panelu opisuje utworzoną uszczelkę albo przyssawkę z mechanizmem: rysunek złożeniowy z numerami części i ich listą, widok rozstrzelony, wnętrze w przekroju, wymiary, wzory ze źródłami i uwagi przed drukiem. Zapiszesz ją w PDF albo w jednym pliku HTML. Karta techniczna i zapis do druku działają jak dotąd.
- **Listy z rysunkami.** Przy każdym przypadku doboru i przy każdym rodzaju uszczelki jest jej przekrój, a przy uszczelkach płaskich widok z góry. Rysunki powstają z tych samych funkcji co bryły. Bez rysunku zostaje tylko uszczelka z konturu modelu, bo jej kształt zależy od wskazanej ściany.
- **Co robi to ustawienie?** Pasek nad wynikiem kontroli opisuje pole, na którym stoi mysz albo kursor. Działa także przy wyłączonych dymkach i daje się zwinąć.
- **Przełącznik Prosty | Zaawansowany** i nagłówki kroków wyglądają i działają tak samo jak w pozostałych dodatkach.
- **Główny przycisk** stoi pierwszy i ma całą szerokość panelu, a **Nowa**, **Zapisz do druku…** i **Dokumentacja…** są pod nim.
- Sprawdzono w FreeCAD 26.3 pod Linuksem, w oknie na wirtualnym ekranie. Nie sprawdzono w Windows, we Flatpaku ani w starszych wersjach FreeCAD. Niczego nie wydrukowano.

## 3.7 — 1.01.2027

- **Korek z gwintem w miejsce dławika.** Gwinty PG7–PG29, M12–M32 × 1,5, G 3/8, G 1/2, G 3/4 albo własny metryczny. W trybie prostym to przypadek „Otwór po dławiku: korek z gwintem”.
- Trzy wersje: **rozcięty**, zakładany na przewód z boku bez zdejmowania wtyczki, **pełny** i **z otworem bez rozcięcia**. Średnicę otworu podajesz według przewodu.
- Przewód skręca w rowku łba. Korek PG7 z przewodem 4 mm wystaje ze ścianki 5,6 mm, a z przewodem 3 mm 4,4 mm. Można też wyprowadzić przewód na wprost.
- Łeb sześciokątny albo moletowany, możliwie niski. Stożek pod nim wciska się w brzeg otworu.
- Zwoje zaczynają się w przypadkowym miejscu, więc rowek może po dokręceniu patrzeć w górę. Poprawia to pole **Obrót rowka**.
- Rysunek pokazuje korek w ściance razem z przewodem oraz łeb od zewnątrz.
- Przykład 14: korki PG7 i PG9 do stacji bazowej RTK, z plikami 3MF do druku. Nikt ich jeszcze nie wydrukował.

## 3.6 — 31.12.2026

- Po angielsku i rosyjsku obok polskiej nazwy jest dopisek, co dodatek robi: **Uszczelki (Seals and Gaskets)**. Widać go na liście środowisk, w menu i na stronie projektu. Po polsku nazwa jest bez zmian.
- Uszczelki są takie same jak w 3.5.

## 3.5 — 31.12.2026

- **Panel zawsze otwiera się na pełną wysokość okna po prawej**, na zakładce obok „Zadań”. Wcześniej pusty panel „Zadania” zabierał miejsce i dodatek kulił się w dolnym rogu.
- Wygląd jest wspólny dla wszystkich dodatków SQ2KRR: ten sam nagłówek z przyciskami „?”, „◐” (wygląd), flagą i „☰”, te same kolory pól, list i przycisków.
- Przycisk „◐” daje cztery ustawienia: Auto (jak FreeCAD), Jasny, Ciemny i Wysoki kontrast. Wybór działa od razu we wszystkich dodatkach. Auto rozpoznaje teraz ciemny motyw FreeCAD, więc znikły białe pola na ciemnym tle.
- Szerokość panelu jest zapamiętywana i wspólna. Panel odpięty lub przeniesiony zostaje tam, gdzie go położysz.

## 3.4 — 31.12.2026

- **Przycisk języka z flagą w nagłówku panelu.** Do wyboru: Auto (jak FreeCAD), polski, angielski i rosyjski. Wygląda tak samo we wszystkich dodatkach SQ2KRR.
- Wybór języka jest wspólny: zmiana w jednym dodatku działa w pozostałych. Program proponuje ponowne uruchomienie FreeCAD, żeby cały interfejs zmienił się naraz.

## 3.3 — 30.12.2026

- **Cały mechanizm napinający przyssawkę.** Dźwignia nie ciągnie już za miękki trzpień z TPU, tylko za sztywne cięgno, które łapie tarczę za główkę. Z obliczeń wynika, że trzpień z TPU rozciągał się i zabierał od jednej czwartej do ponad połowy skoku.
- **Regulacja skoku pokrętłem.** Pięć nastaw, a przy przyssawkach poniżej 34 mm trzy. Przyssawka 50 mm dostaje skok od 2 do 5 mm zamiast stałych 2,5 mm. Zmieniasz go bez narzędzi.
- Panel dodaje i usuwa części mechanizmu sam, gdy zmienisz trzpień albo regulację. Rysunek pokazuje cały mechanizm w przekroju.
- W opisie przyssawek jest rozrysowany mechanizm, kolejność składania i wyjaśnienie, kiedy większy skok pomaga.
- Projekty z wcześniejszych wersji otwierają się bez zmian. Nowe części dostaną po wybraniu sztywnego cięgna w polu **Trzpień**.

## 3.2 — 30.12.2026

- **O-ring** jest pierwszy na liście. Podajesz wymiary z opakowania, na przykład 40 × 3, albo średnicę zewnętrzną zużytego pierścienia. Program podaje też rowek, który do niego pasuje. Szukanie znajduje go także po wpisaniu „oring”.
- O-ring w płaskim rowku ma lekko ścięty spód, więc mocniej trzyma się stołu. Zgniot liczony jest od wysokości po ścięciu.
- **Dźwignia przyssawki**: pięć kształtów rączki (prosta, łopatka, z noskiem, z kółkiem na palec, z poprzeczką), gładka albo z moletowaniem w poprzek lub krzyżowym.
- Oś dźwigni 3, 4 albo 5 mm: śruba z nakrętką albo wciskany pręt lub gwóźdź. Program podaje długość śruby i cięcia pręta.
- Oś, skok i rączka rosną ze średnicą przyssawki. Dźwignia pasuje teraz już do przyssawki 30 mm.
- **Przyssawki na rurkę** mają nad płytką daszek i rowek na pierścień E (DIN 6799) albo seger (DIN 471). Program podaje średnicę otworu w płytce i rozmiar pierścienia.
- Rysunek w panelu pokazuje rączkę z boku i z przodu, a przy mocowaniu także płytkę i pierścień.
- Projekty z wersji 3.1 otwierają się bez zmian. Wyjątek: dźwignia z osią inną niż 4 mm dostaje policzki i obudowę dobrane do osi, więc wydrukuj wszystkie jej części od nowa.

## 3.1 — 30.12.2026

- Interfejs po angielsku i rosyjsku: panel, okna, komunikaty, rysunki i karta techniczna. Dodatek bierze język z FreeCAD, a w menu **Uszczelki → Język / Language** możesz wybrać inny. Projekty z wcześniejszych wersji otwierają się bez zmian w każdym języku.
- Niska przyssawka z rurką wciskaną z boku, do niskoprofilowego chwytaka. Z rurką 4 mm i tarczą 30 mm ma 6,8 mm wysokości.
- Przyssawki: nowe pole **Spód po druku**. „Szlifowany papierem” dodaje pod spodem 0,2 mm zapasu do starcia, więc brzeg zachowuje grubość. Przesuwają się też ucho, dźwignia i rowki podciśnienia.
- Poprawiona rada: gładka płyta nie jest konieczna. Wydruk z płyty teksturowanej wystarczy wyszlifować na drobnym papierze.
- Opis przyssawek ma rozdział o szlifowaniu i wynik wcześniejszych prób autora.

## 3.0 — 30.12.2026

Pełny numer w górę, bo zmienia się obsługa panelu i dochodzi nowa rodzina wyrobów.

### Dodano
- **Przyssawki**: płaska, dzwonowa i mieszkowa z pięcioma zakończeniami. Ucho do ciągnięcia, uchwyt na wężyk lub rurkę, dźwignia, przyłącze podciśnienia i grzybek w otwór. Wspólny szereg wymiarów, wszystko bez podpór.
- Zestaw z dźwignią: obudowa i dźwignia ze sztywnego materiału oraz miejsce na śrubę. Części zmieniają się razem z przyssawką.
- Typowe średnice rurek i wężyków, w tym przewód hamulcowy 4,75 mm.
- Kapturek na rurkę, korek do rury i V-ring na wałek.
- Dobór z pomiarów: prostokątny rowek w pokrywie, podkładka, koniec rurki, obracający się wałek i przyssawka. Razem dziesięć przypadków.
- Panel mówi, czy potrzebne są podpory, i podpowiada, jak ich uniknąć. **Drukuj na płasko** przestawia uszczelkę, gdy to wystarczy.
- **Zapisz do druku…** na dole panelu, także przed utworzeniem bryły.
- Filament Professional LAB TPU 95A z danymi producenta. Program pamięta ostatnio wybrany filament.

### Zmieniono
- Panel działa jak w Generatorze Pudełek i Modelarstwie: tryby **Prosty** i **Zaawansowany**, szukanie ustawień, przełącznik podpowiedzi **?**, **Wygląd** i **Menu**. Instrukcja jest teraz w menu.
- W trybie prostym uszczelka dobiera się sama po zmianie pomiaru.
- Obiekt pamięta pomiary, z których powstał.
- Liczba spoza zakresu staje się najbliższą dozwoloną, z wyjaśnieniem.
- Membrana leży na spodzie obrzeża i nie potrzebuje podpór. Membrany z dawnych projektów się nie zmieniają.
- Rysunek przepustów, zaślepek i osłon pokazuje cały przekrój, a nie połowę.

### Poprawiono
- Zmiana rodzaju przepustu, zaślepki, membrany albo mieszka w istniejącym obiekcie zmienia jego kształt. Dotąd zostawała stara bryła.
- Wąski i wysoki kapturek dostaje w ustawieniach druku obrzeże.
- Konfiguracja PrusaSlicera ustawia wysokość pierwszej warstwy. Dotąd wychodziło 0,35 mm i niskie pierścienie były za wysokie.
- Test przykładów w wersji 2.1 odrzucał pliki 2.0, choć były poprawne.

## 2.1 — 30.12.2026

- Dodatek można zainstalować i aktualizować z menedżera dodatków FreeCAD. Adres repozytorium podajesz raz w ustawieniach menedżera.

## Dokumentacja – 30.12.2026

- Nowy opis druku z TPU i rozwiązywania problemów: `dokumentacja/DRUK_TPU.md`.
- Nowy profil do prób dla zwykłego TPU 95A: `profile_druku/TPU_95A_zwykle_dysza_0.4-1.0`. Kod dodatku bez zmian.

## 2.0 – 2026-12-29

Pełny numer w górę, bo dochodzi nowy sposób pracy: od pomiarów do uszczelki.

### Dodano
- **Dobór z pomiarów**: pięć przypadków (czapka na szyjce z rowkiem, wałek w otworze z rowkiem, rowek w pokrywie, krawędź blachy, przewód przez ściankę).
- Przekrój **Warga pod czapkę**: warga leży wzdłuż osi, drukuje się bez podpór w położeniu roboczym i mieści w rowku od 1,7 mm. Układy: jedna, dwie, trzy, dwie rozchylone. Program liczy ugięcie, odkształcenie i docisk.
- Nakładka na krawędź: garb z boku, warga na górze, warga z boku, sama osłona krawędzi.
- Kształt „odcinek prosty”: taśma do przycięcia. W ustawieniach druku zawsze ma obrzeże, bo wysoki, prosty profil łatwo się przewraca.
- Przepust do przycięcia (stożek ze stopni) i zaślepka otworu.
- Docisk na całym obwodzie, także dla O-ringu.
- API: `przypadki_doboru`, `dobierz`.

### Poprawiono
- Pierścienie na wałek i do otworu: liczba obrysów i obrzeże wynikały z niewłaściwego wymiaru przekroju.
- Pierścień promieniowy staje na szerszej stronie. Dotąd kontrola druku zakładała odwrócenie, którego bryła nie miała.
- Przekrój, który stoi sam, nie jest odwracany, jeśli po odwróceniu wymagałby podpór.
- Grubość pochyłej ścianki jest mierzona poziomo, tak jak widzi ją program tnący.
- Dokumenty ze starszych wersji dostają nowe rodzaje i kształty na listach wyboru.

## 1.1 — 29.12.2026

Panel ustawień otwiera się w czytelnym rozmiarze po prawej stronie; nie zmienia położenia pozostałych paneli.

## 1.0 – 2026-12-27

Pełne przejście z 0.1.0 na 1.0, bo dodatek działa inaczej: obiekty są parametryczne, a stare bryły nie.

### Zmieniono
- Kod napisany od nowa; powody w `dokumentacja/AUDYT_0.1.0.md`.
- Dokładne łuki zamiast wielokątów. Wymiary bryły równe wpisanym.

### Dodano
- 25 przekrojów, 8 uszczelek płaskich, przepust, membrana, mieszek, własne przekroje ze szkicu, DXF i SVG.
- Dopasowanie do ściany, krawędzi, szkicu, wałka, otworu i istniejącego rowka.
- Rowki w czterech kształtach, wycinanie bez niszczenia oryginału, gniazdo przepustu, tuleje dystansowe, podgląd złożenia.
- Druk na płasko i wywijanie z analizą odkształceń.
- Obliczenia ze wzorami i źródłami, kontrola drukowalności, 12 profili materiałów.
- Projekt 3MF dla Bambu Lab X2D, profile druku, STEP, STL, 3MF, karta PDF, SVG, TechDraw.
- 12 zestawów próbek, dwa przyrządy i zapis wyników w profilu materiału.
- API dla innych dodatków, 10 przykładów, testy automatyczne.

### Czego nie przeniesiono
- Nic nie usunięto z funkcji 0.1.0. Dokumenty z tej wersji otwierają się jako zwykłe bryły.
