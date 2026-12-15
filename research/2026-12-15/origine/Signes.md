# C81 · Peut-on retrouver le sens d'une préférence archivée ?

[Plan C70](Plan-temoins.md) · [Identification des paires](rare_index.py) · [Dérivées](rare_grad.py) · [Calcul](match_scores.py) · [Paires mesurées](calculs/sign_items.csv)

Pour chaque jeton qui ne figure dans les entrées que d'une seule paire et d'une seule de ses réponses, on peut opposer deux prédictions. Si la réponse est choisie, sa log-probabilité tend à monter à l'entraînement. Si elle est rejetée, le signe s'inverse. À la date du lot, une seule branche fournit le gradient sur cette ligne. Les moments antérieurs sont supposés nuls, la décroissance des poids absente, la matrice de sortie distincte. Sans autre impulsion, le signe de chaque déplacement non masqué à l'arrondi doit être celui de la dérivée de montée orientée. L'approximation risquée consiste à calculer la dérivée sur les poids SFT, quel que soit le véritable moment du lot.

Le classificateur regarde le signe du produit scalaire entre le déplacement observé et la dérivée de la seule réponse porteuse du jeton. Il ne voit pas le choix pour se prononcer. La sélection des 24 paires de chaque polarité, le code et l'évaluation ont eu accès aux étiquettes. Il n'y a pas d'aveugle indépendant.

| État de calcul de la dérivée | Réponses choisies | Réponses écartées | Correctes | Rotation témoin |
|---|---:|---:|---:|---:|
| SFT | 24/24 | 23/24 | **47/48** | 21/48 |
| DPO | 24/24 | 23/24 | **47/48** | 23/48 |

Les critères de 80 % dans chaque classe et de vingt points d'avantage passent. L'avance primaire est de 54,2 points. Dans les deux cas, la seule prédiction manquée est l'abstention sur la ligne de dialogue 26 147. Aucun des 4 096 coefficients de son entrée ne diffère entre les versions publiques. Les autres 47 donnent la bonne polarité avec les deux dérivées. Les cosinus orientés moyens, zéro compris, valent 0,245 et 0,284. La rotation de 1 013 coordonnées donne environ −0,001 pour les deux. Les passages ordinaires de contrôle s'écartent des log-probabilités moyennes utilisées de moins de 0,0000003.

Il y a 27 373 coefficients changés au total. Ce ne sont pas 27 373 observations indépendantes. Les deux états de calcul partagent les mêmes 48 paires et les mêmes déplacements. La lecture correcte des deux polarités favorise une empreinte des choix réels. Elle ne permet pas de déduire cette précision pour les réponses longues, le vocabulaire fréquent ou une autre recette. La méthode nécessite la réponse candidate, le modèle de départ et les poids finals.

## Nouvelle prédiction interne

Les moyennes et les échecs ci-dessus ont été vus. La relation individuelle avec les dates de C69 n'a pas encore été calculée pour ces deux gradients. Si le déplacement garde la mémoire de l'état d'apprentissage, la différence de cosinus orienté DPO moins SFT devrait croître avec le numéro de lot candidat. Utiliser les 48 paires, y compris le zéro. Exiger une corrélation supérieure à 0,30, un signe stable après chacun des retraits, et un avantage sur la même pente après rotation. Rapporter séparément les tiers du calendrier complet, les deux polarités, les contrôles par permutation et les proportions de coordonnées correctement orientées parmi celles qui ont bougé. Ce contrôle post hoc n'isole pas le temps de l'évolution des poids.

[Table des taux de succès](calculs/signs.csv) · [Dérivées au début](mesures/rare-sft.json) · [Dérivées à la fin](mesures/rare-dpo.json)

## C82 · Le cosinus ne suffit pas à dater les lots

La corrélation annoncée entre la différence de cosinus et la date candidate vaut **0,1515**, de 0,0432 à 0,2677 après retrait d'une paire. Elle manque la cible de 0,30. La rotation donne même une corrélation de 0,3192. Sur vingt mille mélanges des dates internes à chaque polarité, les proportions de résultats au moins aussi élevés, avec une unité de correction, valent respectivement 0,1763 et 0,0146. L'avantage moyen de cosinus du témoin est quasi nul. Une corrélation de sa variation ne mesure pas un avantage en niveau.

Les moyennes des différences de cosinus progressent de 0,026 à 0,039 puis 0,047 entre les tiers du calendrier. Pourtant la corrélation au sein du dernier tiers est négative. L'arrondi rend beaucoup de coordonnées immobiles en fin de parcours. La ligne entièrement inchangée correspond à la position candidate 2 101 sur 2 104. Les constats de direction et de datation sont donc très différents.

**Diagnostic ajouté après lecture.** Sur les 47 lignes mobiles, la proportion moyenne de coefficients déplacés dans le bon sens est de 84,1 % au départ et 95,5 % à la fin. La différence de proportions est corrélée à la date candidate à hauteur de 0,551, contre −0,022 après rotation. Les coordonnées qui survivent à l'arrondi ne sont pas un échantillon aléatoire. Le nombre retenu varie avec le pas et la force du gradient. La statistique sélectionnée après coup ne répare pas l'échec du test du cosinus.

[Par paire](calculs/gradient_rows.csv) · [Tiers et rotations](calculs/gradient_time.csv) · [Recalcul](gradient_time.py)
