# Le faux de la face 7 et une hypothèse sans étalonnage inverse

Dans le contrôle réajusté, une transposition volontaire de deux lignes sur la face 7 de Smol SGD donne 60 mauvaises distances et passe pourtant la voie des deux signes lus séparément. Le test d’angle sur les différences jumelles échoue sur ce faux. La garantie d’unicité à lectures fixées reste conditionnelle. Elle ne s’étend pas à l’ensemble des lectures que la même procédure pourrait choisir.

Nouveau pari après cet échec. Sous une réponse affine exacte, deux paires de réseaux qui changent le même ensemble de choix dans la même direction ont des vecteurs de déplacement identiques. Affaiblir cette condition jusqu’à exiger leur seul produit scalaire strictement positif. Appliquer le même contrôle à toutes les arêtes, aux diagonales et aux directions d’ordre supérieur de la géométrie proposée. Vérifier les changements d’unités, les fausses listes et les angles les plus faibles. Une condition relationnelle sur les marges brutes évite un nouvel ajustement des lectures.

Tenter d’éliminer toutes les permutations du graphe d’erreur uniforme par cette contrainte supplémentaire. Un témoin contre l’unicité suffit à faire tomber la prétention. Un échec de propagation ne suffit pas à démontrer l’ambiguïté. Distinguer une borne à coefficients gelés du cas où le rival réajuste totalement sa calibration.
