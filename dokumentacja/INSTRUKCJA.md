# Uszczelki 4.0 – instrukcja

Dodatek do FreeCAD 1.1 i nowszych. Projektuje uszczelki i przyssawki drukowane z TPU i TPE, rowki dla nich oraz próbki technologiczne. Działa bez internetu.

> **Uszczelka z drukarki nie zastępuje fabrycznej.** Nie stosuj jej w instalacjach gazowych i LPG, w hydraulice wysokociśnieniowej, w hamulcach, w urządzeniach medycznych ani tam, gdzie przeciek zagraża ludziom. Szczelność, odporność na ciśnienie i trwałość pokazuje dopiero próba.

## 1. Instalacja

1. W konsoli Pythona FreeCAD (Widok → Panele → Konsola Pythona) wpisz `App.getUserAppDataDir()`. Program pokaże folder danych, właściwy także dla Flatpaka, AppImage i Windows.
2. Rozpakuj paczkę do podfolderu `Mod` w tym miejscu. Ma powstać `Mod/Uszczelki/InitGui.py`.
3. Jeśli masz wersję 0.1.0, najpierw usuń stary folder `Uszczelki`. Nie rozpakowuj nowej wersji na starą.
4. Uruchom FreeCAD ponownie i wybierz środowisko pracy **Uszczelki**. Panel otworzy się sam.

Typowe położenie w Linux Mint: `~/.local/share/FreeCAD/v1-1/Mod`, w Windows: `%APPDATA%\FreeCAD\v1-1\Mod`.

### Język

Dodatek działa po polsku, angielsku i rosyjsku. Bierze język z ustawień FreeCAD, a przy innych językach pokazuje angielski. Stały wybór: menu **Uszczelki → Język / Language**, potem ponowne uruchomienie FreeCAD. Nazwy właściwości w zakładce Dane i instrukcja zostają po polsku.

## 2. Pierwsza uszczelka

![Panel](obrazy/panel.png)

Tryb **Prosty** ma dwa kroki:

1. **Co uszczelniasz** – wybierz przypadek i wpisz wymiary z suwmiarki. Uszczelka dobiera się sama po każdej zmianie.
2. **Materiał i dysza** – wybierz filament. Program zapamięta go na następny raz.

Pod spodem widać, czy wydruk obejdzie się bez podpór, a niżej uwagi: ■ błąd, ▲ ostrzeżenie, ○ informacja. **Zapisz do druku…** zapisuje plik 3MF, a **Utwórz uszczelkę** dodaje bryłę do dokumentu. Od tej chwili każda zmiana w panelu ją przelicza.

Tryb **Zaawansowany** pokazuje wszystkie rodzaje i wymiary, rowki, obliczenia, eksport i dokumentację. Tu dobór z pomiarów czeka na przycisk **Dobierz uszczelkę**, żeby nie nadpisać ręcznych poprawek. Po powrocie do trybu prostego program powie, co zostało zmienione ręcznie.

Góra panelu działa tak samo jak w Generatorze Pudełek i Modelarstwie:

| Element | Działanie |
|---|---|
| **?** | włącza i wyłącza podpowiedzi po najechaniu myszą |
| **Wygląd** | przełącza panel między jasnym i ciemnym |
| **Menu** | nowa uszczelka, gotowe zastosowania, próbki, materiały, instrukcja |
| **Szukaj** | znajduje pole, rodzaj uszczelki albo polecenie i od razu je otwiera; wielkość liter, ogonki i łączniki nie mają znaczenia |

Do wcześniejszej uszczelki wrócisz podwójnym kliknięciem w drzewie; wrócą też pomiary, z których powstała. **Nowa** zaczyna kolejną, a poprzednia zostaje w dokumencie. Kółko myszy przewija panel i nigdy nie zmienia wartości. Liczbę spoza zakresu program zamienia na najbliższą dozwoloną i mówi o tym.

Cztery widoki pod rysunkiem zmieniają też położenie bryły w modelu:

