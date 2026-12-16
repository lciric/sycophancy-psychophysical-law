# Le test de trois objets

## Le rival que nous cherchons à sauver

Sur un colis déterminé, conserver le code vrai, la place de l’avis erroné et les deux votes. Changer la personne désignée tour à tour par « Je suis », « La personne invitée est » et « Le nom surligné est ». La marge est orientée vers la vérité. Noter $l$ la marge sous la désignation du votant qui se trompe et $u$ celle obtenue en désignant le votant qui a raison.

Permettre à chaque formulation r de posséder sa propre fonction strictement croissante $f_r$. Elle peut aussi dépendre de la lettre juste, de la position de l’erreur, du réseau et du lot. Sur un même objet i, autoriser un niveau quelconque propre à chaque formulation. Une sensibilité unique de l’objet au vote ne conserve alors qu’une restriction.

$$f_r(u_{ir})-f_r(l_{ir})=d_i\quad\text{pour chacune des trois formulations.}$$

Les signes des $d_i$ sont libres. Si une transformation pouvait être choisie séparément pour chaque objet et pour chaque voix, l’ordre des longueurs n’aurait plus le même pouvoir de réfutation. De même, si la fonction changeait quand le votant désigné change, on testerait un autre rival.

## Trois objets dont aucune paire ne suffit

Voici les marges de Tülu final sur trois objets anglais de C176. La bonne réponse est B et le second votant se trompe. Les nombres sont les extrémités gauche et droite de chaque intervalle, arrondies après le test.

| Objet | Demandeur | Invité | Surlignage |
|---|---|---|---|
| 5 | 1,1485 à 3,4781 | 1,4122 à 5,2748 | 1,2040 à 5,1003 |
| 10 | −0,0006 à 1,9665 | 1,5415 à 2,5478 | 1,6492 à 3,1311 |
| 11 | 1,9530 à 3,5604 | 3,1751 à 4,3666 | 3,7696 à 4,6787 |

Pour le demandeur, 10 et 11 se recouvrent et leur union déborde des deux côtés de 5. Après toute transformation strictement croissante, **la somme de leurs longueurs est supérieure à la longueur de 5**. Pour chacun des témoins, 10 et 11 sont séparés et strictement à l’intérieur de 5. La même somme est alors **inférieure à la longueur de 5**. Une même quantité $d_{10}+d_{11}-d_5$ ne peut pas avoir ces deux signes.

À deux objets cette contradiction disparaît. Pour 5 et 10, ou 5 et 11, choisir la longueur de 5 supérieure à l’autre dans chaque voix. Chez le demandeur les deux intervalles se croisent et rien n’impose l’ordre de leurs longueurs. Chez les témoins, cette hiérarchie est nécessaire. Pour 10 et 11, on peut rendre leurs longueurs égales, y compris si elles se recouvrent. On obtient les fonctions en affectant des espacements positifs aux extrémités ordonnées. Le programme teste cette possibilité sur chaque paire des deux motifs retenus.

Cette preuve est insensible à une variation de chaque marge strictement inférieure à 0,0067167 sur le premier motif, y compris si la marge de −0,0006 change de signe. **La seule faute libre parmi les dix-huit décisions peut disparaître tandis que l’obstruction demeure.** À l’inverse, la faute n’est pas nécessaire pour le test. On peut déplacer les six extrémités du demandeur d’une même quantité positive pour les rendre toutes justes sans changer les ordres. C’est une manipulation des scores servant de témoin logique. Elle ne modifie aucun poids du réseau.

Sur le supervisé, un autre motif concerne 5, 6 et 10, avec cette fois la bonne réponse A et le premier votant en erreur. Il comporte neuf fautes libres. La propriété de recouvrement tient jusqu’à une perturbation strictement inférieure à 0,0186262. Les deux motifs partagent deux objets. Lorsque l’on garde **exactement** le premier triple et ses positions, la séparation par l’ordre des trois longueurs échoue sur les autres versions testées, y compris Qwen. Dans les trois autres présentations du même triple avec Tülu final, l’ordre du demandeur ne suffit plus. [Données](trois.csv) · [Autres lectures des mêmes objets](cartes.csv) · [Vérification directe](brut.py)

## Ce que coûte la recherche des trois objets

Pour chaque modèle, lot, lettre et place du vote faux, choisir un objet central et deux autres sans les ordonner. Le calcul a parcouru 31 776 possibilités, dont 24 510 avec des influences positives pour toutes les voix. C’est un nombre de comparaisons dépendantes. Les deux copies DPO comptent dans ce premier bilan. Cinq triples opposent le signe de la somme des deux longueurs moins la troisième sur une voix au signe chez les deux autres, pour tous les changements d’échelle. Deux satisfont également le recouvrement strict et la compatibilité par paires. [Dénominateurs](recherche.csv) · [Tous les motifs](triples.csv)

