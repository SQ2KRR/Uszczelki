# Druk uszczelek z TPU

## Czym wydrukowano pierwsze pierścienie

| | |
|---|---|
| Drukarka | Bambu Lab X2D |
| Filament | Professional LAB TPU, czarny, 1,75 mm, kod FG-P118-E1 |
| Twardość | 95A |
| Dysza według producenta | 205–235°C |
| Podawanie | zewnętrzna szpula, prawa (pomocnicza) głowica |
| Ustawiony rodzaj filamentu | PLA ze zmienionymi nastawami, bo drukarka nie przyjmuje tam TPU |
| Temperatura prób | podnoszona aż do 265°C, żeby warstwy się nie rozdzielały |

Pierścienie da się nasunąć i obejrzeć, ale nie są idealne. [Zdjęcia](obrazy/wydruki/README.md) pokazują nitki na krawędziach i zgrubienia przy szwie. Szczelności nie sprawdzono.

## Skąd nitki i zgrubienia

1. **Wilgoć.** TPU szybko chłonie wodę. Mokry filament nitkuje, a przy druku czasem trzaska.
2. **Za wysoka temperatura.** 265°C to o 30°C więcej, niż podaje producent. Warstwy trzymają lepiej, ale filament sam wycieka z dyszy.
3. **Prawa głowica.** Ekstruder pcha tam miękki filament przez długą rurkę, więc podaje go nierówno. Szybki druk to nasila.
4. **Profil dla innego materiału.** Profil `TPU_95A_HF` jest przeznaczony dla szybkiego Bambu TPU 95A HF. Zwykłe TPU 95A potrzebuje wolniejszego druku.
5. **Szew na wardze.** Każde rozpoczęcie ścieżki zostawia mały ślad.

## Zalecana próba

To punkt wyjścia, a nie sprawdzone ustawienia. Wydrukuj jeden mały pierścień i zmieniaj jedną rzecz naraz.

1. Wysusz szpulę: 70°C przez 8 godzin w suszarce z nawiewem. Najpierw sprawdź, czy szpula zniesie taką temperaturę; jeśli nie wiesz, zacznij od 55°C i susz dłużej.
2. Drukuj ze szpuli zewnętrznej, najlepiej z suchego pudełka, a nie z AMS. Najlepsza jest lewa, główna głowica; prawą opisuje następny rozdział.
3. Wczytaj profil `TPU_95A_zwykle_dysza_0.4-1.0`: 220°C, 25 mm/s, przepływ do 2,5 mm³/s.
4. Jeśli nadal nitkuje, obniżaj temperaturę co 5°C, do 210°C. Jeśli warstwy się rozdzielają, podnoś ją co 5°C, do 230°C.
5. Drukuj jeden pierścień naraz. Dysza nie przejeżdża wtedy między częściami i nie ciągnie nitek.
6. Ustaw szew tam, gdzie najmniej przeszkadza, i przed montażem obetnij zgrubienie ostrym nożykiem. Nie natnij wargi.

## Bambu X2D: prawa głowica i filament ustawiony jako PLA

Bambu dopuszcza TPU tylko w lewej, głównej głowicy. Autor drukuje prawą, bo szpula zewnętrzna jest tam już podłączona, a rurki przy lewej głowicy trudno wyjąć. To działa, ale nie jest wspierane przez producenta: filament może się zaciąć w rurce, więc pilnuj pierwszych warstw.

Zrób w Bambu Studio własny filament na bazie **Generic PLA** i nazwij go na przykład `TPU 95A prawa glowica`. Profil PLA drukuje za szybko i za mocno chłodzi, dlatego zmień:

| Ustawienie | Punkt wyjścia do prób |
|---|---|
| Temperatura dyszy | 230°C, najwyżej 235°C |
| Maksymalny przepływ | 2 mm³/s |
| Prędkość ścian i wypełnienia | 15–20 mm/s |
| Nadmuch | 0% na pierwszych trzech warstwach, potem 20–30% |
| Retrakcja | 1 mm, żeby nie ściskać filamentu w rurce |

Tych wartości nikt jeszcze nie sprawdził na tej drukarce. Jeśli warstwy nadal się rozdzielają, najpierw zmniejsz nadmuch i prędkość, a temperatury nie podnoś ponad zakres producenta.

Po druku wyładuj TPU i przywróć zwykły filament, żeby następny wydruk z PLA nie ruszył z tymi nastawami.

## Zapisz wynik

Zapisz temperaturę, prędkość i wynik w programie, w zakładce **Zapis wyników**. Dzięki temu dobre ustawienia da się powtórzyć.
