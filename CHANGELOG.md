# Historia zmian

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
