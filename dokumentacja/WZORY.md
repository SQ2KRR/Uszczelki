# Wzory – Uszczelki 3.1

Plik powstaje z kodu. Te same opisy pokazuje panel po najechaniu na wynik.

| Wielkość | Wzór | Jednostka | Źródło | Zakres stosowania |
|---|---|---|---|---|
| Stopień zgniotu | s = (H′ − h) / H′ · 100 | % | definicja; Parker, Trelleborg B.2.4 | Każdy przekrój. H′ – wysokość po rozciągnięciu, h – wolna wysokość zabudowy. |
| Rozciągnięcie | ε = (d_mont − d₁) / d₁ · 100 | % | definicja; Trelleborg B.2.3 | Pierścienie. d₁ – średnica wewnętrzna luzem, d_mont – po założeniu. |
| Zwężenie przekroju | H′ = H / √(1 + ε) | mm | stałość objętości przy jednoosiowym rozciąganiu | Materiał lity, praktycznie nieściśliwy. Nie dotyczy przekroju z komorą lub rzadkim wypełnieniem. |
| Wypełnienie rowka | w = A_u / A_r · 100 | % | definicja; Trelleborg B.2.5, Freudenberg | Pole uszczelki do wolnego pola zabudowy po złożeniu. |
| Pole przekroju | A = ∮ u dv | mm² | twierdzenie Greena | Każdy przekrój, z odjęciem komór. |
| Objętość | V = 2π·R_c·A albo V = L·A | mm³ | reguła Pappusa–Guldina | Pierścień obrotowy albo ścieżka gładka. W programie podajemy objętość bryły. |
| Masa | m = V·ρ/1000·k | g | definicja gęstości | k – udział materiału. Dla wypełnienia rzadkiego podajemy tylko masę bryły pełnej. |
| Obwód | L = 2π·R_c | mm | geometria | R_c – promień środka ciężkości przekroju. |
| Siła docisku O-ringu | F/L = E·d₂·(1,25·C^1,5 + 50·C⁶) | N/mm | P. B. Lindley, J. IRI 1 (1967); przytaczane w A. N. Gent, Engineering with Rubber | Tylko pełny przekrój kołowy, C ≤ 0,4, ściskanie między płytami, znany moduł E. Dla wydruku rząd wielkości: moduł z próby rozciągania TPU nie jest modułem przy małym ściskaniu. |
| Docisk wargi | F/L = E/(1 − ν²)·t³·y/(4·l³) + 0,24·E·t·l·y/R² | N/mm | wspornik o szerokości 1 mm, S. Timoshenko, Strength of Materials; drugi człon: ściskanie wargi na obwodzie | Warga pod czapkę. t – grubość, l – długość, y – ugięcie, ν = 0,5. Rząd wielkości: małe ugięcia, materiał liniowy, bez pełzania. |
| Odkształcenie u nasady wargi | ε = 1,5·t·y/l² · 100 | % | wspornik obciążony na końcu | Warga pod czapkę, włókna skrajne. Nie obejmuje spiętrzenia w narożu szczeliny. |
| Docisk na całym obwodzie | F = (F/L)·π·D | N | suma po obwodzie | Pierścień na wałku albo w otworze, D – średnica styku. Siła nasuwania to ta wartość razy współczynnik tarcia, którego program nie zna. |
| Siła teoretyczna przyssawki | F = p·π·R² | N | definicja ciśnienia; Schmalz, dobór przyssawek | R – promień wewnątrz wargi, p – założone podciśnienie. Prawdziwego podciśnienia program nie zna: zależy od powierzchni i szczelności wydruku. |
| Obciążenie do prób | F / 2 | N | Schmalz: współczynnik bezpieczeństwa co najmniej 2 | Siła prostopadła do powierzchni. Na pionowej szybie przyssawka się ześlizguje i trzyma dużo mniej. |
| Kompensacja skurczu | d_mod = d / (1 − S/100) | mm | definicja skurczu liniowego | S z własnego pomiaru próbki kalibracyjnej. Osobno dla płaszczyzny stołu i wysokości. |
| Prędkość obwodowa | v = π·d·n / 60000 | m/s | kinematyka | Wałek o średnicy d w mm, n w obr/min. |

## Wywijanie

| Wielkość | Wzór | Źródło |
|---|---|---|
| Odkształcenie obwodowe włókna | ε = [δ + a(cos φ − 1) − b sin φ] / (R + a) | geometria sztywnego obrotu przekroju |
| Moment powrotny na mm obwodu | m = E/R² · [I_aa(1 − cos φ) sin φ + I_bb sin φ cos φ − I_ab(cos 2φ − cos φ)] | pochodna energii sprężystej po kącie; pierścień cienki, S. Timoshenko, Strength of Materials, cz. II |
| Naciąg potrzebny do ustalenia podstawy | ε_min = 2·m·R / (E·A·B) | równowaga momentu z naciskiem rozłożonym na szerokości podstawy; moduł E się skraca |
| Pofalowanie wargi | ε_kr = 0,425·π²/[12(1 − ν²)]·(t/l)² | Timoshenko, Gere, Theory of Elastic Stability: płyta z wolnym brzegiem; ν = 0,5 |
| Wyboczenie ściskanego pierścienia | ε_kr = 3·I_aa / (A·R²) | Timoshenko, Gere: pierścień pod równomiernym naciskiem, bez podparcia otworem – wartość ostrożna |