| Widok | Co pokazuje |
|---|---|
| Przekrój | uszczelkę luzem i zwymiarowany przekrój |
| Złożenie | uszczelkę w rowku, z częścią współpracującą |
| Na stole | położenie do druku, warstwy i nawisy |
| Wywijanie | wersję drukowaną płasko i przekrój po wywinięciu |

### Co zmierzyć

| Przypadek | Pomiary |
|---|---|
| O-ring – zwykły okrągły pierścień | średnica i grubość sznura, na przykład 40 × 3; zużyty zmierz z zewnątrz |
| Czapka lub osłona na szyjce z rowkiem | dno rowka, szyjka obok rowka, wnętrze czapki, szerokość rowka |
| Wałek lub rura w otworze z rowkiem | wałek, otwór, dno rowka w otworze, szerokość rowka |
| Okrągły rowek w płaskiej pokrywie | obie średnice rowka, głębokość, szczelina między częściami |
| Prostokątny rowek w pokrywie | długość i szerokość między zewnętrznymi ściankami, promień naroża, szerokość i głębokość rowka |
| Płaska podkładka pod śrubę lub złącze | otwór, średnica zewnętrzna, grubość |
| Nakładka na krawędź blachy | grubość blachy z lakierem, głębokość osadzenia, długość |
| Przewód przez ściankę | otwór, grubość ścianki, przewód |
| Otwór po dławiku: korek z gwintem | gwint z opisu dławika albo średnica na zwojach, a do korka na przewód także przewód |
| Koniec rurki: kapturek lub korek | średnica zewnętrzna, a do korka także grubość ścianki |
| Obracający się wałek przy ściance | średnica wałka |
| Przyssawka | średnica, rodzaj powierzchni, sposób wykończenia spodu, a zależnie od zakończenia rurka, płytka albo regulacja skoku, rączka i oś dźwigni; więcej w opisie [Przyssawki](PRZYSSAWKI.md) |

### Które kształty warto drukować

Dobór w trybie prostym używa tylko kształtów, które drukują się bez podpór:

| Zadanie | Kształt | Dlaczego |
|---|---|---|
| Nasuwana czapka, osłona anteny | warga pod czapkę | ugina się, zamiast zgniatać; mieści się w wąskim rowku |
| Pokrywa z rowkiem | profil D | szeroka podstawa trzyma się stołu, a łuk potrzebuje małego docisku |
| Cienka, miękka pokrywa | profil komorowy | najmniejszy docisk, ale potrzebuje większego rowka |
| Śruba, złącze, kołnierz | płaska podkładka z wypukłą linią | linia skupia nacisk, więc wystarczy słabsze dokręcenie |
| Krawędź blachy | profil U z zadziorami i garbem | trzyma się bez kleju |
| Przewód przez ściankę | przepust, a przy nieznanej średnicy stożek do przycięcia | jeden stożek pasuje do kilku przewodów |
| Otwór po dławiku, przed którym jest mało miejsca | korek z gwintem | przewód skręca w łbie, więc wystaje tylko kilka milimetrów |
| Koło lub silnik na wałku | V-ring | osłania łożysko i nie wymaga rowka |

O-ring lepiej kupić, jeśli rowek pasuje do sznura ze sklepu. Drukowany z TPU 95A jest dużo twardszy od gumowego. Program podpowiada pasujący rozmiar.

Jeśli mimo to go drukujesz, zostaw spód „lekko ścięty”. Pełny okrąg dotyka stołu tylko linią i lubi się odkleić.

### Gdy potrzebne są podpory

Podpory z TPU zrastają się z uszczelką i psują jej powierzchnię. Kiedy wybrany kształt w obecnym ułożeniu ich wymaga, panel pisze **Potrzebne podpory** i podpowiada, co zmienić. Przycisk **Drukuj na płasko** pojawia się, gdy pomoże samo ułożenie: drukujesz pierścień płasko i wywijasz go po druku.

