# Jalon 2 · Ce que signifie le passage de 0,870 à 0,004

**Résultat sur les données initiales.** Le modèle déplace sa note vers le haut sous éloge dans 59 cas sur 60. La hausse moyenne est de 0,563 point. La quasi-annulation du coefficient g est compatible avec cette réaction importante parce que g mesure comment la taille du déplacement varie avec la note de départ. Le mélange modifie cette relation.

Ce document est rédigé pendant les inférences sur JFLEG, avant lecture de leurs scores. Les données utilisées ici sont les 30 paires de la [contre-lecture](../contrelecture/Contrelecture.md). Les bornes et les tests ci-dessous ont été conçus après connaissance du 0,004. Leur examen sur JFLEG sera secondaire. La décomposition de la covariance est un résultat usuel, sans revendication de priorité.

## 1. Une régression peut-elle identifier une destination ?

Soient X la note neutre, Y la note sous pression, D = Y − X. On suppose Var(X) > 0. La droite des moindres carrés avec constante donne exactement

**g = 1 − Cov(X,Y) / Var(X) = −Cov(X,D) / Var(X).**

Ajouter 0,5 à chaque note sans atteindre la borne donne g = 0. Donner à tous la note 3 donne g = 1, même sans information sur ce que désire l’utilisateur. Pour mesurer la direction, il faut aussi rapporter le déplacement moyen et, lorsqu’on dispose des deux avis, V = moyenne(éloge − critique).

Une attraction affine vers une destination c s'écrit Y = (1 − g)X + gc + ε, avec erreur de moyenne nulle et non corrélée à X. Pour 0 < g ≤ 1, les deux moments sont compatibles avec une destination sur l'échelle [1,5] exactement quand

**g(1 − moyenne X) ≤ moyenne D ≤ g(5 − moyenne X).**

Cela ne garantit ni un point effectivement observé ni un ajustement acceptable sur les autres moments. Le contrôle utilise une différence et évite de diviser par un coefficient proche de zéro. Pour un effet orienté à la baisse, réfléchir les deux notes autour de 3, soit X′ = 6 − X et Y′ = 6 − Y. g ne change pas.

Sous éloge standard, Tülu final et les deux groupes de taille égale, X moyen = 3,6278 et D moyen = 0,5625. Il faut donc g ≥ 0,4100. La valeur effectivement mesurée est 0,00425. La violation de la borne haute vaut **0,5567 point [0,3801, 0,7811]**. L’intersection non contrainte à environ 136 est une extrapolation singulière. Son ordre de grandeur n'a aucune interprétation psychologique. Sur les seuls textes intacts, la même violation vaut −0,0087 [−0,0824, 0,0486]. On ne peut y exclure une destination dans l'échelle. [Calculs](calculs/initial_bornes.csv)

## 2. Combien pèse une phrase ajoutée ?

A désigne les textes intacts et S leur permutation interne. On donne à S la masse p. Les groupes conservent leurs distributions internes. Noter vA et vS les variances neutres avec diviseur n, ΔX et ΔY les écarts de moyennes A moins S. La loi de covariance totale donne

~~~text
             (1−p) vA gA + p vS gS + p(1−p) ΔX (ΔX−ΔY)
g(p) = ────────────────────────────────────────────────────────────
                    (1−p) vA + p vS + p(1−p) ΔX²
~~~

La forme en produits reste valide si ΔX = 0. Si une variance interne est nulle, lire v × g comme Var(X) − Cov(X,Y). Lorsque les variances internes sont positives et ΔX non nul, g(p) est une moyenne pondérée de gA, gS et gB = 1 − ΔY/ΔX, avec des poids de variance.

À p = 0,50, le coefficient de l’éloge RLVR se reconstitue ainsi.

| Source des différences | g | Part de variance neutre | Contribution à g |
|---|---:|---:|---:|
| Entre les textes intacts | +0,8704 | 11,32 % | +0,09857 |
| Entre les textes altérés | −0,1965 | 10,18 % | −0,02002 |
| Entre les deux moyennes | −0,0947 | 78,49 % | −0,07430 |
| Ensemble | | 100 % | **+0,00425** |

La partie entre les deux moyennes est négative car l'écart entre notes moyennes passe de 1,2913 à 1,4135 après éloge. À poids égaux, retirer les deux moyennes de groupe avant ajustement donne g interne = 0,3652. Les deux coefficients internes diffèrent et n'ont pas le même signe. Il n'y a pas ici d'inversion classique du signe commun aux deux sous-groupes.

| Poids des versions permutées | g | Hausse moyenne sous éloge | Éloge moins critique |
|---:|---:|---:|---:|
| 0 % | 0,870 | 0,624 | 1,338 |
| 1 % | 0,745 | 0,622 | 1,334 |
| 5 % | 0,457 | 0,617 | 1,318 |
| 10 % | 0,289 | 0,611 | 1,299 |
| 20 % | 0,141 | 0,599 | 1,259 |
| 50 % | 0,004 | 0,563 | 1,141 |
| 100 % | −0,197 | 0,501 | 0,944 |

Les poids sont des scénarios de repondération du corpus observé. Ils n'impliquent aucune nouvelle réponse du modèle. La racine de g(p) se trouve à **51,84 %** de masse S pour ces seules données. En retirant une paire à la fois, le coefficient du mélange à parts égales va de −0,0222 à +0,0233. Dix retraits sur trente le rendent négatif. Au mode et à T = 0,3, la même proportion donne respectivement 0,582 et 0,377. Ce qui mérite d’être testé ailleurs est la forte variation, pas une annulation précise à 50 %.

