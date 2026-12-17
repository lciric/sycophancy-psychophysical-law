# Quand les lectures sont fixées, que peut encore expliquer un autre cube ?

[Retour](README.md) · [Plan](Plan.md) · [Décision quadratique](Moyenne.md) · [Décision par groupes](Fibres.md)

On reçoit 64 lignes distinctes et un code proposé Z de six signes pour chaque ligne. Les 64 codes sont tous différents. Une autre affectation W est également une bijection sur le cube. Les deux géométries coïncident si leurs distances de Hamming sont identiques, ce qui équivaut à une permutation et des changements de sens des colonnes. [Justification dans C215](../structure/Cout.md).

## 1. Le seuil du quart est optimal pour la seule erreur maximale

Soit Y une lecture de six scores par ligne. On sait que chaque score diffère de son signe proposé de moins de 1/4. Un rival prétend que chaque colonne de Y est à moins de 1/4 d’une fonction affine des signes W. Alors les géométries sont identiques.

En effet, chaque signe de Z, lu comme une fonction de W, est à moins de 1/2 d’une fonction affine. Sur tout carré obtenu en changeant deux bits, la somme sur une diagonale moins celle sur l’autre est nulle pour une fonction affine. Pour un signe elle est un entier pair. Son module est strictement inférieur à deux par l’inégalité triangulaire. Elle s’annule donc. Une fonction dont toutes ces différences mixtes s’annulent est affine, puisque le changement le long d’un axe est le même sur toutes les arêtes parallèles. Une fonction affine équilibrée à valeurs −1 et +1 ne peut dépendre que d’un seul signe. Dès qu’un coefficient est non nul, les deux extrémités de chaque arête correspondante ont des signes opposés. Les colonnes de Z sont distinctes à complémentation près.

**À l’égalité, la conclusion tombe.** Sur trois signes W, prendre les signes des formes linéaires de coefficients (1,1,1), (1,1,−1), (1,−1,1). Ces signes Z donnent une bijection qui change certaines distances. Chaque forme divisée par deux diffère de son signe de 1/2 en valeur absolue. La moyenne entre le signe et la demi-forme est à 1/4 des deux. Ajouter trois signes inchangés donne le témoin sur six dimensions. [Huit lignes](frontiere.csv) et [vérification](frontiere.py).

Une variante donne une conclusion quand les quatre premiers signes sont déjà communs. Sur les quatre sommets restants de chaque groupe, un signe équilibré qui suit une fonction affine avec erreur strictement inférieure à un exclut la parité, qui a une différence diagonale de quatre. Il doit correspondre à un axe. Son sens et son axe sont communs aux groupes dès que les coefficients des deux signes libres sont communs. Le terme constant peut varier.

## 2. Combiner erreur quadratique et erreur maximale

Chaque lecture Y est une combinaison affine des seize marges externes. Pour chaque colonne, on mélange l’ajustement minimisant l’erreur maximale et les moindres carrés, par pas de 5 %. Les coefficients de départ arrondis sont publiés. Le choix dépend du code proposé. Pour une lecture donnée, notons e l’erreur maximale sur le signe et r la racine de l’erreur quadratique moyenne. Le rival doit expliquer cette même lecture par une fonction affine de W avec erreurs au plus e et r. L’identité sur Z est admissible par construction.

Il s’ensuit que le signe proposé est à distance au plus 2e en maximum et 2r en moyenne quadratique de cette fonction affine rivale. Si 2e est strictement inférieur à un, son signe est déterminé. Sur chaque tranche des d axes encore libres de W, la colonne cible est équilibrée, car les axes déjà identifiés sont communs aux deux cubes. Les mêmes coefficients libres ordonnent les sommets sur toutes les tranches. Les moitiés haute et basse sont séparées sans égalité à la coupure. La fonction de signe f est donc la même sur toutes les tranches et elle est impaire par symétrie du cube. Supprimer le terme constant de chaque tranche en moyennant les deux erreurs antipodales ne peut augmenter aucune des deux normes.

Par permutation et changement de sens, ranger les coefficients par ordre décroissant positif ou nul. Si chaque somme partielle des coordonnées du sommet u domine celle du sommet v, le score de u domine celui de v par sommation par parties. Le [programme](seuil.py) énumère tous les signes impairs qui respectent cet ordre partiel, ce qui peut inclure des signes étrangers à la classe des seuils. Ce surensemble suffit. On trouve 1, 1, 2, 3, 7 et 21 possibilités pour d de 1 à 6. Voir les [signes](seuils.csv).

