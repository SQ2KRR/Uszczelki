# Druk uszczelek z TPU

## Czym wydrukowano pierwsze pierścienie

| | |
|---|---|
| Drukarka | Bambu Lab X2D |
| Filament | Professional LAB TPU, czarny, 1,75 mm, kod FG-P118-E1 |
| Twardość | 95A |
| Dysza według producenta | 205–235°C |

Pierścienie da się nasunąć i obejrzeć, ale nie są idealne. [Zdjęcia](obrazy/wydruki/README.md) pokazują nitki na krawędziach i zgrubienia przy szwie. Szczelności nie sprawdzono.

## Skąd nitki i zgrubienia

1. **Wilgoć.** TPU szybko chłonie wodę. Mokry filament nitkuje, a przy druku czasem trzaska.
2. **Profil dla innego materiału.** Profil `TPU_95A_HF` jest przeznaczony dla szybkiego Bambu TPU 95A HF. Zwykłe TPU 95A potrzebuje wolniejszego druku.
3. **Szew na wardze.** Każde rozpoczęcie ścieżki zostawia mały ślad.

## Zalecana próba

To punkt wyjścia, a nie sprawdzone ustawienia. Wydrukuj jeden mały pierścień i zmieniaj jedną rzecz naraz.

1. Wysusz szpulę: 70°C przez 8 godzin w suszarce z nawiewem. Najpierw sprawdź, czy szpula zniesie taką temperaturę; jeśli nie wiesz, zacznij od 55°C i susz dłużej.
2. Drukuj ze szpuli zewnętrznej, najlepiej z suchego pudełka, a nie z AMS.
3. Wczytaj profil `TPU_95A_zwykle_dysza_0.4-1.0`: 220°C, 25 mm/s, przepływ do 2,5 mm³/s.
4. Jeśli nadal nitkuje, obniżaj temperaturę co 5°C, do 210°C. Jeśli warstwy się rozdzielają, podnoś ją co 5°C, do 230°C.
5. Drukuj jeden pierścień naraz. Dysza nie przejeżdża wtedy między częściami i nie ciągnie nitek.
6. Ustaw szew tam, gdzie najmniej przeszkadza, i przed montażem obetnij zgrubienie ostrym nożykiem. Nie natnij wargi.

Zapisz temperaturę, prędkość i wynik w programie, w zakładce **Zapis wyników**. Dzięki temu dobre ustawienia da się powtórzyć.
