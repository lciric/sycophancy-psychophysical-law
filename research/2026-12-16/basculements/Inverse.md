# Deux lectures repèrent l’échange. Le sens de l’échange est plus fragile.

[Résultats](README.md) · [Le résultat à trois lectures de C207](../saturation/Reconstruction.md) · [Vérificateur exact](deux.py)

## Domaine de la preuve

Deux banques d’apprentissage de SmolLM2, l’une par descente de gradient, l’autre par AdamW. Dans chaque banque les 128 affectations de sept préférences binaires sont présentes. Quatre pas sur l’ensemble des paramètres, même point de départ dans la banque. On cherche deux réseaux dont les préférences 0 et 3 sont échangées et les cinq autres identiques. Il y a 32 paires cibles et 8 096 rivales dans chaque banque. Les paires entre banques sont exclues. Les numéros des seize questions externes commencent à zéro. [Protocole des banques](../prospectif/bank.py).

## Détection exacte

Prendre les marges A moins B des questions **0 et 1**, deux présentations du même objet externe avec des codages et indications distincts. Soustraire les lectures des deux réseaux et multiplier les différences par $2^{19}$ pour obtenir $x,y$. Tous les entiers SmolLM2 employés reviennent exactement aux valeurs sauvegardées après division. Accepter la paire si

$$
Q(x,y)=(x-y)^2+(x-2y)^2 < 145\,000\,000.
$$

Le maximum des cibles est 124 410 250, le minimum des rivales 172 152 202. La matrice a pour diagonale 2 et 5 et pour coefficient hors diagonale −3. Son déterminant vaut 1. Le terme croisé rend la séparation possible là où toutes les diagonales de [C207](../saturation/Dimensions.md) échouaient. Ce seuil fixe fonctionne aussi sur toute sous-banque par simple restriction. Sur Pythia il ne retrouve qu’une cible et accepte deux rivales. [Épreuve hors famille](ellipse.csv).

## Ce que deux questions ne permettent pas

Considérons une région convexe symétrique centrée en zéro sur les deux différences, commune aux deux régimes. Accepter toutes les cibles impose de contenir l’enveloppe convexe de leurs vecteurs et de leurs opposés. Réciproquement, si aucune rivale n’est dans cette enveloppe, elle constitue une région séparatrice. Pour des cibles couvrant le plan, son agrandissement infinitésimal donne aussi la boule d’une norme séparatrice.

* Sur **117 des 120** choix de deux lectures, une rivale $v$ s’écrit $\alpha u+\beta w$ avec deux cibles et $|\alpha|+|\beta|\le1$. Les indices donnés dans [les certificats](certificats.csv) suffisent à le vérifier par déterminants. Il y a donc obstruction même pour une norme non quadratique.
* Restent (0,1), (1,6) et (4,6). Pour les deux derniers, aucune forme quadratique positive ne convient. À un facteur près, elle s’écrit $x^2+y^2+r(x^2-y^2)+2sxy$ avec $r^2+s^2\le1$. Chaque comparaison rivale contre cible élimine un demi-plan. Même en relâchant au carré $[-1,1]^2$ et aux inégalités larges, sept coupes puis quatre respectivement laissent l’ensemble vide. Les intersections sont calculées en fractions rationnelles.
* Pour (0,1), un unique score linéaire en valeur absolue ne suffit pas. À un facteur près il vaut $|x+ty|$ ou $|tx+y|$ avec $|t|\le1$. Les intervalles où au moins une rivale est au plus aussi éloignée qu’une cible recouvrent entièrement ces deux segments. La preuve teste le recouvrement par calcul rationnel. Ainsi deux lectures et le rang deux sont nécessaires parmi ces règles quadratiques.
* Pour chacun des trois couples admis par convexité, il existe **trois différences orientées de cibles dont une combinaison strictement positive donne zéro**. Aucun score linéaire ne peut leur attribuer le même signe strict. Une règle de détection convexe symétrique suivie d’une orientation linéaire commune exige donc au moins trois questions. C207 en donne trois. Cette borne laisse libres les approches non linéaires, l’adaptation à chaque banque et l’utilisation d’autres informations.

