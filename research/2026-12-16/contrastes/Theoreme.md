# Une conversion de marge en probabilité peut faire passer le degré de un au maximum

## Énoncé

Pour chaque histoire $y\in\{-1,1\}^p$ on lit un vecteur $x(y)$. Un lecteur essaie chaque z possible et choisit l’unique maximum de

$$s(x,z)=x^\top Wz+t(z).$$

Le biais t est une combinaison linéaire de produits de signes distincts. On appelle degré minimal le plus petit $d\ge1$ pour lequel un seul lecteur de cette forme, avec t de degré au plus d, est strictement correct sur tout le cube. On autorise une colonne constante dans x, sans effet sur la définition. Si aucun lecteur ne convient le degré est infini. Au degré un, le maximum se calcule par p seuils affines indépendants.

**Théorème.** Les seules fonctions continues strictement croissantes sur la droite réelle qui préservent universellement le degré lorsqu’on les applique à toutes les coordonnées sont les fonctions affines croissantes. Pour toute fonction continue strictement croissante non polynomiale et tout $p\ge3$, il existe une observation affine inversible de p signes, de degré initial un, qui passe au degré p. Pour la fonction logistique on donne une construction explicite, à probabilités rationnelles. La transformation est la même pour les p coordonnées. Les observations gardent tout leur contenu et leur ordre.

Le degré mesure la complexité d’un lecteur dans des coordonnées données. En autorisant une fonction inverse en prétraitement, on récupère naturellement le lecteur initial. Ce théorème ne décrit pas l’ordre des interactions neuronales.

## Preuve par intervalles

Écrire $y=(u,v)$, avec u un signe et v les $m=p-1$ autres. Prendre pour première mesure $H(v)+\epsilon u$, H affine, $\epsilon>0$. Les autres mesures sont $c v_j$, avec $c>0$. La carte est affine inversible. Après la transformation commune f, les autres mesures restent affines et non constantes en leur propre signe. Pour la première, poser

$$L_v=f(H(v)-\epsilon),\quad U_v=f(H(v)+\epsilon),\quad q(v)=\prod_j v_j.$$

**Lemme.** Un lecteur de degré au plus d existe si et seulement si l’on peut placer dans chaque intervalle ouvert $(L_v,U_v)$ une valeur $T(v)$ dont le développement en produits de signes est de degré au plus $\max(1,d-1)$.

Pour la nécessité, comparer les deux histoires qui ne diffèrent qu’en u. Après division par deux le contraste de score est un multiple de la première mesure, plus une fonction affine de v et les termes du biais contenant u, débarrassés du facteur u. Le multiple doit être strictement positif car la bonne décision s’inverse de $L_v$ à $U_v$. Le seuil doit donc satisfaire exactement la contrainte du lemme.

Pour la suffisance, lire d’abord v sans erreur à l’aide des autres coordonnées. Le score pour u est alors le signe candidat multiplié par la différence entre la première mesure et T. Pour T affine, écrire cette différence avec les autres mesures et une constante. Tout terme de degré plus élevé est utilisable dans le biais en le multipliant par le signe candidat de u. On obtient un score unique en donnant aux décisions de v un poids assez grand pour que leur première erreur ne puisse être compensée sur le cube fini. Cette construction n’utilise pas v en entrée.

Le seul produit de degré m sur v est q. Le degré p est donc nécessaire et suffisant exactement lorsque

$$\sum_v q(v)\,T(v)\ne0$$

pour tout choix strictement intérieur aux intervalles. En effet, si une telle somme est nulle, le coefficient de q s’annule et le degré en v est au plus $m-1$. Réciproquement le milieu de chaque intervalle donne toujours un lecteur de degré p. De façon calculable, poser $M_v=(L_v+U_v)/2$ et $r_v=(U_v-L_v)/2$. La condition de degré maximal est $|\sum q M|\ge\sum r$. L’égalité suffit, car les intervalles sont ouverts.

## Pourquoi toute non-linéarité continue peut changer la réponse

