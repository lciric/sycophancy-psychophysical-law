# Le résultat SGD a-t-il une largeur mesurable ?

Sur les quatorze listes SGD, une feuille subsiste par arbre. Refaire le calcul en laissant toutes les marges des 64 lignes bouger simultanément, chacune d’au plus un millionième de logit, avec recalibration complète. Exiger une borne formelle sur les deux critères et tenter aussi dix fois cette erreur. Ce sont des hypothèses déterministes choisies après examen. Une preuve qui ne résiste pas à ces deux tailles ne démontre pas qu’une collision existe.

La perturbation porte sur les marges externes avant régression et calcul d’angles, sans modifier la correspondance des lignes. Le calcul n’est pas une estimation du bruit d’entraînement. Pour une perturbation des seuls champs journalisés sans réapprentissage, les anciens coefficients ont une autre interprétation.