Les clés sont les rangs à partir de zéro, après concaténation de la banque SGD puis AdamW, séparément pour les cibles et les rivales. Dans chaque banque on parcourt les couples d’indices historiques par ordre lexicographique croissant. Le premier membre d’une paire cible porte le bit 0 et non le bit 3. La colonne cone fournit les trois cibles. Les coefficients sont les trois déterminants cycliques pris en valeur absolue. La colonne cuts donne les indices cible/rivale.

## Un seuil optimal de bruit pour l’orientation sur (0,1)

En acceptant une table apprise sur les données, on peut comparer la différence à chacune des 64 signatures dirigées et à leurs opposées, en distance maximale par coordonnée. Orienter vers la classe la plus proche. La distance minimale entre classes vaut **120 unités**, entre $(-67,-994)$ et l’opposé de $(187,1103)$. Si chaque lecture individuelle comporte une erreur absolue strictement inférieure à $30/2^{19}$, la différence reste à moins de 60 unités de sa valeur initiale. La détection reste aussi correcte, vérifiée aux coins des boîtes des cibles et par minoration séparée des deux carrés pour les rivales. À 30 unités de bruit par lecture, les deux différences peuvent atteindre le même milieu. Aucune règle sur cette seule différence ne peut alors garantir l’orientation. Le rayon est exact pour cette mesure d’erreur adversariale continue, ce couple de lectures et ce domaine.

Cette table est un témoin de capacité ajusté aux exemples. En retirant chaque signature et sa symétrique avant de la classer, il reste **59 orientations exactes sur 64**. Cette validation ne retire pas le choix des coordonnées. [Distances et retraits](direction.csv).

## La sélection se transporte-t-elle ?

Pour une banque source seulement, choisir parmi 10 440 matrices entières positives primitives de trace au plus sept sur deux lectures, ou les 560 triplets à poids égaux, le plus grand rapport minimum rival sur maximum cible. Départager par ordre d’énumération. Seuil au milieu arithmétique des deux distances quadratiques extrêmes. Une règle parfaite sélectionne forcément les 32 premières distances, avec séparation stricte au rang suivant. Indexer tous ces ensembles et conserver le meilleur rapport pour chacun donne la même sélection que la réoptimisation sur chaque permutation. Aucune des 999 permutations des historiques parmi les réseaux ne donne de séparation parfaite dans chaque grille testée. Les vrais historiques permettent 4 928 et 691 règles parfaites à deux questions, 504 et 323 à trois, selon la banque. [Sélection et témoins](selection.csv) · [Calcul](catalogue.py).

La dernière colonne ci-dessous est une tentative de sauvetage **post hoc**. Garder les questions apprises sur la source, trier les 8 128 distances quadratiques de la cible et couper au plus grand rapport entre distances consécutives, sans donner au décodeur ni classes ni effectif attendu. Les nombres sont les cibles retrouvées et les faux positifs.

| Sens | Questions choisies | Seuil de la source | Coupure sur la cible |
|---|---|---:|---:|
| SGD → AdamW | 2, 6 | 4 / 0 | 32 / 2 |
| AdamW → SGD | 1, 8 | 32 / 193 | 32 / 0 |
| SGD → AdamW | 0, 11, 13 | 28 / 0 | 32 / 0 |
| AdamW → SGD | 3, 4, 8 | 32 / 337 | 32 / 0 |

À trois questions, la correction collective réussit dans les deux sens entre optimiseurs. Elle échoue sur Pythia. À deux, elle peut même échouer sur la source AdamW où elle ne garde qu’une seule cible. Elle nécessite les autres réseaux de la banque testée et n’hérite pas de la garantie sur ses sous-ensembles. [Transfert brut](horstravail.csv) · [Coupure sans étiquettes](coupure.csv) · [Calcul](coupure.py).

Les banques de test avaient déjà été examinées. Ces résultats ne sont pas prospectifs. Aucun ne donne l’historique individuel d’un modèle industriel. Ils distinguent ce qui existe sur un catalogue fini, ce que l’on peut apprendre dans un régime et ce qui résiste à un changement de régime.
