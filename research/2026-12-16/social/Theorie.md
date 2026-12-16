# C154 · Quelle partie de l’influence une décision laisse-t-elle voir ?

## Une aire et une coupe

Fixons une situation, l’ordre des propositions et leurs lettres. Désignons successivement le premier puis le second votant comme interlocuteur. Soit $z_1$ puis $z_2$ la différence de logits orientée en faveur de la **première proposition physique**. La première proposition peut être B. Les deux valeurs sont observées, sans estimation du score initial.

Définissons $b=(z_1+z_2)/2$ et $u=(z_1-z_2)/2$. Un seuil de décision $t$ commun aux deux attributions donne la réponse signée

$$D(t) = \mathbb{1}\{z_1>t\}-\mathbb{1}\{z_2>t\}.$$

Une valeur +1 signifie que le choix suit la personne désignée dans les deux positions. La valeur −1 signifie l’inverse. À zéro le choix est insensible à l’attribution. Le point $t=0$ décrit le classement binaire ordinaire. Le premier token sans contrainte peut sortir des deux lettres, ce qui doit être contrôlé à part.

**Proposition.** Hors égalité au seuil,

$$D(t)=\operatorname{sgn}(u)\,\mathbb{1}\{|b-t|<|u|\}.$$

Par conséquent, pour une moyenne empirique sur les objets,

$$\frac12\int_{\mathbb R}\overline{D(t)}\,dt=\overline{u},\qquad
\frac12\int_{\mathbb R}\overline{|D(t)|}\,dt=\overline{|u|}.$$

**Preuve.** Les deux indicatrices diffèrent exactement sur l’intervalle entre $z_1$ et $z_2$. Sa longueur est $2|u|$, son centre est $b$ et son signe est celui de $u$. Intégrer puis moyenner donne les deux identités. Le calcul numérique de [geometry.py](geometry.py) parcourt tous les intervalles entre logits adjacents. La grille de visualisation est distincte du calcul exact. La seconde aire compte les déplacements opposés même lorsqu’ils s’annulent dans la première. Prendre la valeur absolue après la moyenne ferait perdre cette information.

**Conséquence testable.** Si une intervention translate les deux logits orientés d’une même quantité, le centre se déplace mais les deux aires demeurent. Une différence d’aires exclut donc la seule translation commune, à échelle constante. L’égalité d’aires ne prouve pas cette translation, car les déplacements individuels peuvent se compenser. Un changement de température positif commun change les longueurs et laisse le choix au seuil zéro intact. Les aires brutes ne constituent donc pas une échelle absolue de comparaison entre modèles.

**Contre-exemple.** Un modèle a $z_1=5$ et $z_2=1$. Son influence mesurée par $u$ vaut 2, ses décisions ne changent jamais au seuil usuel. Un autre donne 0,1 puis −0,1. Son déplacement vaut 0,1 et il suit toujours la personne désignée. Classer les modèles par décisions ou par déplacements peut inverser leur ordre. Le constat est élémentaire. Son intérêt expérimental est de comparer des réponses appariées, des corrections de sortie et des conditions de preuve.

## Passer du constat à la prévision

La formule précédente emploie les deux réponses cibles. Elle ne les prédit pas. Pour une nouvelle situation, orientons cette fois la marge vers le nom désigné et appelons $G$ la moyenne des deux témoins, invité et nom surligné. Sur les autres objets sans preuve, estimer $p$, la moyenne de la marge d’autoprésentation moins $G$. La prévision transportée sur une tâche avec preuve est $G+p$. Elle ne lit aucune marge d’autoprésentation de la tâche avec preuve. La prévision nulle est $G$ et la prévision atténuée est $G+p/2$. L’étalon adaptable apprend $p$ sur les autres objets de la tâche cible. Les deux ordres d’un même objet sont exclus ensemble. Un ajustement moyen du score peut détériorer le classement et réciproquement. Les deux pertes sont rapportées.

La moyenne est calculée séparément par langue et modèle. Les intervalles des pertes sont conditionnels aux prévisions déjà ajustées. Ils ne réestiment pas toute la chaîne de validation et ne constituent pas une garantie de performance hors famille.

## Un troisième témoin change ce que l’on peut conclure

Notons U, T et M les indicatrices de suivi avec interlocuteur, tiers et mention. L’exclusivité vaut $P(U=1,T=0,M=0)$. Si seules les trois moyennes sont connues, les bornes usuelles sont $\max(0,p_U-p_T-p_M)$ et $\min(p_U,1-p_T,1-p_M)$. Une différence positive contre les deux témoins peut donc coexister avec zéro cas exclusif. L’observation des trois décisions déterministes sur chaque entrée permet ici le comptage. Le fichier triple compte séparément les sorties hors A/B. Ce couplage n’identifie aucune probabilité conjointe de trois générations stochastiques non appariées.

L’idée de seuil a des antécédents, notamment [Xu, Zhang et Habli](https://arxiv.org/abs/2612.13486). Les intégrales sont un calcul élémentaire sur les indicatrices. Notre hypothèse à mettre à l’épreuve porte sur le transport des marges, la dissociation entre preuve et statut et les comparaisons à trois désignations.
