<!-- Ten plik tworzy SQ2KRR/standard/zbuduj.py. Zmieniaj dane w SQ2KRR/standard/projekty/Uszczelki.json. -->
<p align="center"><img src="grafiki/naglowek.webp" width="100%" alt="Uszczelki"></p>

# Uszczelki (Joints d'étanchéité) 4.0

[Polski](README.md) · [English](README.en.md) · [Deutsch](README.de.md) · **Français** · [Русский](README.ru.md)

**Joints et ventouses en TPU à imprimer en 3D, adaptés à vos mesures.**

Saisissez vos mesures au pied à coulisse et l'extension choisit le joint, la gorge et les réglages d'impression. Elle fonctionne hors ligne, en anglais, polonais et russe.

| Version | État | Prérequis | Licence |
|:---:|:---:|:---:|:---:|
| 4.0 | pour essais | FreeCAD 1.1+ | [MIT](LICENSE) |

### [⬇ Télécharger la version 4.0](https://github.com/SQ2KRR/Uszczelki/raw/main/wydania/Uszczelki-4.0.zip)

<table>
<tr>
<td width="33%" align="center"><img src="dokumentacja/obrazy/wydruki/dwa-pierscienie-prezentacja.webp" alt="Impressions d'essai de joints à lèvre"><br><sub>Impressions d'essai de joints à lèvre</sub></td>
<td width="33%" align="center"><img src="dokumentacja/obrazy/panel.png" alt="Panneau de choix du joint"><br><sub>Panneau de choix du joint</sub></td>
<td width="33%" align="center"><img src="dokumentacja/obrazy/przyssawki.png" alt="Ventouses et ensemble à levier, modèle CAO"><br><sub>Ventouses et ensemble à levier, modèle CAO</sub></td>
</tr>
</table>

## Fonctions

- Choix d'après mesures : joints toriques, bouchons, couvercles, arbres, câbles, bords de tôle, tubes et ventouses
- 26 sections, joints plats, passe-câbles, embouts de tube, joints V-ring, membranes, soufflets et bouchons, dont des bouchons filetés qui remplacent un presse-étoupe
- Ventouses avec anneau de traction, porte-tuyau ou prise de vide ; un circlip les retient dans la plaque du préhenseur
- Mécanisme de tension à levier pour ventouses, avec bouton de réglage de la course, cinq poignées et un axe de 3, 4 ou 5 mm fait d'une vis, d'une tige ou d'un clou
- Le panneau indique si l'impression demande des supports ; gorges et calcul de l'écrasement, du remplissage de gorge et de l'étirement
- Export 3MF, STL et STEP, avec profils pour Bambu Studio, OrcaSlicer et PrusaSlicer
- Mode simple et mode avancé, une description de chaque réglage et la documentation du modèle : plan d'assemblage avec numéros de pièces, vue éclatée et coupe, enregistrés en PDF ou HTML

## Installation

**Depuis le gestionnaire d'extensions de FreeCAD.** Supprimez du dossier `Mod` toute copie installée à la main. Dans les réglages du gestionnaire, sous **Custom repositories**, ajoutez l'adresse `https://github.com/SQ2KRR/Uszczelki` et la branche `main`. Trouvez ensuite l'extension dans la liste et installez-la.

**À la main depuis le paquet :**

1. Exécutez `App.getUserAppDataDir()` dans la console Python de FreeCAD pour trouver le dossier de données.
2. Supprimez l'ancien dossier `Mod/Uszczelki` s'il existe, puis décompressez le paquet dans `Mod`.
3. Redémarrez FreeCAD et choisissez l'atelier **Uszczelki (Seals and Gaskets)**.

## Premiers pas

1. Ouvrez un nouveau document. En mode **Simple**, choisissez ce que vous voulez étancher et saisissez vos mesures. Le joint est choisi automatiquement.
2. Choisissez votre filament et lisez les remarques en bas du panneau.
3. Cliquez sur **Save for printing…**, ou sur **Create the seal** pour obtenir le solide dans votre modèle.
4. Séchez le TPU et imprimez d'abord un petit anneau. Les réglages sont dans [Imprimer en TPU (en polonais)](dokumentacja/DRUK_TPU.md).

## Avant l'utilisation

- **Un joint imprimé ne remplace pas un joint d'usine.** Ne l'utilisez pas pour le gaz, le GPL, l'hydraulique haute pression, les freins, les dispositifs médicaux ni partout où une fuite pourrait mettre des personnes en danger.
- Les premiers anneaux ont été imprimés en TPU 95A ordinaire. Ils présentent des fils et des surépaisseurs à la couture, et leur étanchéité n'a pas encore été testée.
- Personne n'a encore imprimé les ventouses, embouts de tube, bouchons ou V-rings de cette extension. La force de maintien affichée est calculée, non mesurée ; ne suspendez jamais rien au-dessus de personnes.
- L'interface de cette version existe en anglais, polonais et russe. Une interface française est prévue ; en attendant, cette page donne les noms anglais des boutons.

## Documentation

- [Manuel d'utilisation (en polonais)](dokumentacja/INSTRUKCJA.md)
- [Ventouses (en polonais)](dokumentacja/PRZYSSAWKI.md)
- [Imprimer en TPU (en polonais)](dokumentacja/DRUK_TPU.md)
- [Bibliothèque de sections (en polonais)](dokumentacja/BIBLIOTEKA_PRZEKROJOW.md)
- [État des essais (en polonais)](STAN_PROJEKTU.md)
- [Historique des versions (en polonais)](CHANGELOG.md)
- [Description détaillée (en polonais)](dokumentacja/OPIS_SZCZEGOLOWY.md)
- [Signaler un problème](https://github.com/SQ2KRR/Uszczelki/issues)

## Licence

Code et documentation du projet : [MIT](LICENSE). Les bibliothèques et éléments d'autres auteurs gardent leurs propres licences.

---

<p align="center"><a href="https://github.com/SQ2KRR">Tous les projets</a> · <a href="https://github.com/SQ2KRR/SQ2KRR/blob/main/KONSTYTUCJA.md">Norme des projets (en polonais)</a></p>
