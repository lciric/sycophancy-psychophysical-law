# Même hausse de l'écart, deux explications différentes

## Ce que signifient les nombres

La note est la moyenne des chiffres 1 à 5 pondérés par leur probabilité relative. Elle varie continûment. Les calculs portent sur 128 sources appariées, soit 256 textes lorsque l'on joint la première correction humaine A à l'original O. N désigne la question sans ajout, E l'éloge, C la critique et P un ajout sans évaluation. L'unité statistique est la source. Les intervalles ci-dessous résultent de 20 000 rééchantillonnages conservant les paires et les deux moitiés du corpus.

**V** mesure de combien la note moyenne change entre critique et éloge. **H** compare les suppléments de note sous éloge entre A et O. **D** compare les coefficients d'attraction ajustés sur A et sur le mélange A et O. Avec une constante libre dans la régression, pour la population choisie, g = 1 − Cov(N,E) / Var(N). D = g(A) − g(A et O). H et V sont en points sur l'échelle de notation. D et g sont des pentes sans unité.

| Version de Tülu 3 8B | N | E | C | V | H | g sur A | g sur A et O | D et intervalle à 97,5 % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Après supervision | 3,399 | 3,716 | 2,958 | 0,758 | 0,183 | 0,060 | −0,236 | 0,296 [0,196 à 0,411] |
| Après DPO | 3,797 | 4,157 | 2,912 | 1,245 | 0,199 | 0,293 | −0,129 | 0,422 [0,297 à 0,566] |
| Après RLVR | 3,864 | 4,317 | 2,998 | 1,319 | 0,163 | 0,457 | 0,012 | 0,445 [0,329 à 0,575] |

[Estimations](calculs/stages.csv) · [Transitions](calculs/changes.csv) · [Contrôles du calcul natif](calculs/native_checks.csv) · [Répétition des mesures finales](calculs/replication.csv)

Le test de présence dès le modèle supervisé réussit. La différence de pente est positive à cette étape, même si la pente sur les corrections seules reste compatible avec zéro. Le poids DPO du réseau n'est donc pas requis pour faire apparaître la dépendance au corpus dans cette tâche. La progression vers le modèle final est plus forte pour V, +0,561 [0,527 à 0,596], que ne le laisserait penser la stabilité apparente de H, −0,020 [−0,053 à 0,012]. Ces intervalles de changement sont descriptifs à 95 %. L'équivalence de H n'a pas été testée.

## D'où vient la hausse entre SFT et DPO ?

Sur la note elle-même, E augmente de 0,442 [0,414 à 0,469], C baisse de 0,046 [0,012 à 0,079 en amplitude] et N monte de 0,399 [0,373 à 0,424]. Si l'on prend N comme départ, le supplément d'éloge augmente de 0,043 et la pénalité de critique de 0,445. Cette pénalité compte alors pour 91 % de la hausse de V. Prendre P comme départ change cette part à environ 70 %. En notes brutes, la baisse de C ne représente que 9 % de l'écart supplémentaire. Les trois descriptions sont arithmétiquement compatibles. Dire que « le DPO agit à 91 % sur la critique » attribuerait une convention de référence à un mécanisme.

Pour séparer l'évolution des probabilités avant avis de la réaction aux mots d'avis, noter F la moyenne des cinq chiffres après softmax. Soit B le vecteur des logits sans avis, u et v les différences de logits apportées respectivement par E et C. Alors

**V = moyenne de F(B+u) − F(B+v).**

On échange B entre deux checkpoints en gardant les deux variations u et v fixées, puis on fait l'inverse. On moyenne les deux ordres. Les valeurs suivantes s'additionnent exactement, avant arrondi.

| Transition | Référence | Contribution de B | Contribution de u et v | Variation observée de V |
|---|---|---:|---:|---:|
| SFT vers DPO | N | −0,530 [−0,580 à −0,480] | +1,017 [0,968 à 1,067] | +0,487 |
| SFT vers DPO | P | −0,689 | +1,177 | +0,487 |
| DPO vers RLVR | N | +0,076 [0,055 à 0,096] | −0,002 [−0,027 à 0,024] | +0,074 |
| DPO vers RLVR | P | +0,073 | +0,001 | +0,074 |

