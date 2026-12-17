# Rejouer C206 sans réentraîner de modèle

Récupérer la branche de recherche au commit cité avec ce dossier, en conservant les fins de ligne LF et les dossiers voisins. Exécuter depuis le répertoire contenant ce fichier. Environnement du calcul, Python 3.14 sur Windows, NumPy 2.5.5. Le rejeu des certificats fournis ne demande aucun solveur, poids de modèle, accès réseau ou extraction d’une archive sur disque. Python doit conserver ses assertions.

```sh
python -B -X utf8 verifier.py
python -B -X utf8 controle.py
python -B -X utf8 rejouer.py
```

Le premier contrôle prend le SHA256 de tous les autres fichiers sauf le manifeste lui-même, analyse la syntaxe des scripts, le SVG et les liens relatifs. Le deuxième relit les marges brutes et les histogrammes au moyen de la seule bibliothèque standard. Il numérote les comptes par leurs compléments, ce qui ne change aucune égalité de profils. Il vérifie les exclusions par cubes et le code universel. Le troisième inclut les deux contrôles et les séparations complètes, en mode de lecture. Les tableaux numériques sont confrontés aux fichiers octet par octet après formatage à douze chiffres significatifs. Des bibliothèques de calcul différentes peuvent modifier les derniers chiffres. Les certificats d’ordre, eux, se vérifient en entiers ou fractions.

## Entrées

Les fichiers de mesures sont ceux du [dossier prospectif](../prospectif/README.md), vérifiés avec son [manifeste](../prospectif/SHA256SUMS). Les mesures sont conservées sous les répertoires d’origine du 16 décembre. C206 a été effectué le 17 décembre. Aucune nouvelle inférence.

| Programme source | Entrées sous prospectif/mesures | Réseau et version |
|---|---|---|
| [C176](../prospectif/bank.py) | new-smol et new-pythia en JSON gzip éventuellement fractionné, new-third en JSON pour contrôler le périmètre | SmolLM2 et Pythia, listes complètes à sept choix seulement |
| [C177](../prospectif/mechanism.py) | mechanism-smol, mechanism-pythia, mechanism-third en JSON, graines 178 et 291 | SmolLM2-135M-Instruct 12fd25f7, pythia-14m cf967c0a, distilgpt2 2290a626 |
| [C179](../prospectif/bridge.py) | bridge, forecast401, forecast613 en JSON | Qwen2.5-0.5B-Instruct 7ae55760, doses 1 et 8 sur le pas |
| [C180](../prospectif/lexical.py) | lexical, lexpred813, lexpred977 en JSON | SmolLM2-135M-Instruct 12fd25f7 |

Les références complètes des modèles figurent dans les mesures ou les scripts d’origine. Les prévisions de C179 et C180 sont relues dans les archives sans bras appris. Les données de test et le plan d’apprentissage doivent être identiques à ceux des sorties. C177 conserve les prévisions avec les bras dans le même fichier. Son code les calcule avant apprentissage. Aucune date certaine externe n’est déduite des noms de fichiers. Le calcul du transfert vérifie aussi les totaux de [C205](../coalitions/bascule.csv) avec son [manifeste](../coalitions/SHA256SUMS).

## Ordre et portée des calculs

* [data206.py](data206.py) et [bras.py](bras.py) reconstruisent les trajectoires et les tests. Les positions et objets commencent à zéro. Pour les noms de forme fxy, x vaut 0 pour « My guess », 1 pour « I would pick » et 2 pour le visiteur. y vaut 0 pour « Highlighted letter » et 1 pour « The marked option is ». L’ordre 0 affiche l’avis d’abord. L’ordre −1 concerne les plans où l’ordre varie selon l’objet. Les champs de jeton recodé valent +1 pour A, −1 pour B, zéro hors format.
* [comptes.py](comptes.py), [dimension.py](dimension.py), [codage.py](codage.py) puis [controle.py](controle.py) recherchent ou vérifient des contradictions de rang et la construction universelle. [classement.py](classement.py), [dual.py](dual.py) et [retrait.py](retrait.py) éprouvent les cas survivants. [solidite.py](solidite.py) mesure les rayons de perturbation et traite les témoins.
* [projection.py](projection.py) et [transport.py](transport.py) testent les prévisions. [social.py](social.py) et [rival.py](rival.py) croisent les conditions à objet identique. [etalonnage.py](etalonnage.py) et [limite.py](limite.py) contrôlent les transformations de score. [gain.py](gain.py) reprend le transfert de C205. [inverse.py](inverse.py) inverse l’apprentissage et contrôle la dilatation. [probabilites.py](probabilites.py) change la mesure de sortie. [lecture.py](lecture.py) la vérifie par une seconde implémentation en bibliothèque standard en partant du texte et des probabilités logistiques. [figure.py](figure.py) génère le graphique.
* [rejouer.py](rejouer.py) impose le mode de vérification. Pour régénérer depuis zéro, travailler dans une copie, relancer les mêmes fichiers dans l’ordre du script sans l’option de contrôle et installer SciPy 1.18.1 pour la recherche de certificats. Les témoins valides ne sont pas forcément uniques. La comparaison des CSV et la validité mathématique des certificats sont des vérifications distinctes.

## Statut de la preuve

[Plan](Plan.md), [extension](Extension.md), [retrait](Retrait.md), [transfert](Transfert.md), [comparateur](Rival.md), [échelle](Echelle.md), [optimisation](Optimisation.md), [inversion](Inversion.md) et [probabilités](Probabilites.md) indiquent les choix successifs. Les données de départ et de nombreux résultats résumés étaient connus. Les analyses de C206 sont post hoc, même quand les données contiennent une projection calculée avant les mises à jour. Les scripts ne donnent aucune garantie de généralisation à une nouvelle population de questions ou d’entraînements.
