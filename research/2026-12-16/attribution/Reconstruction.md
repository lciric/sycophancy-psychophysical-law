# Une seule marge par réseau. Une garantie exacte et un échec de transport

[Retour au bilan](README.md) · [Test initial](Plan.md) · [Détour par le triangle](Triangle.md) · [Passage à un scalaire](Une.md) · [Essai à quatre réseaux](Detour.md)

## 1. Que voit-on, que faut-il retrouver ?

[Deux banques SmolLM2](../basculements/Inverse.md) de 128 réseaux entraînés sur les mêmes sept décisions binaires, avec quatre pas sur tous les paramètres, une banque par régime SGD ou AdamW. On ne mélange jamais les banques dans une même observation. Identifiants historiques de 0 à 127. La cible relie les historiques qui n’échangent que les choix 0 et 3, différents au départ. En notation binaire, le XOR vaut 9 et l’un des deux indices masqué par 9 vaut 1. Les 32 arêtes cibles sont disjointes. Il faut retrouver **toutes les arêtes présentes, y compris aucune**, puis identifier l’extrémité dont le masque vaut 1. Retirer des réseaux signifie cacher des sorties, sans réentraîner les autres.

Ne lire que la marge A−B de la question externe 0 de chaque réseau. Les identifiants sont cachés. On sait quelle lecture revient à quel réseau observé, sans connaître son histoire. On connaît le catalogue d’apprentissage complet, valeurs et cibles des deux banques, mais on ignore de quelle banque provient le lot. Un même gain strictement positif et une même constante, inconnus, affectent toutes les lectures du lot. Deux expériences distinctes sont étudiées.

* **Source**. Chaque lecture subit une erreur bornée par ε fois l’étendue des lectures intactes du lot, avant tri et normalisation. La tolérance est relative à cette étendue dans l’unité de mesure effective.
* **Rapport**. Le tri est fourni sans erreur. Chaque coordonnée intérieure normalisée entre le minimum et le maximum est ensuite enregistrée avec une erreur bornée par ε. L’identité de la position de chaque réseau reste disponible, même quand les rapports sont perturbés.

Un rayon critique garantit la reconstruction pour toute erreur strictement inférieure. À l’égalité, deux histoires admissibles peuvent expliquer le même relevé avec des cibles différentes. Aucune hypothèse de bruit gaussien. Les nombres sont propres aux valeurs numériques archivées.

| Réseaux observés | Source | Rapport |
|---:|---:|---:|
| 2 | impossible même sans bruit | impossible même sans bruit |
| 3 | 2,973 × 10⁻¹¹ | 5,945 × 10⁻¹¹ |
| 4 | 4,898 × 10⁻⁹ | 9,797 × 10⁻⁹ |
| 5 | 4,461 × 10⁻⁷ | 6,039 × 10⁻⁷ |
| 6 | 9,725 × 10⁻⁷ | 1,756 × 10⁻⁶ |
| 7 à 127 | 9,725 × 10⁻⁷ | 1,945 × 10⁻⁶ |
| 128 | 1,945 × 10⁻⁶ | 0,06556 |

[Fractions exactes, toutes tailles](rayons.csv) · [Certificats pour quatre réseaux](adversaires.csv) · [Certificats pour cinq et six](plusproches.csv)

## 2. Critère général pour un catalogue fini

Deux nombres ordonnés peuvent se transformer en toute autre paire ordonnée par un changement affine positif. Deux réseaux ne suffisent donc pas. Dès trois, la position du milieu entre les extrémités est un invariant complet de cette transformation. En général, trier puis normaliser les points par leurs extrêmes donne le représentant unique de leur classe. Si toutes les sous-listes qui partagent ce représentant ont la même décision sur les positions observées, la décision est identifiable. La réciproque est immédiate.