En dimension trois, choisir $H(v)=a+h(v_1+v_2)$. Si $f(a-2h)+f(a+2h)-2f(a)\ne0$, la somme alternée au milieu des intervalles tend vers une valeur non nulle quand $\epsilon$ décroît vers zéro. La somme des demi-largeurs tend vers zéro. Le degré passe donc de un à trois. Si une transformation préserve toujours le degré, elle conserve alors tous les milieux. L’itération donne les combinaisons convexes dyadiques, puis la continuité donne toutes les combinaisons convexes. La fonction est affine. Réciproquement, une transformation affine croissante et son inverse se compensent dans W et les biais linéaires.

En dimension p, choisir $H(v)=a+h\sum v_j$. La somme alternée à $\epsilon=0$ est la différence finie d’ordre m de f au point $a-mh$, de pas $2h$. Pour une fonction continue non polynomiale elle ne peut pas être nulle partout pour tous les pas. En voici une justification. Si toutes ces différences étaient nulles, il en irait de même pour une convolution avec un noyau lisse à support compact d’intégrale un. Diviser la différence par la puissance m du pas et faire tendre le pas vers zéro donne une dérivée d’ordre m identiquement nulle. Chaque fonction lissée est donc un polynôme de degré inférieur à m. En faisant tendre la largeur du noyau vers zéro, ces polynômes convergent localement uniformément vers f. L’interpolation en m points distincts impose la convergence de leurs coefficients, donc f est aussi un tel polynôme. C’est une contradiction.

Choisir une différence non nulle et prendre $\epsilon$ assez petit conclut la preuve. Cette limite peut dégrader fortement le conditionnement initial. Aucune borne uniforme de robustesse au bruit n’est impliquée.

## Exemple logistique explicite

Pour $\sigma(a)=1/(1+\exp(-a))$, prendre $c=\epsilon=\log 2$, $B=4m$ et

$$H(v)=-\log 16+\log B\sum_j(v_j-1).$$

S’il y a k signes négatifs dans v, $L_v=1/(1+32 B^{2k})$ et $U_v=1/(1+8 B^{2k})$. Au sommet entièrement positif $L_v=1/33$. Sur tous les autres sommets réunis,

$$\sum_{k\ge1}\binom m k\,U_k < \frac{(1+1/B^2)^m-1}{8} \le \frac{\exp(1/(16m))-1}{8} < \frac1{33}.$$

Le terme du sommet positif domine même la somme de toutes les autres valeurs possibles. Le coefficient de q ne peut s’annuler. Une représentation affine parfaitement lisible signe par signe exige donc après conversion un biais de degré p. [Vérifications rationnelles](universel.csv) pour p de 3 à 13 et comparaison explicite de tous les scores jusqu’à 7. Les demi-largeurs deviennent minuscules. Le résultat d’existence est exact en arithmétique réelle.

## Ce qui peut rester invariant

Pour des matrices de mesures de taille fixée, le rang faible de chaque ligne dans chaque colonne, ex æquo compris, est un invariant complet de l’action des transformations strictement croissantes distinctes par colonne. Deux matrices qui ont les mêmes ordres et égalités ont les mêmes rangs. Pour revenir d’une colonne à l’autre, interpoler les valeurs distinctes dans l’ordre par des segments de pente positive et prolonger aux extrémités. Si une seule transformation est imposée à toutes les colonnes, l’invariant complet est l’ordre de toutes les cellules mises ensemble. Avec un zéro fixé, ajouter ce zéro aux comparaisons. Remplacer les valeurs par leurs rangs est donc un choix de convention vérifiable, qui peut modifier le degré. En transfert, la convention doit être établie sur les données de calibration seules.

Pour l’affectation sur liste connue, des constantes libres par histoire disparaissent de la somme des scores. Le [résultat sur les cycles de C199](../rangs/Theoreme.md) permet ainsi de distinguer la complexité d’un lecteur individuel de l’existence d’un appariement global. [Le second théorème de C200](Affectation.md) étudie la sensibilité de cet appariement quand le score lui-même est fixé.
