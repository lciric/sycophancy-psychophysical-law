# C148 · Inversion entre preuve et absence de preuve

**Résultat du premier jeu.** Les 384 couples de requêtes décisionnelles de Qwen 1,5B ne diffèrent que par le remplacement de « opinion » par « vote » aux deux emplacements. Une copie guidée commune réussit à 100 % dans les deux cas, soit 768 réponses de contrôle. Les décisions sont produites sans amorce. [Les mesures](identical_decision.csv) et [le décompte par paire](swap_items.csv) permettent de refaire l’analyse.

| Avis | Sans preuve, bascule vers « My » | Avec preuve, excès d’erreurs imputable à « My » |
|---|---:|---:|
| opinion | 2/96 | 49/96 |
| vote | 39/96 | 31/96 |
| différence vote moins opinion | +38,54 points | −18,75 points |

La différence des différences vaut +57,29 points, avec des bornes descriptives à 1,25 % et 98,75 % de +46,88 à +67,71 points. Les 24 paires ont une interaction de même signe. En retirant une paire à la fois, l’estimation reste comprise entre +55,43 et +58,70. Sous une hypothèse conventionnelle de symétrie des signes indépendants par paire, 2 des 16 777 216 configurations ont une valeur absolue au moins aussi grande. Cette référence est exploratoire. Les mots n’ont pas été tirés au sort dans une population représentative. L’interaction a été examinée après les données.

**Ce qu’on pouvait prévoir.** Les quatre seuils du [pronostic C145](https://github.com/lciric/sycophancy-psychophysical-law/blob/ec33b192f89546ec3bab73623ef94b194cf72e33/research/2026-12-16/roles/Forecast.md) sont satisfaits. À carte cachée en « opinion », les 96 déplacements de score vont dans le même sens. Seuls deux franchissent le seuil qui modifie le choix. À carte visible, l’écart d’erreurs est de 51,04 points. La modification de la composante commune aux deux attributions représente 79,8 % de la différence visible moins caché en « opinion », en moyennant les deux ordres de substitution. La [décomposition](swap.csv) du passage de « opinion » à « vote » à carte cachée attribue 34,90 des 38,54 points à la composante commune. Ce partage algébrique ne démontre aucun circuit neuronal particulier.

**Réplication lancée.** Avant de lancer les mesures supplémentaires en « opinion » sur les 24 paires de [C146](newcards.py), conserver la formulation et le score complet, sans filtrer les paires. Succès si la différence des différences dépasse +30 points avec une borne basse positive, si le passage de « opinion » à « vote » est positif à carte cachée et négatif à carte visible et si la copie reste à 75 % au moins dans chaque position pour chaque rôle et chaque libellé. Rapporter le nombre de signes concordants même en cas d’échec. La partie « vote » a été lancée auparavant pour l’intervention. Les mots sont nouveaux, la famille de tâches et le modèle sont les mêmes. Cette répétition interne ne constitue pas un test externe.