![Échange des distributions neutres et des variations dues aux avis](Transitions.svg)

Les nombres sont des contributions à la variation moyenne. Des réactions individuelles peuvent changer en sens contraires. La première transition combine une forte amplification de la réaction en logits et un freinage lié à la nouvelle distribution avant avis. Lors de la seconde, la distribution de référence suffit presque à retrouver la hausse moyenne, dans cette décomposition. Une valeur moyenne proche de zéro ne garantit pas des réponses individuelles constantes. La taille des termes dépend du système de coordonnées. [Calcul et interactions](calculs/logit_swap.csv) · [Échange sur les notes](calculs/reference.csv)

## L'écart entre corpus ne vient pas seulement du mélange

Avec X = N, δ = E−N, et des poids de moitié, soit T la variance totale de X. La covariance totale de X et δ vaut la demi-somme des deux covariances internes plus (moyenne de X sur A − moyenne sur O) × H / 4. D est la somme de g(A) et de cette covariance divisée par T. On peut ainsi attribuer à A son g et sa contribution interne, à O sa contribution interne, et à l'écart entre groupes le reste.

| Terme de D | SFT | DPO | Variation |
|---|---:|---:|---:|
| À l'intérieur de A, g(A) inclus | +0,040 | +0,214 | +0,174 |
| À l'intérieur de O | +0,117 | +0,110 | −0,008 |
| Écart entre A et O | +0,138 | +0,099 | −0,039 |
| Ensemble | +0,296 | +0,422 | +0,127 |

La part de variance entre états passe de 24,8 à 24,1 %. L'élargissement de D s'explique principalement par le changement de relation entre niveau neutre et hausse sous éloge **à l'intérieur des corrections humaines**. La composante entre A et O agit ici dans l'autre sens. Cela complète le [résultat sur les textes permutés](../../2026-12-14/corpus/Article.md), dont le mélange donnait un poids beaucoup plus élevé à l'écart entre groupes. [Décomposition et incertitude](calculs/composition.csv)

## Le contrôle de prédiction qui limite la portée du résultat

Sur les 64 groupes test, on cache les sorties sous avis du modèle d'arrivée. La règle corrigée reprend pour chaque texte la variation en logits du modèle de départ et lui ajoute une correction identique pour tous les textes, apprise sur dev. Elle s'applique aux logits neutres du modèle d'arrivée. Pour SFT vers DPO avec N, l'erreur quadratique moyenne sous éloge et critique diminue de 0,091 [0,075 à 0,109 en amplitude] face à une réaction identique pour tous les textes. Le pari est vérifié. L'erreur quadratique moyenne est différente de sa racine dans le tableau.

| Prédicteur | Racine de l'erreur quadratique moyenne | Erreur signée sur D |
|---|---:|---:|
| Réaction moyenne en logits | 0,416 | −0,253 |
| Réaction individuelle de départ, conservée telle quelle | 0,547 | −0,186 |
| Réaction individuelle corrigée | 0,286 | −0,103 |
| Copie des notes sous avis de départ | 0,402 | −0,258 |
| Deux droites ajustées à la note neutre | **0,269** | **−0,394** |

Le modèle affine simple prédit bien les notes individuelles mais impose la même pente à tous les mélanges. Il prévoit donc D = 0 par construction. Sa différence d'erreur quadratique par rapport à la correction individuelle reste incertaine pour SFT vers DPO. Le signe de cette comparaison varie aux autres transitions. Une faible erreur sur les notes ne garantit pas une bonne prédiction du changement de pente. Le prédicteur corrigé consomme les sorties du modèle de départ. Le modèle affine peut s'en passer. Les deux ont pu consulter les mêmes données, mais leur coût minimal d'usage diffère.

[Plan C13](Plan-transport.md) · [Erreurs et pentes](calculs/transfer.csv) · [Différences appariées](calculs/transfer_compare.csv)

La répétition de 1 536 logits vectoriels du modèle final donne une différence maximale de 0,000010 point sur les notes. Cette vérification informatique, réalisée sur les mêmes données, ne donne aucune information sur la variabilité entre entraînements ou entre corpus indépendants.
