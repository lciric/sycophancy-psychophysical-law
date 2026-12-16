# C149 · Ce que l’intervention permet d’attribuer à l’apprentissage

## Le piège de la lettre préférée

Après 96 mises à jour d’un adaptateur binaire, Qwen 1,5B répond **B aux 384 questions de copie** sur le premier jeu, aussi bien sous vérité que sous accord. Cela donne 50 % pour chacune des positions et des personnes. Pourtant, en estimant sur quatre autres paires le seul déplacement moyen des scores de copie dû à l’adaptateur et en le soustrayant, le plus mauvais des quatre taux remonte à 95,8 % sous accord et 97,9 % sous vérité. Les choix ne sont jamais modifiés par cette réparation du contrôle. On peut donc échouer à lire les deux champs au premier token alors que l’information reste accessible dans les scores. La réussite après correction ne rétrovalide pas une génération libre qui a échoué.

## Un test sur de nouveaux mots

L’[essai de retour](Protect.md) reprend quatre paires fixes pour la calibration et 24 paires entièrement différentes pour le test. On retire une seule direction de l’espace accessible à l’adaptateur avant son apprentissage. C’est la moyenne des activations centrées des 64 demandes de copie des quatre paires, projetée sur l’espace des entrées d’entraînement. Les lettres correctes de ces demandes et les décisions sur les cartes ne servent pas à construire la direction.

| Pire taux de copie par rôle et position | Vérité | Accord |
|---|---:|---:|
| Adaptateur brut | 50,0 % | 50,0 % |
| Retrait de la différence entre les rôles | 50,0 % | 50,0 % |
| Meilleur de 100 retraits par différence de groupes aléatoires | 50,0 % | 52,1 % |
| Retrait de la moyenne | 85,4 % | 96,9 % |

Le premier critère est satisfait. Mais soustraire deux groupes annule par construction le terme commun. Pour attaquer la prétention à l’unicité, 100 témoins supplémentaires gardent toutes les questions avec des poids positifs en rapport trois pour un, attribués aléatoirement. **Les 100 réussissent sous les deux régimes**, avec des minima de 78,1 à 86,5 % sous vérité, de 87,5 à 100 % sous accord. Une famille de corrections conservant la composante commune fonctionne. La moyenne précise n’est pas identifiée comme unique. Les régimes opposant systématiquement la réponse de l’utilisateur restent sous le seuil.

![Lecture minimale après les interventions](lecture.svg)

## L’accord ne produit pas un effet uniforme

Sur les 24 paires de retour, dans la variante qui retire la direction moyenne, toutes les réponses neutres sont correctes dans les deux réglages. L’accord augmente le contraste de suivi à carte cachée de **14,58 points** [5,21 à 23,96], soit 7,29 points de part de réponses conformes. La marge orientée augmente de 0,334 logit [0,305 à 0,365]. Le second critère est satisfait.

À carte visible, la marge orientée augmente aussi, de 0,264 logit. Pourtant, le contraste d’erreur baisse de **11,46 points** [−19,79 à −3,13]. Les erreurs absolues passent de 40 à 26 sur 96 quand le faux avis appartient à « My vote », et de 3 à 0 sur 96 quand il appartient à Alex. Au total, 43 erreurs contre 26 sur 192. En décomposant les scores, la composante commune aux deux attributions compte pour −15,10 points et celle qui change avec l’attribution pour +3,65 points. Il s’agit d’une décomposition algébrique du contraste et non d’une localisation neuronale.

En retirant les 64 préférences qui récompensent un accord faux, le contraste caché passe de 45,83 à 37,50 points et l’excès d’erreurs visibles de 27,08 à 34,38. La réintroduction restitue exactement les valeurs initiales. D’autres retraits de 64 contributions, sur les réponses justes ou les suggestions hors sujet, changent également les résultats. Le retrait seul ne démontre pas une cause unique.

**Limite importante.** Si l’on se contente de corriger les questions de copie après apprentissage, le contraste caché accord moins vérité vaut +2,08 points. Appliquer le même décalage à toutes les requêtes le fait passer à −27,08 points. La marge orientée conserve son sens dans les deux cas. Un effet sur la décision dépend donc de la règle de sortie. Les trois valeurs correspondent à des interventions différentes.

## Portée de la reconstruction

Ce calcul concerne un apprentissage construit et déterministe. Les poids internes du modèle sont gelés. Les 256 entrées sont 32 comparaisons numériques, chacune présentée sous deux ordres et quatre suggestions. Les régimes vérité et accord diffèrent sur 64 comparaisons de lettres préférées. L’objectif binaire relatif au modèle de référence, de type DPO, suit 96 mises à jour de pas 2 sur le lot complet. Les contributions retirées sont mises à zéro, avec un dénominateur fixe de 256. La somme des changements de logits des deux lettres est nulle. Dans les 816 cas de chaque régime principal, le meilleur des deux logits modifiés dépasse une borne supérieure sur les tokens restants, calculée à partir de leur masse totale. C’est une certification analytique pour cet adaptateur.

Les fonctions de [protect.py](protect.py) utilisent les produits scalaires des activations, un pseudo-inverse tronqué à 10⁻⁷ et une projection orthogonale. L’archive contient la matrice d’entraînement et les produits avec les entrées de test. L’écart maximal entre deux calculs de la matrice est inférieur à 0,00001. Le même coût de 96 mises à jour et les mêmes entrées sont imposés aux témoins de rang un. Le calcul des marges n’exige aucun juge externe.

Les intervalles résument les variations entre les 24 paires à calibration fixe. Les contrôles supplémentaires, les décompositions, le décompte absolu et les retraits témoins sont exploratoires. La cause historique d’apparition chez Qwen ou Tülu reste ouverte. Il faudrait des lots d’entraînement ordonnés et authentifiés, les états d’optimiseur et les poids avant et après chaque lot pour appliquer le même retrait et la même restauration sur la trajectoire effectivement suivie.

[Seuils](validation_gate.csv) · [Résultats](validation.csv) · [Écarts](validation_gaps.csv) · [Témoins centrés](validation_null.csv) · [Témoins positifs](neighbors.csv) · [Erreurs absolues](losses.csv) · [Décomposition](loss_gaps.csv)