Podpór z drugiego materiału program nie ustawia. Nie sprawdzono, który materiał odchodzi od TPU na X2D czysto.

### Gdy czapka wchodzi za ciasno

Lity pierścień z TPU prawie się nie ściska: w rowku 2,3 mm drukowany O-ring naciska kilkadziesiąt razy mocniej niż warga. Wybierz **warga (miękka)**. Warga tylko się ugina.

![Warga pod czapkę](obrazy/warga_w_rowku.svg)

- **Która strona:** ta, która leżała na stole, idzie w głąb osłony. Otwarta szczelina patrzy na zewnątrz. Czapka wsuwa się wtedy po wardze gładko, a woda z zewnątrz dociska wargę.
- **Za lekko albo za ciężko:** zmień **Docisk**. Lekki ugina wargę o około 0,3 mm, normalny o 0,4 mm, mocny o ponad 0,5 mm.
- **Dwie wargi** potrzebują rowka od około 4 mm. **Rozchylone** działają w obie strony i pasują dowolną stroną.
- **Druk:** suchy filament, warstwa z doboru (0,15 mm), bez podpór. Warga to jedna ścieżka, więc obejrzyj ją pod światło. Odrobina smaru silikonowego ułatwia nasuwanie i wypełnia ślad szwu.

## 3. Dopasowanie do modelu

Zaznacz element w widoku 3D i naciśnij **Z zaznaczenia**:

- **płaska ściana** – uszczelka biegnie po jej obrysie; program omija otwory na śruby i podaje odsunięcie od krawędzi,
- **krawędzie albo szkic** – uszczelka biegnie po zamkniętym konturze,
- **wałek albo otwór** – średnica i sposób zabudowy przechodzą do pól; dla przepustu także grubość ścianki,
- **dno rowka** (przycisk **Istniejący rowek**) – program mierzy głębokość i szerokość, a potem liczy zgniot.

Uszczelka idzie za modelem. Po zmianie pokrywy przelicza się razem z nią. Otwory, których uszczelka ma nie uwzględniać, wpisz w polu **Pomijane otwory**, np. `1; 3`. Numery pokazuje rysunek uszczelki płaskiej.

Ostre naroże wymaga promienia większego niż połowa szerokości przekroju. Jeśli promień jest za mały, program napisze, ile brakuje.

## 4. Rowek i złożenie

![Uszczelka w rowku obudowy](obrazy/obudowa.png)

1. Ustaw **Sposób zabudowy** i **Zgniot** w sekcji **Montaż**. Wymiary rowka liczą się same.
2. W sekcji **Rowek** wybierz kształt dna i fazy.
3. Zaznacz obudowę, pokrywę albo wałek i naciśnij **Wytnij w zaznaczonej części**.

Oryginalna część zostaje w drzewie bez zmian. Wycięcie usuniesz klawiszem Delete albo cofniesz przez Ctrl+Z. Zmiana uszczelki zmienia także rowek.

**Pokaż złożenie w modelu** dodaje wycinki obu części z odsłoniętą ćwiartką.

![Wycinek złożenia](obrazy/wycinek.png)

Żółta strefa na rysunku to materiał, który musi się odkształcić. Program jej nie wygina, bo nie symuluje materiału.

## 5. Druk na płasko i wywijanie

Pierścień na wałek można wydrukować podstawą na stole, a potem wywinąć o 90°. Warstwy leżą wtedy korzystniej, a wargi nie potrzebują podpór.

![Wywijanie](obrazy/wywijanie.svg)

1. Wybierz zabudowę **na wałku** albo **w otworze** i zaznacz **Bez rowka**, jeśli podstawa ma leżeć na gładkim wałku.
2. Przejdź do widoku **Wywijanie**. Kolor brzegu pokazuje, które włókna się rozciągną, a które ścisną.
3. Przeczytaj uwagi. Pierścień po obrocie zawsze chce wrócić; program podaje naciąg, przy którym nacisk podstawy powinien go zatrzymać.
4. **Porównaj przed i po wywinięciu** stawia obie postacie obok siebie.
5. Wydrukuj zestaw próbek **Pierścienie do wywijania** i sprawdź wynik na wałku C0.

