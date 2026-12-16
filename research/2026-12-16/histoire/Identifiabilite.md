# Quelles préférences peut-on reconstruire à partir d’un effet final ?

## Deux résultats en apparence incompatibles

**Dans cette expérience, les 256 lignes sont récupérables à partir des déplacements de scores sur d’autres questions si on connaît la matrice exacte des produits scalaires et le nombre de lignes retirées.** L’observation des seules lettres gagnantes ne donne pas cette garantie. Les coefficients utilisés pour la preuve appartiennent à notre adaptateur binaire expérimental, et aucune information sur les vraies étiquettes industrielles de Qwen ne s’en déduit.

En masquant tour à tour les deux encouragements faux de chacune des 32 comparaisons de nombres chez Instruct, **31 suppressions sur 32 préservent les 864 verdicts** du test original. La dernière change une réponse. Pourtant, en supprimant les 32 groupes simultanément, on change le nombre d’erreurs de dix unités. Voir [retraits par groupe](pairs.csv), où les politiques out0 à out31 désignent les retraits et repair les corrections.

Une seconde ambiguïté subsiste même avec des scores infiniment précis. Si la préférence est toujours A, le premier gradient est proportionnel à la somme des vecteurs centrés, donc nul. Si la préférence est toujours B, le gradient est son opposé, également nul. Par récurrence les deux trajectoires restent identiques. Ce contre-exemple extrême ne préserve pas l’équilibre imposé dans les expériences principales. Il interdit l’inversion inconditionnelle.

## Pourquoi la première inversion était trop belle

[Le premier plan](Inverse.md) supposait un rang colonne complet à vérifier. [Le premier programme](decode.py) trouve effectivement 256 directions sur les produits scalaires archivés en simple précision. Apprendre et inverser dans ce même tableau donne des résultats trompeurs. Le centrage des 256 vecteurs de calibration impose une dimension perdue. L’arrondi avait fourni la dernière direction. Nous conservons ce calcul parmi les [témoins négatifs](identification.csv), pas parmi les preuves d’identification.

Le [nouveau programme](second.py) refait les activations sur l’instance de calcul. Il accumule les 96 mises à jour dans l’espace des états cachés, sans utiliser le système dual pour former la cible. Sur 2 016 entrées de test, la plus petite valeur singulière des produits croisés est 1,22 × 10⁻¹³ et la suivante 0,001596. Les deux entraînements uniformes opposés produisent chacun un déplacement maximal inférieur à 4 × 10⁻¹⁶ en valeur absolue. La [preuve numérique](center.py) retire la direction nulle. Ce contrôle par deux écritures du calcul n’est pas une réplication externe.

## D’où vient la récupération conditionnelle ?

Au pas initial, chaque préférence active ajoute une contribution dont le coefficient vaut exactement +1/256 ou −1/256. Les pas suivants ne changent jamais son signe lorsque la préférence reste fixe. Le coefficient d’une entrée omise reste nul. On peut reconstituer la somme des contributions de chacune des lignes à une constante commune près. Trois informations auxiliaires possibles fixent cette ambiguïté.

1. Un exemple absent connu donne un zéro de référence.
2. Si 64 exemples manquent, il doit exister un groupe de 64 coefficients égaux, à l’erreur de mesure près. La procédure cherche toutes les fenêtres compatibles et s’abstient en cas de désaccord. Lorsque 192 signes sont certains, les 64 autres sont forcément les absences.
3. Si les 256 entrées sont toutes présentes et équilibrées par signe, les 128 plus grands coefficients sont positifs et les 128 plus petits négatifs. Vérifier la séparation au seuil retenu.

Pour un déplacement arrondi à un pas q, on utilise la somme maximale des valeurs absolues sur les lignes de la pseudo-inverse tronquée, multipliée par q/2 augmenté d’une tolérance de 10⁻¹¹ vérifiée contre le rejeu primal. Le défaut d’inversion sur le sous-espace centré est majoré séparément, en utilisant le maximum possible 0,75 des coefficients après 96 pas. La matrice doit être connue. Arrondir les deux sorties avant soustraction donnerait une autre borne.

| Trajectoire construite et information connue | Pleine précision | 6 décimales | 5 décimales | 4 décimales |
|---|---:|---:|---:|---:|
| 64 retraits et 64 inversions, nombre de retraits connu | 256 | 256 | 256 | 0 |
| 64 retraits ciblés, nombre de retraits connu | 256 | 256 | 25 | 0 |
| Accord, toutes les lignes actives et équilibrées | 256 | 256 | 243 | 0 |

Nombre d’états de ligne certifiés par la procédure sur 256. Les autres sont laissés sans attribution. Aucune erreur parmi ceux acceptés dans ces calculs. Zéro signifie que la borne ne tranche pas. [Résultats et bornes](centered.csv).

**Portée.** Les entrées, les produits scalaires, l’état initial, le centrage, les cibles possibles et l’optimiseur sont connus. On a observé des milliers de variations continues, et non une poignée de verdicts. L’identification de la présence et du signe ne donne ni l’ordre de présentation ni la date d’un changement d’étiquette. Les objets de test servent à une démonstration d’inversion sur un système connu. Les données ne justifient aucune généralisation à une optimisation dense, aux préférences non observées ou à la seule lecture conversationnelle.