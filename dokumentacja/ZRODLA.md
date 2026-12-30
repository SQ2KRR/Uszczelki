# Źródła

Dodatek rozróżnia cztery rodzaje informacji: **normę**, **zalecenie producenta**, **obliczenie** i **wytyczną dodatku** (do sprawdzenia próbką). Zalecenia producentów dotyczą prasowanych uszczelek gumowych. Dla wydruku z TPU są punktem odniesienia, a nie gwarancją.

## Uszczelnienia

| Źródło | Co z niego pochodzi | Rodzaj |
|---|---|---|
| Trelleborg Sealing Solutions, *O-Ring and Back-up Rings*, katalog, rozdział B.2 | zakresy zgniotu (13–36% czołowo, 10–35% promieniowo, 6–27% w ruchu), wypełnienie rowka do 85%, rozciągnięcie do 8% i 5%, fazy wejściowe 15° i 20°, prędkość do 0,5 m/s | zalecenie producenta |
| Parker, *O-Ring Handbook* PTD5705-EN | zależność zgniotu od grubości przekroju, rozciągnięcie do 6%, faza 15–20° | zalecenie producenta |
| Freudenberg FST, *Technical Manual*, O-ringi, s. 67 | zgniot 15–30% w spoczynku, wypełnienie 70–90% | zalecenie producenta |
| SKF, uszczelnienia wałów (HMS5, HMSA10) i Trelleborg, uszczelnienia promieniowe | chropowatość i twardość wałka pod wargą; powód ostrzeżenia przed użyciem wydruku przy obrotach | zalecenie producenta |
| ISO 3601 (O-ringi) | **nieużyta**: nie miałem dostępu do tekstu normy, więc żadna liczba w dodatku się na nią nie powołuje | norma |
| Schmalz, *Design of the Suction Cup* i *Theoretical Holding Force of a Suction Cup* (schmalz.com, odczyt 30.12.2026) | siła `F = Δp · A`, współczynnik bezpieczeństwa co najmniej 2 | zalecenie producenta |
| ISO 228-1 | średnica zewnętrzna gwintu G 1/2 (20,955 mm) w gotowym zastosowaniu | norma |

Katalogi Trelleborg i Parker przeczytałem tylko w częściach dotyczących doboru rowka i zgniotu.

## Mechanika

| Źródło | Co z niego pochodzi |
|---|---|
| P. B. Lindley, *Compression characteristics of laterally-unrestrained rubber O-rings*, J. IRI 1 (1967) | siła docisku O-ringu |
| S. Timoshenko, *Strength of Materials*, część II | moment powrotny obracanego pierścienia |
| S. Timoshenko, *Strength of Materials*, zginanie wspornika | ugięcie, docisk i odkształcenie wargi pod czapkę |
| S. Timoshenko, J. Gere, *Theory of Elastic Stability* | pofalowanie wolnego brzegu i wyboczenie pierścienia |
| *Eversion Buckling of Toroidal Shells*, arXiv:2512.19987 | tło: wywijanie cienkich powłok. Modelu z pracy nie użyto |

## Materiały i druk

| Źródło | Co z niego pochodzi |
|---|---|
| Karty Bambu Lab: TPU 95A HF V1.0, TPU 95A V2.0, TPU for AMS V1.0 | moduły, gęstości |
| Karty NinjaFlex, UltiMaker TPU 95A, PolyFlex TPU95 V5.4, colorFabb varioShore | moduły, wydłużenia, temperatury |
| Opisy sprzedawców filament.ee, smart3d.cz i ruumik.ee dla Professional LAB TPU 95A (kod FG-P118-E1), 30.12.2026 | 205–235 °C, stół 50–60 °C, 30–70 mm/s, nadmuch 0–50%, wydłużenie 536%, moduł przy zginaniu 87,6 MPa |
| Opis modelu *Suction cup bathroom basket*, makerworld.com/models/33111 | doświadczenie autora: spód przyssawki ma być gładki i pełny, a 85A trzyma lepiej niż twardsze TPU |
| DIN 6799, tabela Westfield Fasteners (westfieldfasteners.co.uk, *Clip-EClip*), 30.12.2026 | pierścienie E: średnica rowka, zakres wałka, grubość, średnica po założeniu |
| DIN 471, tabele KIPP K1938, Westfield Fasteners (*Clip-CircExt*) i McMaster-Carr, 30.12.2026 | segery: wałek, średnica wewnętrzna bez naprężenia, grubość, miejsce na rozgięty pierścień |
| Oferty przewodów hamulcowych (Kaufland, ATE, TRW), 30.12.2026 | typowa średnica zewnętrzna 4,75 mm, czyli 3/16 cala |
| Bambu Studio, kod źródłowy, wydanie 02.09.02 (rewizja `9d78c04`) | nazwy ustawień, budowa pliku 3MF, profile X2D, dysze dopuszczone dla filamentów |
| Wiki Bambu Lab, poradnik druku z TPU | suszenie, podawanie poza AMS, klej tylko na gładkiej płycie |
| blog.bambulab.com, *MakerWorld: A Guide to One-Step Printing* | krojenie w chmurze pomija ustawienia drukarki i filamentu z profilu |

## Wytyczne dodatku

Nie pochodzą z normy ani z katalogu. To punkty startowe, które sprawdza zestaw próbek:

- najmniejsza grubość: jedna szerokość ścieżki w poziomie i dwie warstwy w pionie; zalecana: dwie ścieżki i pięć warstw,
- długość mostka nad komorą: do 3 mm,
- smukłość cienkiej ścianki: 8 dla 95A, 6 dla 85A, 4 dla miększych,
- nawis do 50° od pionu,
- przyssawki: ścianki pod 45°, zakładane podciśnienie 30 kPa, wlot uchwytu 78% średnicy rurki, wcisk zadziorów 0,35 mm na promieniu, rygiel dźwigni 0,3 mm,
- mechanizm napinający: szyjka 16% średnicy przyssawki, największy skok 10% średnicy (do 8 mm), najmniejszy 40% największego,
- rączki: grubość osi plus 1 mm, rowki moletowania na 15% grubości, otwór pod pręt o 0,1 mm szerszy od pręta,
- szyjka z pierścieniem: luzy 0,2 i 0,25 mm, daszek pod seger szerszy o 0,6 mm na stronę,
- V-ring: naciąg 5%, ugięcie wargi równe jednej trzeciej jej wysokości ponad korpus,
- zapas naciągu przy wywijaniu: dwukrotność wartości obliczonej,
- warga pod czapkę: ugięcie 0,35 mm albo luz czapki na stronę plus 0,05 mm, odkształcenie u nasady do 20%, co najmniej 0,15 mm miejsca pod ugiętą wargą.
