# Combien de réseaux faut-il pour apparier des politiques connues à des résultats anonymes ?

## Énoncé

Soit un **catalogue connu** de m historiques distincts sur p comparaisons binaires. Notons Y la matrice de signes, X la matrice obtenue en lui ajoutant une colonne constante. On impose rang X = p+1. Une observation par réseau suit le modèle linéaire avec constante

    z = P X b.

La permutation P et les p+1 coefficients b sont inconnus. Le décodeur connaît X et reçoit z. On doit retrouver à quelle ligne du catalogue appartient chaque observation, sans aucune paire étiquetée. Le critère est l’unicité pour presque tout b, au sens de la mesure de Lebesgue. Les coefficients d’un vrai modèle n’ont aucune obligation de respecter cette généricité.

**Le minimum de m, parmi tous les catalogues binaires de rang plein, est le suivant.**

| Comparaisons p | Taille minimale du catalogue |
|---|---:|
| 1, 2, 3 | Aucun catalogue de rang plein ne convient |
| 4 ou 5 | 8 |
| 6 et au-delà | p + 2 |

Le tableau combine une preuve générale et des vérifications finies en arithmétique exacte. Le [programme de preuve](minimum.py) n’emploie que la bibliothèque standard de Python. Les catalogues et bornes figurent dans [minimum.csv](minimum.csv). La minimalité concerne la possibilité de construire un bon catalogue, sans garantie uniforme pour toutes les listes de même taille.

## 1. La seule obstruction générique est une symétrie affine du catalogue

Soit V l’espace des colonnes de X. Une permutation Q des lignes préserve V si et seulement si QX = XT pour une matrice inversible T. La colonne constante impose à la première colonne de T d’être le premier vecteur de base. C’est exactement une transformation affine inversible qui permute les points du catalogue. On dit ici que la liste est rigide si seule l’identité convient.

Si Q est une symétrie non triviale, alors PXb = PQX T⁻¹b. Deux appariements différents sont toujours possibles. Réciproquement, pour chaque Q qui ne conserve pas V, l’intersection V ∩ QV est un sous-espace strict de V. Les b qui y envoient Xb forment un sous-espace strict. L’union sur les permutations est finie. En dehors de cet ensemble de mesure nulle, la rigidité suffit à l’identification. Si l’on dispose de plusieurs lectures formant une matrice de coefficients de rang p+1, ou de rang p après retrait de la constante, l’espace observé augmenté par la constante vaut exactement PV. La rigidité suffit alors pour toutes ces matrices.

À m = p+1, V est l’espace entier, donc toutes les permutations conviennent. En particulier, une étoile minimale, suffisante dans le modèle à lectures orientées et noyau symétrique défini positif de [C188](../prospectif/DemiCube.md), perd toute garantie ici. Le changement de classe de modèles est essentiel. Le cube complet reste également ambigu, puisque les symétries du cube préservent V.

## 2. Un seul coefficient de dépendance par ligne

On peut remplacer les signes par des bits 0 et 1 sans changer V. Avec m = p+2, l’orthogonal de V est une droite engendrée par un vecteur c de somme nulle. Une permutation stabilise V exactement lorsqu’elle envoie c sur c ou sur −c, car elle préserve sa norme. Il faut et il suffit donc que les coefficients de c soient tous distincts et que leur multiensemble ne soit pas invariant par changement global de signe.

Reste à construire X. Pour un c proposé, rassembler les indicatrices des sous-ensembles de coordonnées dont la somme des coefficients est nulle. Si ces colonnes binaires engendrent un espace de dimension m−1, on peut en choisir une base contenant la constante. Les p autres colonnes donnent un catalogue de dimension p. Réciproquement, tout catalogue réalisant c fournit une telle base. Un doublon de lignes serait une symétrie et est donc exclu par les conditions sur c.

**Deux bases de départ.** Les listes ci-dessous satisfont ce critère. Le nombre à la position i code les p bits de la ligne i en commençant par le bit de poids faible. Vérifier la somme des lignes pondérées par c et le rang de X suffit.

| p | c | Codes des lignes dans le même ordre |
|---|---|---|
| 6 | −6, −5, −2, −1, 2, 3, 4, 5 | 8, 52, 35, 18, 29, 38, 56, 0 |
| 7 | −6, −5, −4, −3, 1, 2, 4, 5, 6 | 104, 20, 2, 65, 37, 9, 78, 112, 0 |

**Passage de p à p+2.** Soit s la somme des coefficients positifs. Dans les deux exemples, puis à chaque étape, il y a au moins deux coefficients strictement positifs et deux strictement négatifs. Donc s dépasse chaque valeur absolue. Adjoindre à c les deux coordonnées s et −s. Elles sont neuves, et l’asymétrie du multiensemble subsiste. Prolonger la base par deux zéros et ajouter deux colonnes. La première marque les deux nouvelles coordonnées. La seconde marque les anciens coefficients positifs et la nouvelle coordonnée négative. Toutes les colonnes appartiennent au nouvel orthogonal de c. Les deux dernières sont indépendantes modulo les anciennes par leurs deux valeurs finales. Remplacer l’ancienne constante prolongée par sa somme avec la première des deux nouvelles colonnes donne la constante partout. On a ainsi la dimension voulue pour tous les p ≥ 6.

