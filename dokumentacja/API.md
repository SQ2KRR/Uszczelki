# API dla innych dodatków

Moduł `uszczelki_api` jest widoczny w FreeCAD po zainstalowaniu dodatku. Numer `WERSJA_API` rośnie tylko przy zmianie, która łamie zgodność. Bloki kodu z tego pliku uruchamia test `test_przyklad_z_dokumentacji`.

Dodatek, który korzysta z uszczelek, powinien działać także bez nich:

```python
try:
    import uszczelki_api
except ImportError:
    uszczelki_api = None  # ukryj funkcje uszczelek i działaj dalej
```

## Uszczelka z samych pomiarów

Najprostsza droga dla innego dodatku: podaj wymiary części, a dostaniesz rodzaj i parametry.

```python
import uszczelki_api

dobor = uszczelki_api.dobierz("czapka", {
    "dno_rowka": 58.4, "srednica_szyjki": 61.3, "srednica_czapki": 62.0, "szerokosc_rowka": 2.3})
oslona = uszczelki_api.utworz(dokument, dobor["kod"], dobor["parametry"], "Uszczelka osłony")
do_druku = uszczelki_api.bryla(dobor["kod"], dobor["parametry"], uszczelki_api.DO_DRUKU)
```

Przypadki: `o_ring`, `czapka`, `otwor`, `pokrywa`, `pokrywa_prostokatna`, `podkladka`, `blacha`, `przewod`, `rurka`, `walek_obrotowy`, `przyssawka`. Nazwy, zakresy i opisy pomiarów zwraca `przypadki_doboru()`.

## Uszczelka z rowkiem na pokrywie

```python
import uszczelki_api

pokrywa = dokument.addObject("Part::Box", "Pokrywa")
pokrywa.Length, pokrywa.Width, pokrywa.Height = 100, 70, 6
dokument.recompute()

uszczelka = uszczelki_api.dopasuj("profil_d", pokrywa, ["Face6"], {
    "szerokosc": 3.0, "wysokosc": 3.0, "odsuniecie_konturu": -6.0, "promien_konturu": 5.0, "zgniot": 20.0})
rowek = uszczelki_api.utworz_rowek(uszczelka, {"faza_krawedzi": 0.3})
wyciecie = uszczelki_api.wytnij_rowek(pokrywa, rowek)
dokument.recompute()
```

`Face6` to górna ściana sześcianu. Zwracane obiekty są zwykłymi obiektami dokumentu: wymiary zmienia się przez właściwości, np. `uszczelka.Szerokosc = 4`.

## Same liczby i bryły

```python
import uszczelki_api

wynik = uszczelki_api.oblicz("o_ring", {"srednica": 40.0, "srednica_przekroju": 2.5, "zgniot": 20.0})
glebokosc, szerokosc = wynik["rowek"]["glebokosc"], wynik["rowek"]["szerokosc"]
bryla = uszczelki_api.bryla("o_ring", {"srednica": 40.0, "srednica_przekroju": 2.5})
narzedzie = uszczelki_api.bryla_rowka("o_ring", {"srednica": 40.0, "srednica_przekroju": 2.5})
```

## Gniazda dla typowych zadań

```python
import uszczelki_api

przepust = uszczelki_api.utworz(dokument, "przepust", {"srednica_otworu": 12.0, "grubosc_scianki": 2.5, "srednica_przewodu": 5.0})
gniazdo = uszczelki_api.utworz_rowek(przepust)
podkladka_sma = uszczelki_api.utworz(dokument, "plaska_okragla", {"dlugosc": 11.0, "szerokosc_pasa": 2.4, "grubosc": 1.2})
obejma = uszczelki_api.utworz(dokument, "o_ring", {
    "zabudowa": "w otworze", "srednica_walka": 50.0, "srednica_otworu": 50.6, "srednica_przekroju": 3.5})
```

## Funkcje

| Funkcja | Zwraca |
|---|---|
| `przypadki_doboru()` | `{kod: {nazwa, opis, pomiary}}` |
| `dobierz(przypadek, pomiary, dysza)` | słownik `kod`, `parametry`, `opis` do użycia w pozostałych funkcjach |
| `rodzaje()` | `{kod: nazwa}` wszystkich uszczelek |
| `opis_parametrow(kod)` | listę słowników: nazwa, etykieta, wartość domyślna, zakres, jednostka, opcje, podpowiedź |
| `oblicz(kod, parametry)` | słownik `wyniki`, `rowek`, `uwagi`; tylko uszczelki z przekrojem |
| `bryla(kod, parametry, postac, sciezka)` | `Part.Shape` bez obiektu w dokumencie |
| `bryla_rowka(kod, parametry, parametry_rowka, sciezka)` | bryłę do odjęcia |
| `utworz(dokument, kod, parametry, etykieta)` | parametryczny obiekt |
| `dopasuj(kod, obiekt, podelementy, parametry, etykieta)` | obiekt powiązany ze ścianą, krawędzią albo szkicem |
| `utworz_rowek(uszczelka, parametry)` | narzędzie rowka albo gniazda przepustu |
| `utworz_zlozenie(uszczelka, rowek)` | dwa wycinki części współpracujących |
| `wytnij_rowek(cel, rowek)` | `Part::Cut`; oryginał zostaje |

Postacie: `ROBOCZA`, `W_ZABUDOWIE`, `DO_DRUKU`, `DO_WYWINIECIA`.

Nieznany parametr albo wartość spoza zakresu zgłasza `uszczelki_api.BladGeometrii` z opisem po polsku. Nazwy parametrów i zakresy są w pliku `BIBLIOTEKA_PRZEKROJOW.md`. Po utworzeniu lub zmianie obiektu wywołaj `dokument.recompute()`.
