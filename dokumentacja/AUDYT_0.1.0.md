# Audyt wersji 0.1.0

Wersję 0.1.0 uruchomiłem w FreeCAD 1.1.3. Ładowała się i tworzyła poprawne bryły, ale miała ograniczenia, których nie dało się usunąć poprawkami.

| Ustalenie | Skutek | W wersji 1.0 |
|---|---|---|
| Wymiary były tylko opisem obiektu: po zmianie średnicy objętość zostawała 954,88 mm³ | brak edycji po utworzeniu | obiekty parametryczne |
| Tylko kołowy O był dokładny; profil D i komora były wielokątami o 49–145 ścianach | schodki w bryle i w STL | łuki w konturze i w bryle |
| „Obróć o 90°” zamieniało szerokość z wysokością | inny wymiar niż wpisany | osobne postacie: robocza, w zabudowie, do druku, do wywinięcia |
| Grubość ścianki komory mnożona przez 0,65 | cieńsza ścianka niż podana | wymiar dokładnie taki, jak wpisany |
| Wargi i X-ring z końcówką 0,24 wymiaru i ostrą krawędzią | nie do wydrukowania dyszą 0,4 | grubość i zaokrąglenie końca są parametrami, z kontrolą druku |
| Otwory mogły wyjść poza ramkę bez ostrzeżenia | błędna uszczelka | kontrola położenia otworów |
| Moduł `geometria.py` na najwyższym poziomie | konflikt nazw z innymi dodatkami | wszystko w pakiecie `uszczelki` |
| Brak rowków, podglądu, materiałów, obliczeń i testów | – | dodane |

**Dlaczego przebudowa, a nie poprawki:** obiekt bez parametrów, wielokątny przekrój i zamiana wymiarów to podstawy całej starej wersji. Kod powstał od nowa. Każda dawna funkcja ma następcę: O, D, X, U, dwie i trzy wargi, komora, ramka z otworami i położenie do wywijania.

Bryły zapisane w 0.1.0 otwierają się nadal, bo są zwykłymi bryłami FreeCAD. Nie zamienią się jednak w obiekty parametryczne.