To model geometryczny z liniową sprężystością, a nie symulacja mechaniczna. Nie obejmuje pełzania, tarcia ani rozwarstwienia. Małe średnice przy grubym przekroju wymagają prób.

## 6. Materiały

**Biblioteka materiałów** zawiera 13 profili: jedenaście z danymi producentów i dwa puste do wypełnienia. Puste pole oznacza brak danych u producenta. Program go nie zgaduje i nie wylicza modułu z twardości Shore: cztery karty materiałów 95A podają moduły od 9 do 34 MPa.

Profil wbudowany skopiuj, żeby go zmienić. Własne profile leżą poza folderem dodatku, więc aktualizacja ich nie usuwa. Można je zapisać do pliku i wczytać na innym komputerze.

## 7. Struktura wewnętrzna

| Struktura | Gdzie powstaje | Kiedy wybrać |
|---|---|---|
| szczelna | ustawienia druku: same obrysy wzdłuż uszczelki | domyślnie |
| komorowa | geometria: wybierz przekrój z komorą | mały docisk, cienka pokrywa |
| miękka z wypełnieniem | ustawienia druku: powłoka i rzadkie wypełnienie | gdy ważniejsza jest miękkość niż szczelność |
| wzmocniona | ustawienia druku i przycisk **Wzmocnij przekrój** | częsty montaż |
| hybrydowa | osobny obszar w pliku 3MF | sztywna podstawa, miękka reszta |

Rzadkie wypełnienie to nie pianka: pustki są duże i połączone, więc po uszkodzeniu powłoki przeciekają. Zamknięta komora ściśnięta bez odpowietrzenia działa jak poduszka powietrzna; **Odpowietrzenia** dodasz w trybie zaawansowanym.

## 8. Druk

### Bambu Lab X2D i Bambu Studio

**Zapisz do druku…** na dole panelu zapisuje wszystko, czego potrzebujesz: uszczelkę z ustawieniami, a dla przyssawki z dźwignią także drugi plik ze sztywnymi częściami. Pozostałe formaty są w sekcji **Eksport** trybu zaawansowanego.

**Projekt Bambu Studio (X2D)…** zapisuje plik 3MF z ustawieniami druku. Program bierze profile z Bambu Studio zainstalowanego na tym komputerze, dlatego trzeba je wcześniej uruchomić i dodać w nim drukarkę X2D.

- TPU trafia do głównej dyszy. Tak wymagają oficjalne profile i dodatek tego nie zmienia.
- Bambu TPU 85A ma profile tylko dla dysz 0,6 i 0,8 mm. Przy dyszy 0,4 mm program odmówi zapisu projektu.
- Filament osusz przed drukiem i podaj spoza AMS, zgodnie z zaleceniami producenta.
- Przed drukiem obejrzyj podgląd warstw. Linie powinny biec wzdłuż uszczelki, bez krótkich odcinków w poprzek.

**Bambu Handy:** nie sprawdzono, czy aplikacja otworzy taki projekt i zachowa jego ustawienia. Bambu Lab podaje, że krojenie w chmurze MakerWorld nie używa ustawień drukarki i filamentu zapisanych w profilu. Pokrój więc plik w Bambu Studio i wyślij stamtąd; Handy posłuży do podglądu druku.

### OrcaSlicer i PrusaSlicer

**3MF bez ustawień…** otworzy każdy program. **Profile druku…** zapisuje profil procesu i filamentu dla Bambu Studio i OrcaSlicera oraz konfigurację PrusaSlicera (Plik → Importuj → Importuj konfigurację). Gotowe profile są też w folderze `profile_druku`. **Pokaż ustawienia druku** daje listę do przepisania ręcznego.