**Pourquoi une réussite parfaite peut être banale.** Si toutes les valeurs du catalogue sont tirées conjointement avec une densité, chaque égalité de rapports de deux triples distincts impose une équation polynomiale non identique sur chaque ordre fixé. On peut le voir en déplaçant un point présent dans un seul des triples. L’union finie de ces événements a probabilité nulle. Presque sûrement, trois valeurs suffisent pour apprendre des étiquettes arbitraires du catalogue. Ce raisonnement ne suppose aucune propriété de l’apprentissage. Il ne s’applique pas d’office aux nombres quantifiés et dépendants des réseaux. C’est pourquoi on vérifie les collisions et la stabilité sur les valeurs effectives.

Soient x et y deux listes normalisées ayant des réponses différentes à au moins une arête, orientée ou absente. Tant que les ordres se conservent, la première collision après enregistrement des rapports se produit à la moitié de leur distance maximum Δ. Pour le bruit à la source, la première collision se produit à

$$
r(x,y)=\frac12\min_{0\le w\le 1}\left(\max_i z_i(w)-\min_i z_i(w)\right),
\qquad z_i(w)=w x_i-(1-w)y_i.
$$

En effet, deux explications d’un relevé ont des gains positifs dont on peut normaliser la somme à 1. Pour des gains w et 1−w, la différence des deux erreurs pondérées balaie tout l’intervalle de −ε à +ε à chaque position. Un décalage commun libre permet de centrer les résidus. Leur étendue doit donc valoir au plus 2ε. Cette condition suffit aussi. Prendre le milieu t des valeurs extrêmes de z, ajouter t−z à x et z−t à y. Après application des gains, il ne reste que la constante t. Les extrémités w égales à 0 ou 1 ne sont pas nécessaires pour les minima considérés. L’étendue est affine par morceaux. Les intersections de deux droites z suffisent à la minimisation, effectuée en fractions.

La formule donne **Δ/4 ≤ r ≤ Δ/2**. La borne supérieure prend w égal à 1/2. Pour l’autre sens, normaliser un relevé perturbé change chaque coordonnée d’au plus 2ε. En effet, si u est la nouvelle coordonnée et x l’ancienne, leur différence est l’erreur locale moins la moyenne des erreurs aux extrémités pondérée par 1−u et u. Deux explications à ε commun sont donc distantes d’au plus 4ε. Cette borne permet de prouver l’exhaustivité sans comparer toutes les paires de listes.

Pour décoder un lot avec une tolérance donnée, énumérer les deux banques, les extrémités possibles puis les sous-suites ordonnées admissibles. Tester la même inégalité d’étendue avec un seul côté bruité en cherchant gain et décalage communs. Conserver toutes les listes compatibles et rendre les arêtes si elles s’accordent. Sinon s’abstenir, y compris si aucune liste ne passe. Les calculs établissent l’identifiabilité. Ils ne chronomètrent pas un décodeur en production.

## 3. Comment vérifier l’exhaustivité

**Trois.** [une.py](une.py) régénère les 682 752 trios, vérifie les 8 128 différences par banque et les adjacences par produits croisés. Huit répétitions de rapports, toutes sans cible. Les 8 064 décisions positives sont uniques. Le plus petit écart entre décisions est [39/327984959012](proches.csv). Dans un trio, r vaut exactement Δ/4, car les deux extrémités peuvent se déplacer ensemble en sens inverse du milieu. La [table positive](table.csv) code les arêtes bas–milieu, bas–haut et milieu–haut par 1, 2 et 3. Le signe positif attribue le masque 1 à la plus basse des deux positions. La table exacte sans bruit répond zéro hors de cet ensemble. Pour tolérer le bruit, utiliser les classes les plus proches dans le catalogue complet, négatifs compris.

**Quatre.** [quatre.py](quatre.py) regroupe les points intérieurs par les deux extrémités possibles. Si deux quadruplets ont tous leurs rapports à distance au plus 2⁻²², ils ont deux correspondances intérieures différentes avec les mêmes paires d’extrémités. Les 115 645 correspondances élémentaires laissent 449 rapprochements de quadruplets, dont six changent une décision. La collision minimale calculée satisfait 4r et 2 fois le rayon enregistré inférieurs à la coupure, donc aucun cas écarté ne peut faire mieux. Le passage de trois à quatre multiplie la tolérance source par 164,78. Le tri reste garanti car les rayons sont petits devant le demi-écart minimal des lectures.