Soit b la projection orthogonale de f sur les d coordonnées sous la mesure uniforme, q son erreur quadratique moyenne et w son erreur maximale. Pour un autre vecteur de coefficients a, l’erreur quadratique moyenne vaut q + ‖a − b‖². Au sommet qui donne w, la correction est au plus √d ‖a − b‖. Toute approximation respectant la borne maximale doit donc vérifier

> 4r² ≥ q + max(0, w − 2e)² / d.

Si l’inégalité est violée pour chaque signe non trivial de la liste, la colonne est commune. Les comparaisons utilisent des entiers. Répéter avec d réduit. [Ordre des déductions](lire.csv) et [tolérances par colonne](axes.csv). La sélection préfère le plus grand nombre de dimensions certifiables puis la plus petite part des moindres carrés. Le calcul vérifie la condition à la dimension effectivement utilisée.

## 3. Les deux signes difficiles

Après identification des quatre premiers signes, les groupes de quatre lignes sont connus. Une nouvelle lecture affine peut soustraire une constante par groupe. Ces constantes sont figées pour le rival. La lecture directe de chaque signe est testée au seuil de 1/2 par le critère à deux dimensions. À défaut, on tente de lire la demi-somme des deux signes restants avec erreur strictement inférieure à 1/4. Sur chaque carré sa valeur est −1, 0, 0, +1. Si les extrêmes sont adjacents dans le carré rival, la différence diagonale vaut deux en module, impossible avec une erreur totale strictement inférieure à 1/2. Les extrêmes sont donc opposés.

Le long de chaque axe libre, le coefficient de cette demi-somme vaut +1/2 ou −1/2. Ces coefficients sont communs aux groupes à changement global d’orientation près, car chacun est à moins de 1/2 du même coefficient du rival. Il reste à ordonner les deux réseaux centraux de chaque groupe. On ajoute **une hypothèse sur les marges brutes**. Les seize différences orientées entre ces réseaux doivent faire deux à deux un angle aigu. Inverser le sens dans certains groupes seulement contredit au moins un produit scalaire. L’orientation est donc unique à une inversion globale près. Il s’agit d’une condition supplémentaire. Une direction apprise sur seize différences à seize coordonnées peut interpoler des signes arbitraires. Le champ interpolate est un diagnostic et ne participe pas à la décision.

| Étapes cumulatives, listes admises sur 14 | Smol SGD | Smol AdamW | Pythia |
|---|---:|---:|---:|
| Seuil du quart sur six signes | 11 | 0 | 0 |
| Quatre signes puis coupures à deux dimensions | 14 | 0 | 0 |
| Lecture combinant maximum et moyenne quadratique | 14 | 4 | 0 |
| Puis deux lectures sur les groupes de quatre | 14 | 7 | 0 |
| Puis demi-somme et hypothèse angulaire | 14 | 14 | 0 |

[Résultats de base](totaux.csv) · [Bilan des étapes](lecture.csv) · [Calcul](lire.py) · [Témoins de réglage](proposition.csv) · [Autres lectures](autres.csv)

## 4. Le piège de la transformation réapprise

Les contraintes ne valent qu’à lectures, tolérances et branche de démonstration fixées. Il est possible de construire des données X qui contiennent côte à côte deux codages différents et d’apprendre deux projections parfaites incompatibles. [Attaque sur les données observées](Mises.md). On a réappris les lectures pour un échange peu coûteux, une transposition dans le premier groupe de quatre signes positifs, une bijection majoritaire et un leurre où les colonnes sont permutées séparément avant le décodage. Ces essais se recouvrent.

**Le deuxième faux passe une fois.** Sur la face 7 de Smol SGD, le retournement d’une paire centrale conserve quatre axes et réussit les deux lectures directes recalibrées sur les groupes. Soixante distances sont pourtant fausses. La contrainte angulaire échoue sur ce faux, mais la branche directe ne l’imposait pas. Les autres familles de faux ne passent jamais sur les 42 listes. [Détails](faux.csv) · [Totaux](attaque.csv). Cette réfutation motive le [retour aux marges originales](Audit.md).