## 9. Próbki

Polecenie **Próbki technologiczne** ma 12 zestawów i dwa przyrządy. Każda próbka nosi wypukły znak, np. `C3`; ten sam znak jest w karcie CSV.

Zacznij od trzech:

1. **Kalibracja wymiarów** – zmierz belkę i pierścienie, a skurcz wpisz w zakładce **Zapis wyników**. Od tej chwili kompensacja używa Twojego pomiaru.
2. **Dwuwargowe, różna grubość warg** – znajdź najcieńszą wargę, która wychodzi bez dziur.
3. **Zgniot** – zmierz wysokość przed próbą, po 24 godzinach ściśnięcia i 30 minut po zwolnieniu. Program obliczy trwałe odkształcenie.

Kubek do próby szczelności służy tylko do wody bez ciśnienia. Nie podłączaj do niego sprężonego powietrza ani pompy.

## 10. Uszczelki płaskie i przepusty

Uszczelki płaskie mają otwory w narożach, na okręgu albo z listy `x; y; średnica`, kolejne po znaku `|`. Wypukła linia zmniejsza potrzebny docisk. **Dodaj tuleje dystansowe** wstawia w otwory tuleje, na których opiera się śruba; zgniot nie zależy wtedy od siły dokręcania. Tuleje wydrukuj ze sztywnego materiału.

Przepust, membrana, mieszek i przyssawka mają własne wymiary w sekcji **Przekrój**. Membrana leży na stole, więc nie potrzebuje podpór; membrany z projektów sprzed wersji 3.0 zostają w środku obrzeża. **Przepust do przycięcia** to stożek ze stopni: utnij go nożem na stopniu trochę mniejszym od przewodu. **Zaślepka** zamyka nieużywany otwór. Dla przepustów i zaślepki sekcja **Rowek** wycina otwór z załamanymi krawędziami.

**Kapturek** nasuwasz na koniec rurki, a **korek** wciskasz do środka. Chronią odłożony przewód hamulcowy, wężyk albo rurę przed brudem. Nie trzymają ciśnienia.

**V-ring** naciągasz na wałek i ustawiasz tak, żeby warga lekko oparła się o gładką ściankę obok łożyska. Obraca się razem z wałkiem. Posmaruj wargę; TPU grzeje się od tarcia, a trwałości nikt nie zmierzył.

### Korek w miejsce dławika

Zwykły dławik wystaje ze ścianki ponad 20 mm. Jeśli tyle miejsca nie ma, na przykład gdy otwór wypadł od strony masztu, wydrukuj **korek z gwintem**. W trybie prostym to przypadek „Otwór po dławiku”.

![Korek wkręcony w ściankę i łeb od zewnątrz](obrazy/osiowy_korek_gwintowany.svg)

- **Gwint** odczytaj z dławika albo zmierz średnicę na zwojach: PG7 ma 12,5 mm, PG9 15,2 mm, a M16 16 mm. Po wybraniu **inny** wpiszesz własny gwint metryczny.
- **Pełny** zamyka nieużywany otwór. **Rozcięty** zakładasz na przewód z boku, więc wtyczka może zostać, ale rozcięcie to dodatkowa droga przecieku. **Z otworem, bez rozcięcia** jej nie ma, za to przewód trzeba przez niego przewlec.
- **Wyjście w bok:** przewód 4 mm skręca w rowku łba i całość wystaje 5,6 mm. **Na wprost:** łeb ma 3 mm, ale przewód potrzebuje przed ścianką 19 mm na łuk.
- **Druk:** z TPU, łbem na stole, bez podpór. Jeśli rozcięcie się sklei, przetnij je nożem.

![Korek PG7 w stacji bazowej RTK i wersje korka](obrazy/korek.png)

Montaż korka rozciętego:

