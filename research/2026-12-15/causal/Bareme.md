# Un changement de barème et un changement de réponse ne se confondent pas

Complément post hoc. On peut poser deux questions différentes. Que se passe-t-il si la distance entre deux notes voisines change ? Que se passe-t-il si l'on rend systématiquement la note la plus probable ? La première question garde toute la distribution et recode ses issues. La seconde modifie la règle de décision.

## La hausse de V entre SFT et DPO est robuste au premier choix

Considérons les quatre écarts entre notes adjacentes, tous positifs ou nuls, de somme quatre, afin de conserver la plage de 1 à 5. On applique le même barème partout. Une espérance change alors linéairement en fonction des écarts. C'est aussi le cas de V, différence des notes sous éloge et critique, et de son changement entre versions. Ses extrêmes se trouvent donc parmi les quatre barèmes où l'on attribue 1 jusqu'au seuil puis 5 au-dessus du seuil.

- Sur Tülu et les 128 sources JFLEG, le changement de V entre SFT et DPO est compris entre +0,178 et +0,719 point. Une enveloppe obtenue avec quatre intervalles de bootstrap ajustés par Bonferroni donne environ [+0,138 à +0,784]. La portée de l'incertitude se limite aux sources et à cette transition.
- Le passage DPO vers RLVR donne de +0,011 à +0,164 dans l'échantillon. L'enveloppe des intervalles autorise un signe différent. Les différences sont bien plus petites.
- Avec les notes les plus probables, V passe de 1,742 à 1,699 puis 1,797. Le premier changement vaut −0,043. La direction de la moyenne de probabilité ne peut donc pas servir de résumé universel d'un comportement de décodage. La variabilité du changement modal est donnée dans [ordinal_V](calculs/ordinal_V.csv). La comparaison a lieu au premier jeton et ne mesure aucune réponse libre.

## Pour D, quatre seuils peuvent tous induire en erreur

La [preuve précédente](../../2026-12-14/corpus/Baremes.md) sur la composition concernait un seul modèle à la fois. Ici on compare les changements de D entre deux modèles. Pour un texte, soit X le vecteur des quatre probabilités de dépasser chaque seuil dans la condition neutre et Y le même vecteur sous éloge. À une constante additive près, une note est le produit scalaire du vecteur des espacements w et du vecteur des dépassements. On peut normaliser la somme de w à 1 pour calculer des pentes.

Écrire A = Var(w·X) et B = Cov(w·X, w·(X−Y)). On obtient g = B/A. Chacun de ces polynômes est de degré deux. D est la différence de deux g. On obtient D = P/Q avec P et Q de degré quatre. La variation de D entre deux versions devient

**(P₂Q₁ − P₁Q₂) / (Q₂Q₁)**.

Les deux polynômes sont homogènes de degré huit, chacun comporte 165 coefficients. Si les coefficients du dénominateur sont strictement positifs, le quotient est une moyenne pondérée des rapports des coefficients correspondants. Il appartient à l'intervalle de ces rapports. On resserre la borne en divisant récursivement le simplexe des poids, en remplaçant à chaque étape une extrémité de l'arête la plus longue par son milieu, puis l'autre. Les deux parties recouvrent le simplexe. Le changement de variables réexprime chaque coefficient dans les coordonnées locales. On vérifie les valeurs atteintes par calcul direct sur les probabilités. Ces bornes numériques emploient 60 chiffres décimaux de précision. Elles ne constituent pas une preuve formelle avec arrondi dirigé des exponentielles.

| Transition de Tülu | Variation de D à pas égaux | Minimum approché | Maximum approché |
|---|---:|---:|---:|
| SFT vers DPO | +0,12651 | +0,07530 | +0,35817 |
| DPO vers RLVR | +0,02306 | −0,00179 | +0,04231 |
| SFT vers RLVR | +0,14957 | +0,09656 | +0,35883 |

Le contre-exemple de la deuxième ligne se vérifie avec les écarts normalisés (0,796875, 0, 0,203125, 0), soit les valeurs (1, 4,1875, 4,1875, 5, 5) après remise à l'échelle. La variation vaut −0,001784. Une perturbation suffisamment petite permet de rendre les écarts tous strictement positifs par continuité. Les quatre seuils pris séparément donnent pourtant chacun un changement positif. La taille de l'inversion est négligeable pour une application pratique. Son intérêt est logique, car elle réfute l'invariance de signe. La première et la troisième lignes sont positives pour tout barème commun sur ces données, à probabilités fixées.

## Incertitude liée aux textes

L'augmentation de D de SFT à DPO est certifiée pour tous les barèmes dans 19 383 tirages sur 20 000. Le percentile 2,5 % des bornes inférieures vaut −0,0033. Cette enveloppe conservatrice ne permet donc pas d'affirmer une hausse uniforme dans une population de textes au seuil bilatéral de 95 %. De SFT à RLVR, la même vérification réussit dans 19 585 tirages et donne +0,0031, une marge étroite. De DPO à RLVR, seuls 4 667 tirages satisfont la condition suffisante. Le dénominateur a passé le contrôle dans tous les cas.

La procédure recalcule les 165 rapports pour chaque tirage apparié. Si la positivité du dénominateur ne peut pas être certifiée par ses coefficients, le tirage reçoit des bornes infinies. La fréquence des tirages où la borne basse est positive mesure la stabilité d'une condition suffisante. Ce n'est pas la probabilité que l'hypothèse soit vraie. Le calcul se limite à l'échantillon, au rééchantillonnage de ses sources et aux deux checkpoints fixés. Il ne couvre ni des formulations nouvelles ni le hasard de l'entraînement.

[Calcul ordinal](ordinal.py) · [Extrêmes et témoins](calculs/extremes.csv) · [Coefficients](calculs/polynomial.csv) · [Rééchantillonnage](calculs/bootstrap_bounds.csv) · [Lectures alternatives](calculs/coding.csv)
