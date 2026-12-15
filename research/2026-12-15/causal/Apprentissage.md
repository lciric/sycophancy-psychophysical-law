# Que fait un changement réel des préférences ?

**Intervention directe sur l'apprentissage.** Tülu SFT sert de point de départ. Les deux seules matrices modifiables sont les projections de sortie des MLP des couches 15 et 31, indices à partir de zéro, soit 117 440 512 paramètres. Les 64 groupes JFLEG test n'interviennent jamais dans la perte de préférence. Les paires sont issues des sept sources du mélange public du modèle 8B. Ce sont deux lots de 64 paires courtes à un seul tour, équilibrés par source. La restriction des longueurs et le poids des sources sont très différents du mélange complet de 272 898 paires.

## Premier essai et répétition

On impose une préférence en modifiant la différence des log-probabilités moyennes par jeton entre la réponse choisie et la réponse écartée. La référence est le réseau supervisé initial. Au premier pas, retourner une étiquette inverse le gradient de la paire exactement. Les calculs peuvent donc être partagés. Aux pas suivants, les références restent les mêmes mais les trajectoires changent. Chaque traitement recalcule ses gradients. Les deux matrices voient les mêmes textes dans le même ordre pour les quatre traitements de chaque essai.

Le contraste principal isole la partie de l'effet qui change de signe avec les préférences. C'est la moitié de la différence de V entre la trajectoire à étiquettes réelles et celle où toutes les préférences ont été inversées. Le témoin utilise une inversion aléatoire équilibrée, puis son opposé. Pour conclure à un effet plus important du sens réel que de ce témoin, les deux bornes basses demandées devaient être positives. Les intervalles à 97,5 % portent sur les textes JFLEG à lot d'entraînement fixé.

| Intervention | Sens réel, demi-différence de V | Signes brouillés, demi-différence | Amplitude réelle moins témoin |
|---|---:|---:|---:|
| Un pas sur le lot 1 | +0,000175 [0,000089 à 0,000266] | −0,000625 | −0,000450 [−0,000529 à −0,000370] |
| Huit pas sur le lot 2 | +0,003298 [0,002840 à 0,003776] | −0,003968 | −0,000670 [−0,000906 à −0,000413] |

**Le premier critère réussit et le second échoue dans les deux essais.** La direction réelle augmente V par rapport à son inverse. On n'a pas établi que son amplitude soit privilégiée. Les tirages de contrôle utilisés ici ont une amplitude supérieure. Les huit pas portent sur d'autres paires, avec une autre taille de mini-lot. Leur effet ne s'interprète pas comme celui de la seule multiplication du nombre de pas.

Les différences simples aident à lire la taille de l'effet. Après huit pas, V vaut 0,76344 avec le sens réel, 0,75685 avec l'inverse, 0,75619 et 0,76413 avec les deux orientations témoins, contre 0,76016 au départ. Les normes euclidiennes du changement des poids sont voisines, de 0,01792 à 0,01805. Les quatre trajectoires améliorent la marge dans le sens imposé pour 63 des 64 paires d'entraînement. La perte moyenne initiale vaut 0,693 et les quatre valeurs finales sont comprises entre 0,625 et 0,628. C'est une vérification d'ajustement aux paires vues. Elle ne démontre aucun gain sur des préférences nouvelles.

Les programmes ont obtenu la même sortie après restauration exacte des matrices sur les huit groupes contrôlés. L'écart maximal entre le calcul scindé et le calcul natif avant mise à jour est de 0,0000054 point de note. Les projections du premier ordre prédisent la demi-différence de V avec une erreur inférieure à 0,0000001 point dans les deux orientations initiales.

[Plan C3](Plan-apprentissage.md) · [Plan C11](Plan-trajectoires.md) · [Mises à jour](calculs/learning.csv) · [Contrastes](calculs/contrasts.csv) · [Pertes et classement](calculs/manipulation.csv) · [Trajectoires](calculs/trajectory.csv) · [Restauration](calculs/step_checks.csv)

## La même moyenne pourrait cacher un déplacement différent