## 3. Exclure les plus petites dimensions

Pour m = p+2, le vecteur des cofacteurs signés obtenu en enlevant successivement une ligne de X engendre la droite précédente. Sa valeur absolue en chaque coordonnée est bornée par

    B(p) = plancher((p+1)^((p+1)/2) / 2^p).

En effet, transformer les p colonnes de bits en signes en présence de la constante multiplie la valeur absolue du déterminant par 2^p. La borne d’Hadamard appliquée à ces p+1 colonnes de signes donne le numérateur. Les bornes pour p de 1 à 5 sont 1, 1, 2, 3, 6. Pour les quatre premières, il ne reste aucune liste de p+2 entiers distincts dans cet intervalle qui somme à zéro et évite la symétrie globale. À p = 5, il en reste 74. Pour chacune, le programme énumère les sous-ensembles de somme nulle. Aucun ne donne la dimension requise pour l’ensemble de ses indicatrices.

Pour les tailles supérieures en dimensions 1 à 4, on ramène un sommet à zéro en inversant des bits, puis on énumère toutes les listes possibles jusqu’au premier témoin rigide. Une symétrie non triviale du cube qui conserve la liste de rang plein déplace nécessairement au moins un sommet de la liste. Elle permet un rejet rapide. Ce contrôle seul serait insuffisant, car une symétrie affine d’un sous-ensemble peut ne pas préserver tout le cube.

Le contrôle complet se fait sur H = X(XᵀX)⁻¹Xᵀ. Une permutation de lignes conserve V exactement lorsqu’elle conserve H en permutant les lignes et les colonnes ensemble. Le programme multiplie H par un dénominateur commun, puis énumère les bijections possibles. Une image doit préserver la diagonale, la ligne triée et chaque entrée vers un point déjà associé. Ces conditions ne suppriment jamais une véritable symétrie. La dernière vérification est exhaustive.

* En dimension 3, les 21, 7 et 1 listes contenant zéro aux tailles 6, 7 et 8 sont toutes rejetées. Les dimensions 1 et 2 sont déjà épuisées.
* En dimension 4, les 5 005 listes contenant zéro de taille 7 échouent. Parmi elles, 2 184 passent le filtre des symétries du cube. La liste 0, 1, 2, 3, 4, 7, 8, 13 de taille 8 est rigide.
* En dimension 5, la liste 0, 3, 11, 14, 21, 22, 25, 26 de taille 8 est rigide. Un seul témoin suffit après l’exclusion de la taille 7.

## 4. Pourquoi la garantie peut être pratiquement vide

Lorsque m = p+2, pour chaque permutation des lignes il suffit de calculer la valeur absolue du produit de la lecture par c permuté. C’est le résidu de projection à une constante de normalisation près. Dans le modèle exact, l’appariement vrai annule ce produit. En dimension sept, le choix artificiel de coefficients 1, 37, …, 37⁶ sur les signes sépare toutes les permutations de la bonne solution, car chaque coefficient entier d’un produit candidat est borné par la somme des valeurs absolues de c, soit 36. La réduction modulo 37 impose alors l’annulation successive de tous les coefficients. La lecture d’un seul bit, au contraire, laisse 17 280 permutations à égalité dans l’expérience exacte.

Pour un scalaire idéal z et un catalogue rigide donné, soit δ le minimum de la valeur absolue des produits concurrents. Une perturbation de chaque ligne inférieure à δ/(2‖c‖₁) préserve l’appariement si δ est strictement positif. La généricité ne donne aucune borne uniforme positive sur δ. Le [test exhaustif](scalaire.csv) montre que les petites banques de réseaux réellement ajustés échouent, même avec plusieurs lectures. L’ajustement de tous les paramètres de neuf modèles n’impose aucune relation affine exacte entre préférences et marges finales.

## 5. Portée et antériorité

L’identification sous transformations finies relève déjà de [Homomorphic Sensing](https://proceedings.mlr.press/v97/tsakiris19a.html). L’appariement par diagonales de projecteurs est lié à [LevSort](https://people.eecs.berkeley.edu/~courtade/pdfs/DenoisingLinearModels_ISIT2017.pdf). Le recours à l’appariement de graphes est également antérieur, notamment dans [R-local unlabeled sensing](https://arxiv.org/abs/1911.06382). L’énumération des configurations du cube a une littérature propre, dont [Equivalence Classes of Full-Dimensional 0/1-Polytopes with Many Vertices](https://arxiv.org/abs/1101.0410), qui traite les symétries du cube. Une équivalence affine de sous-ensembles doit être vérifiée séparément.

La question de priorité porte sur le minimum exact pour des catalogues binaires de rang plein avec constante et sur son usage en audit d’expériences d’apprentissage. La recherche bibliographique ciblée et la preuve locale ne suffisent pas à établir une priorité. Aucun des calculs n’autorise à identifier une préférence industrielle individuelle.
