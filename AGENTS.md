# Zasady wspólne

Obowiązuje [Konstytucja projektów SQ2KRR](https://github.com/SQ2KRR/SQ2KRR/blob/main/KONSTYTUCJA.md): nazwy, wersje, języki, wygląd strony i licencje. Plików `README` nie zmieniaj ręcznie; tworzy je skrypt opisany w konstytucji.

Przed projektowaniem części do druku przejdź rozdział „Zanim coś wydrukujesz” tej konstytucji.

# Zasady rozwijania dodatku

## Bezpieczeństwo i uczciwość

- Nie pisz, że uszczelka jest szczelna, trwała, ma klasę IP albo wytrzyma ciśnienie. To wynik próby, a nie programu.
- Model wywijania to geometria. Nie nazywaj go symulacją i nie usuwaj zastrzeżenia.
- Brak danych materiałowych zostaje brakiem (`null`). Nie wyliczaj modułu z twardości Shore.
- Nie obchodź ograniczeń drukarki ani przypisania filamentu do dyszy.
- Nie dodawaj przycisku, który jeszcze nie działa.
- Dodatek nie łączy się z siecią. Pilnuje tego test.

## Kod

- Identyfikatory po polsku, bez ogonków; komentarze i komunikaty pełną polszczyzną. Komentarz mówi dlaczego.
- Jedna funkcja robi jedną rzecz. Wczesny powrót zamiast zagnieżdżeń. Najprostsze działające rozwiązanie.
- Parametr definiuje się raz, w krotce `PARAMETRY`. Właściwość, pole panelu, podpowiedź i dokumentacja biorą się z niej.
- Moduły bez brył nie importują FreeCAD (lista w dokumentacji technicznej).
- Błąd użytkownika to `BladGeometrii` ze zdaniem, które mówi, co zmienić.
- Kształt po przesunięciu utrwalaj przez `bryly.przesunieta`; samo `translated` ginie po przypisaniu do `obj.Shape`.
- Kontrolki tylko z `gui/kontrolki.py`, bo nie reagują na kółko myszy. Każda ma podpowiedź.

## Języki

- Tekst dla użytkownika piszesz po polsku wewnątrz `T("…")`, a wartości wstawiasz przez `{0}`: `T("Wysokość: {0} mm").format(h)`. Nie używaj w `T` f-napisów, bo takiego zdania nie da się znaleźć w tłumaczeniu.
- Tabele danych (`PARAMETRY`, `PRZEKROJE`, `WZORY` i podobne) zostają po polsku. Tłumaczy je dopiero miejsce, które je pokazuje.
- Nie porównuj w kodzie przetłumaczonych tekstów. Lista (`Lista`) pokazuje tłumaczenie, a `currentData()` oddaje polską nazwę.
- `freecad narzedzia/zbierz_teksty.py` zapisuje brakujące zdania do `braki_tlumaczen.json`. Dopisz je do `uszczelki/jezyki/en.json` i `ru.json`; `test_jezyk.py` pilnuje kompletu, liczb i pól.
- `uszczelki/jezyk.py` jest kopią `standard/jezyk_wzor.py` z repozytorium SQ2KRR. Zmieniaj go tam.

## Nowy przekrój

1. Funkcja budująca `Przekroj` i wpis w `PRZEKROJE` w `przekroje.py`. Podstawa na `v = 0`. Większa rodzina (np. `nakladki.py`) dostaje własny moduł, a części wspólne są w `elementy_przekroju.py`.
2. `python3 testy/uruchom_testy.py` – testy przechodzą po wszystkich przekrojach same.
3. `python3 narzedzia/zbuduj_dokumentacje.py`.

## Nowy kształt obrotowy

1. Funkcja `wartości → Przekroj` we współrzędnych (promień, wysokość) i krotka parametrów w `osiowe.py` albo we własnym module bez FreeCAD.
2. Wpis `RodzajSpecjalny` w `RODZAJE` w `specjalne.py`. Czego nie da się obrócić, dodaje pole `dodatki`.
3. Kształt musi stać bez podpór. Pilnuje tego `test_wszystkie_specjalne`.

## Panel

Układ i zachowanie opisuje rozdział „Standard panelu” w dokumentacji technicznej. Jest wspólny z pozostałymi dodatkami, więc nie zmieniaj go tylko tutaj.

## Nowy przypadek doboru

Wpis w `PRZYPADKI` w `dobor.py`: pomiary jako `Parametr` i funkcja, która zwraca `Dobor`. Panel, API i testy biorą go stamtąd same. Wynik nie może zawierać uwag poziomu „błąd” ani wymagać podpór; gdy się nie da, zgłoś `BladGeometrii` z brakującym wymiarem.

## Wydanie

- Numer ma postać X.Y. Nowa funkcja zmieniająca sposób pracy podnosi X, poprawki i drobne dodatki podnoszą Y. Po X.9 idzie następne X.
- Numer wpisuje się w `uszczelki/__init__.py`; `test_wersja_jest_wszedzie_taka_sama` pokaże pozostałe miejsca.
- Przebuduj przykłady (`narzedzia/zbuduj_przyklady.py`), uruchom testy w FreeCAD z oknem i zaktualizuj `STAN_PROJEKTU.md`. Wpisz tylko to, co naprawdę uruchomiono.
- Numer wersji jest w nazwie każdego wydawanego pliku.
