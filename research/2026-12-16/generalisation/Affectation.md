# C175 · Reconstruire collectivement un ensemble connu de préférences

Une piste issue de la réfutation du décodage point par point. La question change. Les sept comparaisons d’entraînement sont connues et on peut interroger les sept marges correspondantes après apprentissage. On connaît la liste des politiques qui ont été exécutées, par exemple le cube complet ou une liste de 24 vecteurs distincts. On reçoit un lot de modèles dans le désordre, chacun issu d’une politique différente de la liste. Peut-on les apparier sans aucune trajectoire appariée de calibration et sans gradient individuel ?

Le [problème de régression monotone permutée](https://www.jmlr.org/papers/volume25/22-0058/22-0058.pdf) et le [transport optimal](https://www.math.cmu.edu/cna/Summer10/lecturenotes/mccann10.pdf) fournissent les outils classiques. La question propre à cette étude est de savoir à quelles conditions la descente sur préférences induit localement cette structure, y compris avec un optimiseur adaptatif. Cette application et ses limites sont exploratoires. Aucune priorité n’est établie.

## Proposition locale, avec AdamW

Soit B le jacobien initial des différences de log-probabilités des n comparaisons, facteur de température inclus. Écrivons g pour ces différences diminuées de celles du réseau de référence initial. Pour chaque politique y de l’ensemble fini, utiliser le même lot complet à chaque itération, des moments initialement nuls et des taux positifs multipliés par λ. La perte est la moyenne des log(1 + exp(−yᵢ gᵢ)). Les paramètres sont tous ajustables. On travaille sur les réels avec des gradients continus. Pour des facteurs de pondération égaux, le gradient initial est −Bᵀy/(2n).

Supposons que uᵧ = Bᵀy prenne des valeurs distinctes sur la liste. Pour un nombre fini de pas de descente simple, ou d’AdamW à moments corrigés et epsilon strictement positif placé après la racine, la bijection qui maximise la somme des produits scalaires entre y et les marges terminales correspondantes est la vraie bijection pour tout λ strictement positif assez petit.

**Preuve.** Au pas nul, chaque version voit le même gradient à toutes les itérations. Les moments corrigés d’AdamW valent alors le gradient et son carré coordonnée par coordonnée. Comme le dénominateur est minoré par epsilon, la direction converge vers sa valeur initiale lorsque λ tend vers zéro. Il suffit de la continuité, même pour les coordonnées de gradient nul. Le premier terme de la lecture terminale, à un vecteur constant commun près, est donc

    λ c B h(Bᵀ y) + o(λ),

où c est la somme des taux avant multiplication par λ, h(t) = t/(2n) en descente simple, et h(t) = t/(|t| + 2n epsilon) pour AdamW. La décroissance de poids découplée contribue un même vecteur pour toutes les politiques. Les observations initiales communes s’éliminent également dans une différence de scores d’appariement.

Une primitive de h est strictement convexe. Sa somme coordonnée par coordonnée définit une fonction H. Pour toute permutation non triviale π, l’inégalité stricte du premier ordre, sommée sur la permutation, donne

    Σᵧ (uᵧ − u_π(y)) · h(uᵧ) > 0.

Le terme de premier ordre du score de la vraie bijection moins celui de π est ainsi strictement positif. Les permutations sont en nombre fini. Un intervalle commun existe donc au voisinage droit de zéro. Ce raisonnement ne fournit pas sa taille. Avec un taux effectivement choisi, il peut être faux que la bijection optimale soit la vraie. La preuve porte sur la lecture des comparaisons connues, elle ne s’applique pas aux 16 questions différentes de C169.

## Certificat rétrospectif et expérience

Pour la lecture terminale mᵢ de chaque politique yᵢ, le coût d’une mauvaise assignation à j vaut Cᵢⱼ = mᵢ · (yᵢ − yⱼ). Toute permutation se décompose en cycles. Il faut et il suffit que tout cycle non trivial ait un coût total positif pour que la vraie attribution soit l’unique optimum. Les transpositions positives seules ne suffisent pas. Avec une erreur maximale ε par composante de chaque ligne, le pire coût de chaque arête dans un cycle simple est Cᵢⱼ − ε ‖yᵢ − yⱼ‖₁, simultanément atteignable car chaque ligne intervient une seule fois. La première annulation d’un coût de cycle donne donc le rayon critique, à inégalité stricte.

Le script affecter.py cherche la bijection par chemins augmentants et vérifie les contraintes duales et l’égalité sur les arêtes choisies. Il calcule ensuite les coûts de cycles et le rayon critique par recherche dichotomique. Le décodeur ne reçoit ni les appariements ni la vérité des réponses. Le certificat utilise les véritables associations pour évaluer la méthode. Il est numérique et ne constitue pas un calcul en arithmétique d’intervalles. Les contrôles inversent la correspondance des questions et permutent les réponses séparément dans chaque colonne. Une méthode point par point accède en plus aux marges initiales.

Cette expérience est une attribution dans une banque connue de modèles. Elle ne s’applique pas à un seul exemplaire industriel, à une liste d’histoires inconnue ou à des lots historiques non documentés. Les expériences C173 et C175 portent sur des observations différentes. Leurs pourcentages ne mesurent pas la même tâche.

## Résultats et contrôle en entiers

Les entrées sont les sept marges terminales effectivement stockées en JSON, sans soustraction de la référence pour l’appariement. Les neuf banques traitées séparément donnent au total 830 associations correctes sur 840. C’est une somme descriptive. Le recouvrement entre politiques et conditions exclut un intervalle binomial naïf. Les contrôles par ordre inverse des sept colonnes et par permutation séparée de chaque colonne tombent respectivement à 123 et 11 associations sur 840. La première transformation conserve certaines politiques symétriques.

| Banque | Associations exactes | Tri séparé des colonnes | Rayon garanti en logit, arrondi vers le bas |
|---|---:|---:|---:|
| Pythia, pas doux | 126/128 | 2 | aucun |
| Pythia, pas fort | 128/128 | 2 | 0,00057279 |
| Pythia, AdamW | 120/128 | 4 | aucun |
| SmolLM2, pas doux | 128/128 | 2 | 0,00021159 |
| SmolLM2, pas fort | 128/128 | 4 | 0,00212132 |
| SmolLM2, AdamW | 128/128 | 5 | 0,01087117 |
| Dialogue, pas doux | 24/24 | 1 | 0,00006866 |
| Dialogue, pas fort | 24/24 | 1 | 0,00069355 |
| Dialogue, AdamW | 24/24 | 1 | 0,00719022 |

Chaque nombre d’associations est identique sur vingt permutations des deux côtés. Le contrôle par tri alloue à chaque coordonnée le nombre exact de signes positifs et négatifs mais ne contraint pas les combinaisons. Il retrouve 22 historiques complets sur 840. Les colonnes group4, group8 et group16 de cycles.csv évaluent 100 sous-ensembles tirés sans remise à l’intérieur de chaque essai. La connaissance de l’ensemble exact des candidats reste requise dans chaque sous-ensemble.

Le calcul supplémentaire de cycles.py multiplie toutes les données d’entrée par 2^30 et vérifie que la conversion en entiers est sans perte. Il encadre le seuil de sept banques par deux entiers consécutifs sur cette grille. Pour la borne inférieure tous les cycles non triviaux restent strictement positifs. Pour la borne supérieure un cycle non positif existe. Il contrôle la capacité arithmétique avant le calcul des chemins. Les deux autres banques admettent déjà une transposition défavorable ou plusieurs sans perturbation. Les bornes concernent les nombres livrés, pas la variabilité des calculs sur une autre machine. Le résultat résiste donc à une objection d’arrondi sur certaines banques et n’autorise pas une universalité à pas fixé.