La transition complète SFT vers DPO sur les mêmes groupes donne +0,49469 pour V. Le traitement réel à huit pas n'en reproduit qu'un ordre de grandeur très inférieur. Il déplace aussi la note neutre dans l'autre sens, avec une demi-différence de −0,00465 contre une différence de +0,40395 entre checkpoints. Son effet sur D, −0,00032 [−0,00070 à +0,00012], ne reproduit pas l'accroissement de pente de +0,14795.

Le désaccord atteint le niveau des textes. Pour V, après huit pas, les variations dues au sens réel des préférences vont dans le même sens que la transition historique sur 63 des 64 groupes. Mais en retranchant la moyenne de chaque série, la corrélation vaut **−0,367 [−0,563 à −0,123]**. Les groupes les plus touchés par la transition complète tendent à l'être moins par ce petit entraînement. La même corrélation pour le pas unique vaut −0,585 [−0,734 à −0,392]. Ces comparaisons exploratoires utilisent deux changements partageant un modèle de départ. Les moyennes, les signes et les rangs de sensibilité ne sont pas interchangeables.

Autre tentative de réfutation, prendre directement les deux matrices du vrai checkpoint DPO et les placer dans le réseau SFT. V **baisse de 0,00974** [−0,01175 à −0,00784]. Ces matrices, seules et avec le reste du réseau fixé au stade SFT, ne suffisent donc pas à provoquer l'augmentation moyenne historique. La corrélation centrée des changements vaut cette fois +0,422. Une greffe isolée ne donne pas la contribution qu'auraient les matrices en présence de toutes les autres mises à jour.

[Concordance des textes](calculs/alignment.csv) · [Approximation du premier ordre](calculs/linear.csv) · [Paramètres et doses](mesures/step-meta.json)

## Une paire dominante pour le gradient brut

La moyenne des dérivées de V selon les 64 gradients individuels bruts est +1,596 en unités de dérivée. L'exemple d'indice 42 donne +204,38 à lui seul. Sans lui, la moyenne devient −1,623. Cette quantité ne se mesure pas en points obtenus après Adam. L'optimiseur change le poids de chaque coordonnée. C'est la raison du [contrôle C19](Plan-influence.md).

Le pas d'Adam calculé sur les préférences réelles conduit à une variation de V prédite au premier ordre de +0,00017482. La médiane des amplitudes sur 512 orientations brouillées vaut 0,00060004. Parmi elles, **453 sur 512** ont une amplitude au moins aussi grande que celle du lot réel. C'est un contrôle géométrique de direction. Les vrais labels ne sont pas déclarés échangeables dans un modèle probabiliste.

Sur les 64 omissions possibles, la seule prédiction de changement de signe pour V concerne la paire 42. Sur les 64 inversions possibles d'une seule étiquette, deux seulement inversent le signe prédit. Les 642 projections utilisent chaque fois la transformation du premier pas d'Adam, suivie d'une approximation locale du changement de sortie. Nous avons ensuite réexécuté le réseau après avoir effectivement retiré la paire 42 et appliqué les deux mises à jour opposées. La demi-différence devient **−0,000392 [−0,000427 à −0,000357]**, très proche de la prédiction −0,00039182. Le premier résultat positif dépend donc du contenu précis du lot. Ce retrait a été choisi après inspection. L'intervalle de 95 % sur les sources d'évaluation ne corrige pas cette sélection.

Pour D, en revanche, aucune suppression ni inversion isolée ne donne de changement de signe au premier ordre. Sa demi-différence calculée après retrait reste négative, −0,000136 [−0,000219 à −0,000055]. Ce contraste entre V et D est un résultat local intéressant. Le changement de D sur le lot 2 reste compatible avec zéro.

