# C95 · Ce qui passe par une recombinaison des directions antérieures

[Plan C83](Plan-valeurs.md) · [Calcul des sous-espaces](span.py) · [Analyse](span_scores.py) · [Rangs et normes](mesures/span-meta.json)

L'objection suggérée par P25 était de vérifier si une réallocation entre composantes déjà présentes explique l'effet du préfixe. Pour chacune des 32 couches, huit têtes de valeurs et 43 positions, on regarde les 128 coordonnées du vecteur de valeurs. On décompose le déplacement de SFT à DPO en trois parties orthogonales dans la géométrie de ces coordonnées. Les cellules hybrides sont effectivement évaluées par le modèle SFT.

| Partie | Définition au sein de la même tête | Effet seule | Apport moyen sur les six ordres | Part de la norme au carré |
|---|---|---:|---:|---:|
| A | Changement d'amplitude à la position présente | +0,01292 | +0,01347 | 5,84 % |
| B | Autres directions engendrées par les valeurs SFT jusqu'à cette position | +0,06579 | +0,06927 | 25,85 % |
| C | Partie orthogonale à cet espace | +0,16025 | +0,16368 | 68,31 % |

**La recombinaison A+B seule produit +0,07947, soit 32,2 % de la greffe de +0,24643.** Son effet est positif dans les 16 groupes. C seule donne un effet plus important dans chacun d'eux. A+B manque la moitié du total de 0,04375 [0,03347, 0,05466]. La somme des apports moyens de A et B est inférieure à l'apport moyen de C de 0,08094 [0,06348, 0,09906]. Les deux critères à 97,5 % du pari de recombinaison sont donc réfutés dans le même sens. Le concurrent connaissait pourtant la destination DPO pour choisir la projection.

**La direction du résidu importe.** Après A+B, l'ajout de C authentique donne +0,16696 supplémentaire. Les deux rotations de C de même norme par vecteur font tomber l'effet total à +0,03927 et +0,04467, contre +0,24643. Les avantages de la vraie direction sont +0,20716 [0,17274, 0,24302] et +0,20176 [0,16767, 0,23954] à 97,5 %. Le second pari passe. Ce sont deux témoins fixes et non une distribution complète de rotations. La pente des logits conforte les deux résultats. Le mode ne les tranche pas.

Les rangs de la dernière position s'étendent de 35 à 43. Les vérifications d'orthogonalité, de reconstruction et de conservation de norme en double précision donnent une erreur maximale inférieure à 10⁻¹³ avant conversion pour le réseau. La masse sur les cinq notes dépasse 0,96. L'effet attribué à C varie de +0,16025 à +0,16696 selon l'ordre.

## Taille et portée de l'effet

Dans un [contrôle post hoc](energy.py), C représente 66,42 % de l'apport moyen pour 68,31 % de l'énergie du déplacement, définie comme la norme au carré. La différence de −1,88 point de pourcentage a un intervalle à 98,333 % de [−4,30, +0,32] sur les groupes de textes. B dépasse de 2,26 points sa part d'énergie [0,07, 4,40]. La taille du déplacement global reste fixe dans ce calcul, qui ne constitue pas un test de proportionnalité universelle. Ces fractions ne justifient pas de présenter C comme exceptionnellement efficace par unité d'énergie. Elles coexistent avec l'échec des rotations, qui préservent les normes mais modifient les directions.

L'opération A+B restreint la réallocation aux positions antérieures ou présentes d'une seule tête dans une seule couche. Une autre combinaison optimisée pour la note, ou entre têtes et couches, pourrait réussir. Le résidu orthogonal n'est pas une preuve d'apparition d'un concept absent du modèle supervisé. La base, la métrique et l'ordre des greffes comptent. Les 66,42 % de C et les 55,6 % de F de [C94](Facteurs.md) viennent de décompositions différentes du même effet. Il ne faut ni les additionner ni les multiplier pour déclarer une voie conjointe identifiée.

[Intervalles](calculs/span_effects.csv) · [Groupes](calculs/span_groups.csv) · [Contrôles](calculs/span_checks.csv) · [Énergie](calculs/energy.csv)
