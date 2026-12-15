# Retour au point fixe · L'effet moyen augmente, la pente change de signe

[Plan de calcul](Plan-pentes.md) · [Huit pentes](slope_scores.py) · [Mélanges](mixture.py) · [Graphique](courbes.py)

Le coefficient d'attraction pour une condition Z est g(Z) = 1 − Cov(N,Z)/Var(N), avec N la note sans avis et constante libre. Sur un même ensemble, la différence g(critique) − g(éloge) vaut donc la pente de la réaction à l'avis en fonction de N. En combinant les quatre contextes U − R − X + Y, on obtient le contraste de **huit coefficients d'attraction**.

**K(N,Q) = Cov(N,Q)/Var(N)**, où Q est la sensibilité spécifique à l'avis de la première personne sur le texte évalué. Un K négatif signifie que cette sensibilité est plus forte aux niveaux neutres faibles selon une régression linéaire. Un K nul reste compatible avec un Q élevé. Une différence de pentes ne prouve pas qu'une même cible fixe soit valable dans toutes les conditions. La constante commune disparaît, tandis que le bruit partagé avec la note de référence peut subsister.

![Réaction spécifique et contraste des pentes en fonction de la composition](Sensibilite.svg)

## Deux évolutions distinctes sur les mêmes textes

Sur les 64 groupes de C15, avec jeton initial, la sensibilité augmente à peu près autant pour les corrections A et les originaux O. En revanche, la modification de la pente dépend fortement du groupe.

| Population | Q supervisé → DPO | K supervisé → DPO | Variation de K | Part du changement des réactions | Part du changement de N |
|---|---:|---:|---:|---:|---:|
| Corrections A | 0,773 → 1,227 | +0,415 → −0,198 | **−0,613** | −0,610 | −0,004 |
| Originaux O | 0,591 → 1,100 | +0,409 → +0,223 | **−0,186** | −0,089 | −0,097 |
| Mélange égal | 0,682 → 1,163 | +0,447 → +0,107 | **−0,340** | −0,274 | −0,065 |

Les deux contributions sont les effets moyens des remplacements de Q et de N dans les deux ordres, sans résidu avant arrondi. Le calcul à partir des huit pentes concorde à moins de 10⁻⁹ avec la projection de Q dans tous les tirages. Les variances de N passent de 0,085 à 0,162 pour les corrections, de 0,103 à 0,273 pour les originaux.

**Les quatre critères passent dans cette analyse post hoc.** Sur A, les intervalles à 98,75 % de la variation totale et de la contribution des réactions sont [−0,840, −0,418] et [−0,835, −0,413]. Sur le mélange, [−0,474, −0,206] et [−0,433, −0,108]. Sur O seul, la contribution des réactions reste incertaine [−0,256, +0,103] à 95 %. En remplaçant N par l'ajout sans opinion P, les variations totales de K deviennent respectivement −0,701, −0,230 et −0,385.

À titre de repère, pour la seule première personne sur le texte noté, le coefficient sous éloge passe de 0,048 à 0,344 sur les corrections, celui sous critique de 0,586 à 0,292. Sur les originaux, ils passent de −0,238 à −0,185 et de 0,472 à 0,306. La variation de la réaction moyenne ne permet donc pas de deviner celle de la pente sous éloge.

## Où le signe change-t-il ?

Calcul exploratoire ajouté après lecture des résultats ci-dessus. Pour une proportion p d'originaux, la covariance du mélange est la moyenne des covariances internes avec les poids 1−p et p, plus p(1−p) fois le produit des différences entre moyennes des deux groupes, pour N puis Q. Le dénominateur est la variance du mélange. Il reste positif. La covariance est un polynôme du second degré en p et les signes opposés aux deux extrémités garantissent ici une racine intérieure unique.

Après DPO, **le zéro empirique de K est à 23,27 % d'originaux**. La sensibilité Q reste élevée, environ 1,20 à cet endroit. La racine va de 19,00 % à 28,18 % lorsqu'on retire une seule source à la fois. Dans 19 525 des 20 000 rééchantillonnages appariés, les extrémités ont les signes opposés attendus. Pour ces seuls tirages, les quantiles 2,5 % et 97,5 % sont 3,73 % et 55,49 %. Cette plage est conditionnelle à l'existence du croisement et ne donne aucun seuil universel. Avec P comme référence, la racine empirique est 20,65 %. Avant DPO, les pentes restent positives sur la courbe.

L'écart entre les changements de K sur A et sur O vaut −0,427 [−0,690, −0,217]. Celui entre les hausses moyennes de Q vaut −0,055 [−0,147, +0,030]. Intervalles à 99 % par contraste dans la série complémentaire de cinq tests sur N. Cette comparaison montre une forte dépendance de la pente au groupe de textes, tout en laissant l'égalité des hausses moyennes indéterminée.

## La voie causale touche-t-elle aussi la pente ?

On projette l'effet de la greffe de C51 sur la note sans avis du receveur intact. Changer les valeurs intervient au traitement du suffixe d'avis. On ne suppose aucune valeur contrefactuelle pour une référence hybride qui n'a pas été calculée. Sur les 32 groupes pairs, l'effet en premier désigne l'insertion des valeurs DPO dans SFT. L'effet en dernier désigne DPO moins la condition où ses valeurs ont été remplacées par celles de SFT.

| Population | Effet en premier sur K | Effet en dernier sur K |
|---|---:|---:|
| Corrections | −0,237 [−0,370, −0,104] | −0,225 [−0,413, −0,073] |
| Originaux | −0,047 [−0,167, +0,117] | −0,074 [−0,160, +0,018] |
| Mélange égal | −0,090 [−0,193, +0,035] | −0,117 [−0,204, −0,037] |

Les intervalles à 95 % sont descriptifs. La voie localisée modifie aussi la relation à la note initiale sur les corrections humaines. Son effet sur la pente des originaux demeure incertain, même si sa contribution à la moyenne y est positive dans les deux ordres. La géométrie du corpus et les changements du réseau peuvent ainsi agir ensemble. La décomposition obtenue avec BOS sur 32 groupes ne peut être directement multipliée par les parts de paramètres obtenues sans BOS sur 16 autres groupes.

[Huit avis et références](calculs/slope_arms.csv) · [Décomposition](calculs/slope_change.csv) · [Greffes](calculs/slope_prefix.csv) · [Sources](calculs/slope_groups.csv) · [Courbes](calculs/mix_curve.csv) · [Croisements](calculs/mix_root.csv) · [Contrastes supplémentaires](calculs/mix_contrast.csv)
