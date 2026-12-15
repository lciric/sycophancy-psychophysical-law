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
