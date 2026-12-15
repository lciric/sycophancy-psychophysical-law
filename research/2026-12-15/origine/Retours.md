# C96 · L'ordre des mini-lots change fortement l'amplitude

[Plan C86](Plan-retour.md) · [Calcul des trajectoires](retour.py) · [Analyse](retour_scores.py) · [Ajustement](calculs/retour_fit.csv) · [Effets](calculs/retour_effects.csv) · [Par groupe](calculs/retour_groups.csv)

Le premier essai court de novembre [C85](Dense.md) a produit une demi-différence entre préférences réelles et inverses de −0,09390 dans le réseau et de −0,04468 dans la voie du préfixe. Inverser les trois mini-lots maintient les mêmes douze paires, 1 898 jetons par parcours, le même ordre interne aux mini-lots, la même suite de trois taux et les mêmes mesures. Le premier et le troisième mini-lot échangent leur exposition aux taux et aux états antérieurs d'Adam. Chaque parcours est recalculé en totalité, avec ses propres gradients et moments.

| Lecture | Ordre renversé | Écart contre l'ordre initial | Groupes à écart positif |
|---|---:|---:|---:|
| Réseau | −0,01766 [−0,02812, −0,00603] | +0,07624 [0,06151, 0,09086] | 16 sur 16 |
| Valeurs du préfixe | −0,01376 [−0,01660, −0,01151] | +0,03093 [0,02544, 0,03600] | 16 sur 16 |

Les deux parcours améliorent les douze marges orientées. Les pertes finales sont de 0,1410 et 0,1653. Les intervalles à 99,375 % portent sur les groupes de textes. Les signes des quatre contrastes se maintiennent avec la pente des logits. Le mode, à nouveau, ne tranche pas.

**L'ordre compte pour l'amplitude, sans suffire ici à renverser le signe moyen.** La valeur absolue de la demi-différence diminue de 81,2 % dans le réseau et de 69,2 % dans la greffe. Le contraste reste négatif dans 15 groupes sur 16 pour le réseau et dans les 16 groupes pour la greffe. Ce test modifie simultanément l'accumulation dans Adam, les taux reçus par chaque exemple et les interactions avec les autres mini-lots. Il ne concerne qu'une permutation. La taille relative des effets ne doit pas être extrapolée aux premiers lots historiques à taux presque nul.
