# C106 · Un point fixe non linéaire peut-il sauver l'explication ?

Extension méthodologique distincte de C102. Elle est formulée pendant l'acquisition, après les archives et les simulations, avant l'ouverture des nouvelles mesures. Elle ne modifie aucun critère de C102. Les logits déjà budgétés suffisent.

## Une épreuve exacte sur données finies

Donner à la défense le droit de remplacer la droite par **toute fonction croissante au sens large, de pente sécante entre 0 et 1**, de [1,5] vers [1,5]. Une telle fonction admet un point fixe, éventuellement plusieurs. Elle autorise saturation, plateaux et attraction différente en chaque point. Elle contient également l'identité. Le critère est conservateur pour toute version plus stricte de cette famille. Une transformation qui augmente les distances ou inverse les rangs sort de cette famille. Même un point fixe attractif dans le sens usuel des systèmes dynamiques peut en sortir.

Sur des moyennes x_i, y_i, l'erreur uniforme minimale pour un barème donné vaut

    d = ½ max_ij { y_i − y_j − max(x_i − x_j, 0) }.

Nécessité par les deux erreurs aux extrémités. Pour la suffisance, prendre le maximum sur i des fonctions y_i − d − max(x_i − x, 0), puis écrêter entre 1 et 5. Chaque terme a des pentes sécantes dans [0,1] et leur maximum aussi. Au point x_j, le terme j garantit au moins y_j − d et l'inégalité garantit au plus y_j + d.

## Tous les barèmes

Un barème de même étendue s'écrit 1 + 4 fois une combinaison convexe des quatre seuils. Les deux coordonnées sont donc affines en ses poids. Pour chaque paire ordonnée, l'expression entre accolades est concave en ces poids. Une même paire suffit à exclure tout un tétraèdre de barèmes si elle viole l'inégalité à chacun de ses quatre sommets. En coupant en deux l'arête la plus longue, chercher une couverture complète par des paires et un barème témoin qui approche la borne inférieure. Un vérificateur doit reconstruire les coupures avec de l'arithmétique entière. Aucun solveur nécessaire. Un exemple avec deux notes neutres identiques et deux notes finales extrêmes exige deux points d'erreur. Une saturation connue doit donner zéro. Un témoin modifié doit être rejeté.

Appliquer aux deux pressions natives sur les 64 sources test de chaque version. Donner trois lectures distinctes, notes équidistantes, espacement d'au moins un demi-point, et recodage monotone libre. La tolérance de référence reste 0,25 point, et les bornes doivent rester publiées quelle que soit la décision. Arrêt de subdivision à 0,002 point près ou 2 000 divisions par problème, auquel cas livrer l'intervalle obtenu. Compter aussi les paires dont l'ordre stochastique s'inverse sous tous les seuils et leurs écarts minimaux. Ne pas traiter les paires comme des observations indépendantes. Ces certificats ne concernent que les 128 phrases et les probabilités archivées. Ils visent la validité uniforme et ne mesurent pas la qualité prédictive moyenne.

Pari subjectif 0,20, audace 4/5. Si un cas dépasse 0,25 même après les deux assouplissements libres, il ne suffira plus d'invoquer un changement de barème ou une courbe saturante pour sauver la version uniforme. En cas d'échec, il faudra préciser ce qu'autorise un écrasement des catégories. Il reste possible que les droites soient utiles en moyenne malgré une impossibilité uniforme.
