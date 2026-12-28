# Dokumentacja techniczna

## Budowa

```
uszczelki_api.py        interfejs dla innych dodatków
uszczelki/
  parametry.py          jedna definicja parametru: właściwość, pole, podpowiedź, zakres
  kontur.py             geometria 2D: odcinki, łuki, pole, momenty, samoprzecięcie, grubość
  przekroje.py          25 przekrojów
  uklad.py              kierunki przekroju i kształty linii
  obliczenia.py         zgniot, rowek, siła, masa; słownik WZORY ze źródłami
  wywijanie.py          model geometryczny wywijania
  technologia.py        dysze, struktury, kontrola drukowalności, ustawienia druku
  materialy.py          biblioteka materiałów
  projekt.py            łączy wszystko: jedne liczby dla obiektu, panelu i API
  bryly.py kontury.py   bryły Open CASCADE i kontury
  plaskie_opis.py plaskie.py specjalne.py rowki.py
  dopasowanie.py        odczyt ścian, krawędzi, wałków i rowków z modelu
  wlasne_profile.py     szkic, DXF, SVG, biblioteka użytkownika
  obiekty.py zalezne.py obiekty FreeCAD
  plik_3mf.py bambu.py eksport.py wydruk.py
  probki.py zastosowania.py rysunek.py dokumentacja.py widocznosc.py
  gui/                  panel i okna
dane/materialy/         profile wbudowane
```

Moduły od `parametry.py` do `projekt.py` oraz rysunki nie importują FreeCAD. Dzięki temu geometria i obliczenia mają szybkie testy w zwykłym Pythonie.

## Geometria

- Przekrój ma stały układ: `u` to szerokość liczona od środka, `v` wysokość od podstawy do strony roboczej. Podstawa na dole to jednocześnie położenie do druku.
- Kontur składa się z odcinków i łuków (także elips). Pole i momenty liczą się z twierdzenia Greena, a nie z wielokąta.
- Pierścienie powstają przez obrót ściany (`revolve`), a uszczelki po konturze przez `BRepOffsetAPI_MakePipeShell` ze stałą binormalną. Komory odejmuje się na końcu.
- Zaokrąglenie narożnika ścieżki musi być większe od połowy szerokości przekroju. Program sprawdza to przed budową bryły.

Zgodność objętości z regułą Pappusa–Guldina: różnica poniżej 10⁻⁷ dla 25 przekrojów w czterech kierunkach.

## Obiekty dokumentu

| Klasa | Zawartość |
|---|---|
| `UszczelkaProfilowa` | przekrój, linia, zabudowa, druk, model źródłowy |
| `UszczelkaPlaska` | obrys, otwory, linie wypukłe |
| `UszczelnienieSpecjalne` | przepust, membrana, mieszek |
| `Rowek` | narzędzie rowka albo gniazdo przepustu |
| `CzescWspolpracujaca` | wycinek części do obejrzenia złożenia |
| `KopiaPostaci` | ta sama uszczelka przed wywinięciem albo po nim |
| `Tuleje` | tuleje dystansowe w otworach śrub |

Wymiary są we właściwościach FreeCAD, więc działają wyrażenia i arkusze. Klasy nie trzymają własnego stanu. `onDocumentRestored` dodaje właściwości, których nie znała starsza wersja. Dokument otwarty bez dodatku zachowa bryły, ale nie przeliczy ich.

Wycięcie rowka to `Part::Cut`. Oryginał pozostaje w dokumencie.

## Wywijanie

Przekrój obraca się o kąt φ jak sztywna figura. Włókno w odległości `a` (promieniowo) i `b` (osiowo) od środka ciężkości, leżącego na promieniu `R`, ma odkształcenie

`ε = [δ + a(cos φ − 1) − b sin φ] / (R + a)`

Z energii sprężystej wynika moment powrotny. Przy φ = 90° nie znika, dlatego pierścień zawsze chce wrócić. Podstawa zatrzyma go, gdy nacisk od naciągu daje większy moment; moduł E się wtedy skraca, więc wynik nie zależy od niepewnej wartości. Osobno sprawdzane są pofalowanie wargi i wyboczenie pierścienia ściskanego.

Model nie obejmuje dużych odkształceń, pełzania, tarcia, rozwarstwienia ani odkształcenia samego przekroju. Do tego trzeba analizy nieliniowej albo próby. Program pokazuje to zastrzeżenie przy każdym wyniku.

## Plik Bambu Studio

Projekt to 3MF z plikami `Metadata/project_settings.config` (komplet ustawień) i `Metadata/model_settings.config` (obiekty i obszary). Komplet powstaje z profili zainstalowanego Bambu Studio: profil procesu X2D, profil filamentu i nasze zmiany. Lista zmian trafia do `different_settings_to_system`, więc Bambu Studio pokaże je jako odstępstwa od profilu.

Obszar o własnych ustawieniach (struktura hybrydowa) to część typu `modifier_part`.

### Sprawdzone w silniku Bambu Studio 02.09.02

Pliki wczytał i pokroił silnik zbudowany z kodu źródłowego Bambu Studio (bez okna programu). „Pętla” to linia, której koniec spotyka początek, czyli biegnąca nieprzerwanie dookoła.

| Wydruk | Obrysy (pętle / wszystkie) | Inne linie | Krótsze niż 5 mm |
|---|---|---|---|
| Profil D, pierścień Ø50 | 167 / 167 | brak | 0 |
| Trójwargowa, prostokąt 90 × 60 | 316 / 316 | brak | 0 |
| Profil D, obudowa elektroniki | 96 / 96 | brak | 0 |
| Komorowa, prostokąt 90 × 60, 4 odpowietrzenia | 277 / 357 | brak | 60, wszystkie przy odpowietrzeniach |

Porównanie ustawień dla trójwargowej 90 × 60:

| Ustawienia | Skutek |
|---|---|
| obrysy na całej szerokości, Arachne (domyślne w dodatku) | same pętle, 44 min 47 s |
| to samo, generator klasyczny | dochodzi 49 linii wypełniania szczelin, 47 min 42 s |
| 2 obrysy i wypełnienie prostoliniowe 100% | 496 osobnych odcinków w górnej powierzchni, żaden nie biegnie dookoła |
| 2 obrysy i wypełnienie koncentryczne | pętle, ale podzielone na pięć rodzajów linii |

Dlatego dodatek wybiera Arachne i same obrysy. Wniosek dotyczy ułożenia ścieżek. Szczelności nikt tu nie zmierzył.

## Testy

```
python3 testy/uruchom_testy.py          # geometria i obliczenia, bez FreeCAD
freecadcmd testy/uruchom_testy.py       # także bryły i dokumenty
```

W oknie FreeCAD: Makro → Makra…, wskaż `testy/uruchom_testy.py` i wykonaj. Wtedy działają też testy panelu. Testy zapisują profile w folderze tymczasowym i nie ruszają Twoich.

## Format danych

`WERSJA_FORMATU` w `uszczelki/__init__.py` to numer zapisu profili i obiektów. Profile materiałów i przekrojów są plikami JSON w folderze `Uszczelki` w danych użytkownika FreeCAD. Plik o wyższym numerze formatu program odrzuca z opisem, zamiast czytać go częściowo.