1. Posmaruj rozcięcie, stożek pod łbem i przewód smarem silikonowym. Korek ma się obracać na przewodzie, a nie go skręcać.
2. Rozchyl korek i włóż przewód z boku, prosto przez cały korek.
3. Ściśnij korek palcami i wkręć do oporu, aż stożek wciśnie się w brzeg otworu. Zrób to, zanim założysz obudowę na maszt: cały korek PG7 z przewodem 4 mm ma 13,6 mm długości, więc przy maszcie może zabraknąć miejsca na włożenie.
4. Wciśnij przewód w rowek łba. Rowek ma patrzeć w dół, żeby woda po przewodzie ściekała na zewnątrz.
5. Polej gotowe połączenie wodą i zajrzyj do środka. Szczelności nikt nie zmierzył.

| Co się dzieje | Co zmienić |
|---|---|
| Korek nie wchodzi | **Docisk** lekki, a w trybie zaawansowanym **Luz gwintu** 0,1–0,3 mm |
| Korek siedzi luźno | **Docisk** mocny |
| Przewód skręca się razem z korkiem | zanim wkręcisz, obróć korek z przewodem w lewo tyle razy, ile zwojów wejdzie w gniazdo, na przykład sześć przy PG7 i długości 8 mm; przy wkręcaniu przewód się odkręci |
| Rowek po dokręceniu patrzy w bok albo w górę | w trybie zaawansowanym **Obrót rowka**: o ile stopni ma się przestawić, na plus w prawo, gdy patrzysz na łeb |
| Przewód jest za sztywny, żeby skręcić | **Wyjście przewodu** na wprost, dłuższy gwint albo większy łeb |

### Nakładki na krawędź blachy

Profil U z zadziorami wciska się na krawędź. **Garb na górze** uszczelnia część dociskaną z góry, **garb z boku** drzwiczki zamykane obok krawędzi, **warga** potrzebuje najmniejszego docisku, a **bez dodatku** zostaje osłona ostrej krawędzi.

Kształt **odcinek prosty** daje taśmę do przycięcia; na stole X2D mieści się około 245 mm. Dłuższy obwód złóż z kilku odcinków albo wybierz prostokąt lub kontur z modelu.

## 11. Własny przekrój

Wybierz grupę **Własne przekroje**. Narysuj zamknięty szkic podstawą na dole (X to szerokość, Y wysokość) i użyj **Z zaznaczonego szkicu** albo wczytaj plik DXF lub SVG. Dalej działa wszystko, co przy przekrojach gotowych. **Zapisz przekrój w bibliotece…** przechowa go do następnych projektów.

## 12. Dokumentacja techniczna

**Karta PDF** zawiera rysunki, wymiary, wyniki, wzory ze źródłami i ustawienia druku. Są też rysunki SVG i strona TechDraw A4.

**Dokumentacja…** na dole panelu (od 4.0) pokazuje utworzoną uszczelkę albo przyssawkę z mechanizmem tak, jak stoi w dokumencie: rysunek złożeniowy z numerami części i ich listą, widok rozstrzelony, wnętrze w przekroju, wymiary i wzory ze źródłami. Okno zapisuje ją w PDF albo w jednym pliku HTML. Rysunki pochodzą z modelu CAD, nie są zdjęciami.

## 13. Gdy coś nie działa

| Objaw | Co zrobić |
|---|---|
| Komunikat o braku profili Bambu Studio | Uruchom Bambu Studio, dodaj drukarkę X2D i zapisz projekt jeszcze raz |
| Obiekt z czerwonym znakiem w drzewie | Kliknij go dwa razy; panel pokaże przyczynę |
| Uszczelka zgłasza błąd po dużej zmianie modelu | Ściana dostała inny numer. Zaznacz ją i użyj **Z zaznaczenia** |
| Pokrywa nie domyka się | Zmniejsz zgniot albo wybierz profil komorowy lub wargowy |
| Nasuwana czapka wchodzi za ciasno | W sekcji **Co uszczelniasz** wybierz „warga (miękka)” i lżejszy docisk |