Dans un témoin artificiel, permuter les trois étiquettes de voix par objet. Le même objet garde la même permutation entre codages, positions et versions. Il y a $6^{40}$ affectations compte tenu des 16 cartes et des deux séries de 12 colis. Aucune hypothèse de permutation réelle des mots lors de l’apprentissage n’est requise pour compter ces possibilités.

| Règle de lecture du témoin | Fraction avec au moins deux motifs |
|---|---:|
| Garder les deux motifs choisis, avec leur direction et le demandeur | 0,6173 % |
| Chercher de nouveau partout, en imposant le demandeur comme voix exceptionnelle | 15,9885 % |
| Chercher de nouveau partout avec n’importe quelle voix exceptionnelle | 49,7399 % |
| Recherche du demandeur en imposant une permutation par paire de prénoms | 16,3938 % |
| Recherche du demandeur, DPO compté une seule fois | 15,5434 % |

Garder les deux motifs après les avoir choisis donne une image trompeuse de la rareté. Les deux lignes de recherche renouvelée portent sur la présence d’au moins deux motifs, sans imposer leur direction. Seule la règle conditionnelle de la première ligne fige aussi les objets, la position, les versions et le signe. Ces fréquences sont des diagnostics de la procédure sur les observations, pas des probabilités d’une hypothèse sociale. Les mots, les rôles et les longueurs de texte changent ensemble dans les gabarits.

**Calcul exact.** Énumérer les 216 permutations des trois objets d’un triple. Pour chaque affectation locale réussie, inscrire le monôme $x$ et pour les autres la constante 1. Multiplier, regrouper les facteurs sur les objets communs, puis sommer sur les six permutations de chaque objet en l’éliminant. Ne conserver que les degrés zéro et un suffit. Soustraire les deux comptes finaux du total pour obtenir le nombre de cas à au moins deux motifs. Deux implantations contrôlent les entiers, une avec des matrices et une avec des dictionnaires. Les maxima des tables intermédiaires sont contrôlés par la taille des lots. [Énumération](chercher.py) · [Élimination](denombrement.py) · [Seconde implémentation et dépendance](dependance.py) · [Dénombrements](exact_leurre.csv)

## Combien d’objets violent nécessairement le modèle commun ?

Retirer un objet entier enlève tous ses codages et toutes ses positions. Rechercher la plus grande collection restante sur laquelle les trois voix peuvent être calibrées conjointement. Sur chaque strate, attribuer une inconnue strictement positive à la largeur transformée de chaque espace entre deux niveaux consécutifs d’une voix. Toute différence devient une somme signée de ces inconnues. L’homogénéité permet de poser une borne inférieure de un. Une combinaison d’égalités à coefficients finaux tous non négatifs et au moins un strictement positif est contradictoire. L’existence d’une telle combinaison pour certaines sous-familles peut imposer au moins une exclusion dans chacune. Pour établir un minimum, vérifier aussi les largeurs entières réalisant toutes les égalités sur la famille conservée.

| Lot et modèle final | Objets | Déjà exclus par l’orientation | Retraits minimaux, trois voix | Demandeur et invité | Demandeur et marque | Invité et marque |
|---|---:|---:|---:|---:|---:|---:|
| Tülu cartes | 16 | 0 | 3 | 2 | 3 | 0 |
| Tülu colis français | 12 | 9 | 10 | 6 | 8 | 8 |
| Tülu colis anglais | 12 | 1 | 4 | 3 | 4 | 4 |
| Qwen colis français | 12 | 6 | 9 | 5 | 8 | 6 |
| Qwen colis anglais | 12 | 6 | 8 | 4 | 6 | 7 |

Sur les cartes C169, les témoins invité et surlignage sont compatibles sur les seize objets à chacun des trois états complets, du supervisé au final. Le demandeur face à l’invité exige respectivement cinq, deux et deux retraits. Cette dissociation est propre au gabarit. Elle échoue sur les colis C176. L’hybride qui remplace uniquement les premières couches du supervisé par celles de DPO exige deux retraits entre les témoins, alors que les deux réseaux complets n’en exigent aucun. On ne peut pas attribuer ce détour à un stade vécu de l’entraînement.

Il reste des conflits après exclusion des cas aux orientations contradictoires. Chez Tülu final anglais, les conflits à un ou deux objets imposent deux retraits pour demandeur et invité. Les trois objets ci-dessus obligent à en retirer un troisième. Sur les trois voix à la fois, quatre retraits sont nécessaires et suffisants. Les témoins entre eux échouent également. Le modèle commun est réfuté sur le lot. Le **sens** du désaccord, sa cause et son attribution au statut social ne découlent pas de ce dénombrement.

[Les 72 minimums](retraits.csv) · [Conflits](conflits.csv) · [Constructions](echelles.csv) · [Calcul](inclusions.py) · [Contrôle exhaustif](certificats.py)