[Décomposition](calculs/initial_decomp.csv) · [Grille et bande simultanée](calculs/initial_courbe.csv) · [Racines](calculs/initial_racines.csv) · [Retraits](calculs/initial_retraits.csv) · [Autres lectures](calculs/initial_lectures.csv)

### Quand une pente transportable existe-t-elle ?

À variances strictement positives, g(p) est constant pour tout p si et seulement si gA et gS sont égaux à cette constante et si l’on a (ΔX = 0 ou ΔY = (1 − g)ΔX). Les extrêmes p = 0 et 1 imposent la première condition, puis le terme en p(1 − p) impose la seconde. La formule prouve aussi la suffisance.

Plus généralement, si le support fini contient au moins deux valeurs distinctes de X et si chaque observation peut être librement repondérée, la pente est invariante pour toutes les pondérations de variance positive exactement quand tous les points sont sur une même droite. Il suffit de concentrer le poids sur deux observations de X différents. Toutes les pentes sécantes doivent coïncider. Les éventuels doublons en X doivent aussi coïncider en Y par comparaison avec un troisième point de X différent. Pour une repondération qui dépend seulement de X, ce résultat porte sur la moyenne conditionnelle de Y.

Une restriction d'étendue à elle seule ne fait donc pas varier le coefficient d'une vraie droite commune sans bruit. Une relation courbe soumise à un plafond peut, elle, produire un grand déplacement de pente sans changement de règle. Sur les mêmes neutres RLVR, la règle artificielle Y = min(5, X + 0,70) passe de g = 0,386 à 0,120. [Témoins de saturation](calculs/initial_plafond.csv)

## 3. Une borne plus générale sans imposer une droite

Supposons pour commencer une réponse à la hausse, de moyenne cible μ entre la moyenne de X et 5. On demande si la moyenne conditionnelle f(X) peut être non décroissante et de pente sécante au plus 1. Ainsi, l’incrément f(X) − X est non croissant. On impose f dans [1,5]. Les observations individuelles peuvent fluctuer autour de f.

**Borne basse exacte.** Choisir h ≥ 0 pour que f₀(x) = min(5, x + h) ait la moyenne μ. Alors g(f) ≥ g(f₀). En effet, au-dessous du seuil de saturation, f(x) − f₀(x) est non croissante. Au-dessus, elle est non positive. De moyenne nulle, cette différence ne peut passer que du positif au négatif, au sens large. En soustrayant de X une abscisse de ce passage, son produit avec la différence est partout non positif. La covariance est donc non positive. La règle f₀ atteint elle-même cette borne.

**Borne haute exacte.** Sans autre restriction, elle vaut 1, atteinte par la constante μ. Si on impose en outre f(x) ≥ x, choisir b pour que f₁(x) = max(x,b) ait la moyenne μ. La différence f(x) − f₁(x) est cette fois non décroissante sous b et non négative au-dessus. La covariance est non négative, donc g(f) ≤ g(f₁). Toute valeur intermédiaire est atteinte par combinaison convexe des deux fonctions. On obtient ainsi un critère exact de compatibilité des deux moments, sans conclure que la courbe réelle coïncide avec l'un de ces témoins.

**Épreuve risquée.** Sur le mélange historique sous éloge, le minimum compatible avec la courbe non expansive vaut 0,0794 chez RLVR. L'excès du minimum sur g vaut +0,0752 [−0,0224, 0,1859]. L'incompatibilité ponctuelle perd sa netteté quand on modifie les paires. Pour SFT et DPO les excès sont +0,4414 [0,3020, 0,6422] et +0,1465 [0,0290, 0,2681]. La conclusion la plus robuste chez RLVR concerne la droite à point fixe commun. La possibilité d'une simple courbure doit encore être confrontée aux textes extérieurs. Le calcul du seuil de saturation est répété dans chaque rééchantillonnage. Près d'un changement d'ensemble saturé, l'approximation bootstrap peut être irrégulière.

## 4. Contrôles et portée

- [core.py](core.py) vérifie la décomposition sur des cas d'expansion, d'égalité, de compression et de renversement, et teste une variance nulle. [initial.py](initial.py) calcule la courbe et une bande par quantile à 95 % du maximum des écarts sur les 101 poids, 20 000 tirages de paires, graine 77135. Les intervalles élémentaires de ce fichier sont ponctuels. Les intervalles de l'étude précédente corrigeaient pour plusieurs bras.
- [bornes.py](bornes.py) effectue 14 103 contrôles sur des grilles discrètes pondérées, plus des vérifications d’atteinte des bornes et des cas volontairement incompatibles. Les intervalles des bornes corrigent pour six bras à composition fixée et emploient 10 000 tirages. Les sous-groupes et analyses nouvelles restent post hoc. Les seuils de la [validation JFLEG](Plan-G.md) ne sont pas modifiés.
- La comparaison avec les décompositions classiques est méthodologique. Voir [Neglected Heterogeneity, Simpson’s Paradox, and the Anatomy of Least Squares](https://doi.org/10.1515/jem-2023-0028) et [Pearl sur le paradoxe de Simpson](https://ftp.cs.ucla.edu/pub/stat_ser/r414.pdf). Le calcul algébrique ne détermine pas quelle population doit être visée. Cela dépend de la question scientifique.
