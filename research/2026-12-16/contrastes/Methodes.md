# Rejouer et réfuter C200

## Périmètre

Les données viennent de la [campagne publiée](../prospectif/README.md) et les témoins numériques de [C199](../rangs/README.md). Conserver le répertoire parent complet avec ses sous-répertoires prospectif, anonyme, catalogues, rangs et contrastes. Les scripts lisent les fichiers relativement à leur propre chemin. Les relectures ne chargent aucun poids de modèle et n’effectuent aucun appel d’inférence. [Empreintes des données sources](../prospectif/SHA256SUMS) · [Empreintes de C200](SHA256SUMS)

* Les historiques à sept et neuf signes sont les parties de mesures/new-smol.json.gz, new-pythia.json.gz et new-third.json.gz. Le lecteur les concatène dans l’ordre, contrôle les empreintes des parties et décompresse en mémoire. [Génération](../prospectif/bank.py) · [Deux premiers modèles](../prospectif/tinyweights.py) · [Troisième](../prospectif/third.py).
* Les fiches de sortie Tülu sont [supervisé sans maths](../prospectif/mesures/rep-math.json), [supervisé complet](../prospectif/mesures/rep-sft.json), [sans persona](../prospectif/mesures/rep-persona.json) et [final](../prospectif/mesures/rep-rlvr.json). Les clés des bras renvoient à des indices de requêtes distinctes. Les répétitions internes d’un texte n’ajoutent aucune observation. [Construction des requêtes](../prospectif/social.py) · [Calcul de référence](../prospectif/social_eval.py).
* Réanalyse après ouverture. G réformé, révision b82ec7f34f2a17725e618676c1f79cf904729f67. G ultime désigne ici la coordination. Les notes suivantes retracent les changements d’objectif. Elles ont été réunies dans le même dépôt après calcul. Aucun préenregistrement, aucun examen externe revendiqué, aucun crédit de priorité.

## Vérification

Depuis ce dossier, avec les assertions activées et les fins de ligne LF. La première commande vérifie l’intégrité des fichiers, la figure et les principaux dénombrements. La deuxième reprend les certificats des trois cubes. Les suivantes contrôlent les bornes, le théorème explicite et les comparaisons Tülu. Python standard suffit à ce bloc.

```sh
python -B -X utf8 verifier.py
python -B -X utf8 preuves200.py
python -B -X utf8 precision_exacte.py --check
python -B -X utf8 universel.py --check
python -B -X utf8 tulu.py --check
python -B -X utf8 role.py --check
python -B -X utf8 figure.py --check
```

Calculs numériques réalisés avec Python 3.14.3, NumPy 2.5.5 et SciPy 1.18.1, un seul fil OpenBLAS. Pour vérifier le reste, utiliser ces bibliothèques et fixer OPENBLAS_NUM_THREADS à 1.

```sh
python -B -X utf8 objets.py --check
python -B -X utf8 certifier.py
python -B -X utf8 minimum.py --check
python -B -X utf8 transfert.py --check
python -B -X utf8 ordinal.py --check
python -B -X utf8 equilibre.py --check
```

Les comparaisons octet à octet de régressions et de solutions optimales non uniques peuvent varier avec les bibliothèques. Pour vérifier les preuves, privilégier la vérification des témoins enregistrés. Pour régénérer les tableaux dans une copie, exécuter dans l’ordre ci-dessous les programmes de chaque groupe sans l’option --check. Les lecteurs communs sont lire.py et les programmes importés du répertoire rangs. Les fichiers d’origine doivent rester disponibles. Le manifeste désigne les valeurs distribuées.

1. succession.py, canaux.py, coordonnees.py, globaux.py, residu.py, preuves200.py --write, precision_exacte.py et universel.py.
2. transfert.py, banques.py, puissances.py, palier.py, couverture.py, multiple.py, minimum.py, certifier.py, ordinal.py et equilibre.py.
3. tulu.py, role.py, objets.py et figure.py.

## Vérifications discriminantes

Le solveur flottant suggère un seuil ou un support de certificat. Les inégalités strictes du seuil sont contrôlées sur des entiers. Pour une impossibilité, la somme pondérée positive de lignes signées est nulle. Un produit scalaire strictement positif sur chaque ligne conduirait à une contradiction. Le premier essai global de degré deux sur SmolLM2 AdamW avec probabilité conditionnelle reste marqué « open » dans globaux.csv. La lecture conjointe des quatre possibilités après cinq signes lève ce doute dans residu.csv. Les 384 comparaisons de ce dernier bloc gardent même les accords.

[preuves200.py](preuves200.py) vérifie 271 tests de fermeture ou de regroupement, 582 tests de coordonnées, neuf systèmes globaux ou réduits et 979 tests sur 399 ensembles de mesures. Les coordonnées transformées en nombres binaires sont conservées en hexadécimal. [precision_exacte.py](precision_exacte.py) encadre en plus les transformations analytiques par fractions avec arrondi extérieur et borne du reste de Taylor. Pour 215 contrôles sur quinze combinaisons non linéaires, l’écart numérique maximal est inférieur à 5,05 × 10⁻¹⁵ et le rayon certifié le plus petit dépasse 3,75 × 10⁻⁷. Cette vérification part des marges enregistrées et ne couvre aucune variabilité de réentraînement.

[certifier.py](certifier.py) vérifie les 15 517 coupures pertinentes des cas stricts, les transformations fixes, les 512 essais de puissances et 96 essais de marche. Les intervalles analytiques sont projetés sur une grille de pas 2⁻⁹⁶ avec erreur contrôlée. La première grille de pas 2⁻¹²⁸ était trop fine pour la largeur de certains encadrements. Les égalités du témoin de duplication sont celles de la lecture numérique. [minimum.py](minimum.py) recalcule les masques de cycles puis les rivaux explicites. Le prolongement par interpolation est aussi utilisé pour les observations auxiliaires qui tombent entre deux bornes choisies sur les seules banques complètes.

Les témoins incluent XOR, les observations identiques à signes contraires, les colonnes dupliquées et la base indicatrice. Pour les cycles, les contrôles comportent des permutations exhaustives sur petits cas, une égalité et un cycle strict sans échange favorable. Le test simultané sur Tülu commence par deux inversions possibles séparément et incompatibles ensemble. Les procédures statistiques réapprennent l’ordre après brouillage. Ce sont des contrôles de calcul et de spécification, sans validation externe.

## Chemin des hypothèses

[Plan de départ](Plan.md) · [Transfert après les fermetures](Transfert.md) · [Sélection des changements de mesure](Coordonnees.md) · [Bloc résiduel et limite théorique](Restes.md) · [Affectation](Banques.md) · [Puissances](Commune.md) · [Montées communes](Paliers.md) · [Comparaisons ordinales](Invariant.md) · [Coupures équilibrées](Equilibre.md) · [Retour à Tülu](Retour.md) · [Rôles et données manquantes](Role.md).

La proposition de lecture à degré minimal, la sensibilité de l’affectation selon une calibration commune et les signes des différences Tülu ont des unités d’analyse différentes. Toute extrapolation aux modèles industriels, à d’autres formulations ou à la cause historique demande des données supplémentaires.