L'indice 42 est compté à partir de zéro dans le premier lot. Il correspond à la source publique tulu-3-persona-if, quatrième fragment Parquet, ligne 57 915 indexée à partir de zéro. Les longueurs des deux suites après le prompt sont de 12 et 4 jetons, y compris les délimiteurs. Le contrôle lexical exploratoire trouve le mot « evaluate » dans la requête et deux occurrences du chiffre isolé 1 dans la réponse préférée. Cette combinaison d'une requête marquée par le lexique d'évaluation et d'un chiffre isolé de 1 à 5 dans la réponse préférée est unique parmi les 128 paires examinées. Les catégories ont été choisies après examen de l'influence. Il serait injustifié d'en déduire une règle générale ou même de classer la tâche d'origine comme notation sur cinq. [Contrôle des 128 paires sans leur texte](mesures/diagnostic.json).

[Gradient et suppression](calculs/gradient_signs.csv) · [Nuage de directions](calculs/direction_cloud.csv) · [Influence individuelle](calculs/leverage.csv) · [Retrait réexécuté](calculs/omit_effect.csv) · [Calcul](influence.py)

## Deux termes sur douze peuvent-ils à eux seuls changer la direction ?

Le [plan C39](Plan-chiffres.md) garde la paire dans le contexte et annule certains termes de sa perte. Les deux jetons « 1 » sont aux positions 0 et 6 de la réponse préférée. A désigne leurs deux contributions au gradient, B tout le reste de la paire, y compris la réponse concurrente. Le calcul conserve les 63 autres paires, les longueurs et un diviseur de 64 dans les quatre conditions. Pour chacune, on recalcule le pas d'Adam, on l'applique dans les deux orientations et on mesure la demi-différence de V. Les intervalles à 97,5 % concernent les deux tests annoncés, les deux autres sont à 95 %.

| Termes actifs de la paire 42 | Demi-différence de V | Intervalle sur les 64 groupes |
|---|---:|---:|
| Aucun | −0,000392 | −0,000427 à −0,000357 |
| B seulement | −0,000178 | −0,000234 à −0,000119 |
| A seulement | −0,000032 | −0,000084 à +0,000022 |
| A et B | +0,000175 | +0,000099 à +0,000256 |

**Le premier pari réussit, le second échoue.** Supprimer la perte des deux chiffres en gardant le reste inverse le signe. Conserver cette seule perte ne rétablit pas un effet positif établi. L'estimation reste légèrement négative et son intervalle inclut zéro. Il serait abusif d'en conclure que les chiffres ne font rien.

En moyenne sur les deux ordres d'ajout, les deux chiffres apportent +0,000356 et le reste +0,000210. Ensemble ils ajoutent +0,000566 au fond négatif des 63 autres paires. L'interaction de −0,000007 est faible. Le basculement observé est donc compatible avec un franchissement de zéro par des contributions presque additives. Les chiffres continuent de conditionner les jetons suivants même lorsque leur perte est neutralisée. Ce test n'identifie aucun effet général de la présence du symbole « 1 » dans un texte.

Au retour au cas complet sur un autre hôte, l'écart maximal aux logits initiaux de C3 reste sous 0,000025 pour les deux orientations, avec une restauration exacte sur les groupes de contrôle. Les huit normes des pas, identiques par symétrie à l'intérieur de chaque paire d'orientations, valent toutes 0,0054175 à sept décimales. L'écart de direction est mesuré pour un seul lot sélectionné après coup.

[Masques de perte](digit_loss.py) · [Détail du calcul](digit_scores.py) · [Métadonnées](mesures/digit-info.json) · [Quatre cellules](calculs/digit_cells.csv) · [Effets et interaction](calculs/digit_parts.csv) · [Reconstruction](calculs/digit_checks.csv)

## Ce que l'on peut attribuer au signal

Le sens des préférences a un effet causal mesurable pour ces mises à jour, ces matrices et ces deux lots. L'essai contredit l'explication selon laquelle la direction historique se déduirait simplement d'un premier pas représentatif dans ces deux matrices. Il ne prouve ni l'inutilité des préférences, ni la prépondérance d'une autre fonction de perte. On ignore ce qui se passerait à réseau entier, sur les longueurs et proportions réelles, avec l'ordonnancement historique et d'autres graines. L'expérience requise est décrite dans le [protocole de suite](Protocole-G.md).