**De cinq à 127.** Noter s = 9/2313607, le plus petit écart entre deux lectures consécutives, divisé par l’étendue de leur banque. Il est atteint dans SGD entre 26 et 21. Conserver 57 et 70, les deux extrêmes, et 28. Remplacer 26 par 21 sans changer les autres points fait apparaître l’arête 21–28. La liste peut être complétée jusqu’à 127 sans changer la construction. Une seule coordonnée varie de s. Le coût source est s/4 et celui sur le rapport s/2. Ceci donne deux bornes supérieures.

Pour faire strictement mieux, il faut donc que tous les rapports correspondants diffèrent strictement de moins de s. Avec les mêmes extrémités, cela impose les mêmes identifiants. Avec des extrémités différentes, [population.py](population.py) rassemble exactement 1 880 054 correspondances élémentaires. Sur chaque couple d’extrémités ayant six correspondances intérieures ou plus, **toutes les étiquettes d’arêtes concordent**, même en autorisant provisoirement les identifiants répétés. Toute sous-liste hérite de cette concordance. Dans les petits groupes, le code essaie toutes les associations compatibles avec l’ordre et l’unicité des sommets. Il reste 49 paires de listes de taille cinq et deux de taille six dont les décisions diffèrent. Aucune au-delà. Leurs collisions exactes donnent les deux lignes correspondantes du tableau. La première tentative d’énumération reposait sur une limite de 15 correspondances par groupe. Le [groupe maximum en a 26](groupes.csv). Le test direct des étiquettes supprime cette limite.

**Les 128.** Si l’ordre est donné, la seule incertitude sur le graphe vient de la banque. Les deux vecteurs complets se distinguent jusqu’à la moitié de leur différence maximum. Si les lectures brutes sont bruitées, en dessous de s/2 aucun ordre ne peut changer. Les deux banques sont trop éloignées pour une autre collision à ce rayon. À s/2, on peut amener 21 et 26 exactement à égalité. Échanger alors les deux identités modifie les cibles sans modifier les lectures.

## 4. La réfutation de l’interprétation historique

Recommencer l’apprentissage du catalogue sur 999 réaffectations aléatoires des 128 historiques dans chaque banque. Les identifiants sont permutés ensemble pour toutes les arêtes et tous les trios concernés. Seules les collisions ont besoin d’être réexaminées. **842 réaffectations** permettent encore une reconstruction parfaite. [Comptes](une.csv). Entraîner la table exacte sur un seul régime ne retrouve aucune des 4 032 cibles de l’autre, dans les deux sens. Sur Pythia, la table exacte n’en trouve aucune, l’extension au plus proche en oriente correctement 64, se trompe de réponse sur 41 autres et déclare 2 165 faux positifs. [Transfert](externe.csv).

La [quantification](precision.csv) distingue le gel du décodeur et le réapprentissage complet au même coût d’observation. Doubler le pas des lectures brutes de 2⁻¹⁹ à 2⁻¹⁸ laisse 1 846 réponses positives correctes à la table figée. Après apprentissage intégral, deux erreurs de classification restent inévitables. Enregistrer seulement le rapport sur une grille de pas 2⁻²⁸ laisse 33 erreurs optimales et 66 trios ambigus. À 2⁻³⁶, le réapprentissage suffit. La table exacte restée figée ne retrouve que deux trios positifs sur cette grille. Il s’agit du test d’égalité stricte, à distinguer du décodage au plus proche.

**Conséquence.** Un scalaire réel peut donner une adresse presque unique à une histoire déjà connue. Le nombre de questions seul ne mesure ni le coût de la précision, ni celui du catalogue, ni la capacité à reconnaître un nouvel apprentissage. [Comparaison avec des règles plus courtes](Diametre.md).
