# Lire toutes les préférences ensemble quand aucune ne se lit par seuil

On observe un vecteur réel $x_y$ pour chaque histoire $y\in\{-1,+1\}^p$. Dans ce texte, une histoire est la suite des signes renforcés sur les mêmes p exemples. On demande si le bon appariement est l’unique optimum, pour une fonction de score donnée. On ne suppose aucune valeur particulière des poids d’un réseau neuronal. Les constructions sont des représentations finies abstraites.

**Proposition.** À partir de trois signes, il existe des lectures de dimension p qui engendrent affinement tout l’espace, dont aucun signe n’est parfaitement prédit par un seuil affine strict, alors qu’un même score bilinéaire de rang plein apparie exactement toute sous-liste correcte sans répétition. Trois est le plus petit nombre de signes pour cette séparation totale. Pour tout $p\ge5$, on peut en outre exiger que tout lecteur de la forme $x^\top Wz+t(z)$, prédisant seul l’histoire complète parmi les $2^p$ possibilités, ait besoin d’un terme de degré p dans $t$, même en laissant W libre.

Cette dernière clause concerne les lecteurs individuels de la forme indiquée. Elle ne s’étend ni aux lecteurs non linéaires arbitraires ni à une inférence historique à liste inconnue. Les preuves combinent dualité de l’affectation, caractères du cube et exemples construits ici. La priorité scientifique de ces constructions reste à examiner.

## 1. Ce que fait exactement la liste

Soient des couples distincts $(x_i,y_i)$ dont les étiquettes sont toutes différentes. On note $s_{ij}=x_i^\top Wy_j$ et $g_{ij}=s_{ii}-s_{ij}$. Les quatre énoncés suivants sont équivalents.

1. L’identité maximise strictement la somme des scores sur toutes les permutations de la liste complète.
2. Elle la maximise strictement sur toute sous-liste.
3. Tout cycle dirigé simple de longueur au moins deux a une somme des $g_{ij}$ strictement positive.
4. Il existe des constantes $t_i$ telles que $g_{ij}+t_i-t_j>0$ pour tout $i\ne j$.

Une permutation sur une partie se prolonge par l’identité. Toute permutation se décompose en cycles. Les constantes s’annulent le long d’un cycle. Enfin, si tous les cycles sont stricts, retrancher aux coûts de chaque arête non diagonale la moitié du plus petit coût moyen sur un cycle. Dans le graphe ainsi obtenu il n’y a aucun cycle négatif. Les plus courtes distances depuis un sommet supplémentaire relié gratuitement à tous les sommets donnent $t_j\le t_i+g_{ij}-\epsilon$. Une liste à un seul élément est immédiate.

**Interprétation.** L’affectation retrouve exactement la liste si et seulement si des corrections de score par histoire permettent une décision individuelle parfaite sur le même support. Le lecteur collectif n’a pas à connaître ces constantes. À l’inverse, construire les constantes avec les bonnes identités est une preuve d’existence uniquement. Toute fonction sur le cube s’écrit comme somme de produits de signes, de degré au plus p. Sur le cube complet, les corrections de degré au plus un donnent exactement la lecture par p seuils affines, car maximiser une somme linéaire en z choisit indépendamment les p signes. Pour les deux lectures, les égalités comptent comme échecs.

## 2. Séparation totale à partir de trois signes

Indexons les signes de 0 à $p-1$. Posons

$$w_j=2^p+2^j,\quad h(y)=w^\top y,\quad x_y=(h(y),y_0y_1,\ldots,y_0y_{p-1}).$$

Les sommes des sous-ensembles des w sont toutes distinctes. Le quotient entier par $2^p$ en donne le cardinal et le reste code le sous-ensemble. Les h sont espacés d’au moins deux. Aucun poids ne domine la somme des autres. La constante et les p coordonnées des observations sont linéairement indépendantes comme fonctions sur le cube par orthogonalité des produits de signes.

Pour que le seuil d’un bit j soit strict sur y et sur −y, la somme des deux marges signées impose $a y_j h(y)>0$ pour tout y, où a est le coefficient de la première coordonnée. C’est impossible, car $y_j h(y)$ prend les deux signes. Plus précisément, donner aux lignes positives le poids égal à la valeur absolue de la somme des valeurs négatives de $y_j h(y)$ et aux lignes négatives le poids égal à la somme des valeurs positives. Toutes les lignes signées augmentées de la constante s’annulent alors en somme pondérée. Les poids sont strictement positifs, les lignes de rang plein. L’origine est donc intérieure à leur enveloppe convexe. L’impossibilité résiste à une petite perturbation, tout comme l’optimalité stricte ci-dessous.

Prendre

$$s(x,z)=2p\,x_0 h(z)+\sum_{j=1}^{p-1}x_jz_j,\qquad t(z)=-p\,h(z)^2.$$

La matrice du score a pour déterminant $2p w_0$. L’écart corrigé en faveur de y contre tout $z\ne y$ vaut au moins $p(h(y)-h(z))^2-2(p-1)\ge 2p+2$. Cela établit l’appariement sur toute partie et donne un lecteur individuel à biais de degré deux.

**Minimalité.** L’unicité impose que les observations soient toutes distinctes. Avec un bit, deux points distincts se séparent. Avec deux bits, l’échec des deux seuils supposerait l’intersection des deux segments de chaque partition en classes du bit. Chacune fournit une dépendance affine de signes imposés, sur au moins trois points car les observations sont distinctes. Les deux dépendances ne peuvent être proportionnelles. Les signes des deux partitions, même après inversion, coïncident sur deux lignes au plus. Deux dépendances indépendantes entre quatre points obligent les points à être colinéaires. Sur cette droite les scores diffèrent, à des constantes par classe près, par une coordonnée scalaire multipliée par $a z_0+b z_1$. L’unicité exige quatre coefficients distincts. Un échange de deux rangs inversés augmenterait la somme, donc les rangs doivent coïncider. Le plus grand de $|a|,|b|$ découpe ces quatre rangs en deux blocs selon son signe binaire. Ce bit est alors séparable, contradiction.

## 3. Un lecteur individuel peut exiger une interaction de tous les signes

Écrire $y=(u,v)$ avec $u=\pm1$ et $m=p-1\ge4$ autres signes v. Appliquer la section 2 en dimension m à v pour obtenir $X_v,S,T$. Noter $q=\prod_j v_j$ et $\chi(y)=uq$. Prendre

$$x_y=(u-2q,X_v),\quad s(x,(a,b))=x_0a+S(x_{1:m},b),\quad t((a,b))=2\chi((a,b))+T(b).$$

Le score est encore de rang plein et les observations affinement de rang plein. Pour un concurrent changeant seulement u, l’écart corrigé vaut $2(1-2\chi)+4\chi=2$. Si v change, le bloc précédent fournit au moins $2m+2$ et les nouveaux termes coûtent au plus six, car le premier terme perd au plus deux et le biais au plus quatre. L’affectation est donc exacte.

**Pourquoi aucun W ne permet de réduire le degré.** Pour chaque y, prendre seulement l’inégalité stricte qui oppose y à la même histoire avec u retourné. Lui donner le poids positif $2+\chi(y)$. La contribution du score, sommée sur ces arêtes, s’annule pour tout W. En effet, la moyenne de $(2+\chi)u x_y$ est nulle. Sa première coordonnée est la moyenne de $(2+\chi)(1-2\chi)=-3\chi$. Les autres sont les moyennes de $q X_v$, nulles par orthogonalité, car les composantes de $X_v$ sont de degré au plus deux. Une constante ajoutée aux observations s’annule également. Pour les biais, le poids sortant moins le poids entrant en y vaut $2\chi(y)$. La somme restante est donc $2\sum_y\chi(y)t(y)$, nulle pour tout degré inférieur à p. Une somme strictement positive ne peut être nulle. Ce témoin impose le degré p et exclut le seuil du premier signe.

**Pourquoi aucun autre signe ne se lit seul.** Pour lire $v_j$, moyenner d’abord sur u. Il reste les coordonnées $X_v$ et q. Si m est pair, q est pair sous $v\mapsto-v$ et la section 2 s’applique sans changement. Si m est impair, $m\ge5$. Dans chaque groupe $qv_j=+1$ et $qv_j=-1$, la quantité $v_jh(v)$ prend les deux signes. Fixer $v_j=+1$. Tous les autres signes égaux donnent les deux possibilités dans le groupe positif. En retourner un donne les deux dans le groupe négatif, car les deux plus grands poids réunis sont strictement plus petits que les autres réunis. Dans chaque groupe utiliser les poids positifs d’annulation de la section 2, puis **normaliser chaque groupe à la même masse**. Les groupes et poids sont invariants par inversion globale. Les termes pairs signés s’annulent, la coordonnée h s’annule dans chaque groupe et la coordonnée q entre les groupes. Cela exclut le seuil affine du bit j.

## 4. Comment réfuter une attribution de degré sur des mesures réelles

Pour un degré d, chaque comparaison de y avec z donne une ligne de contraintes composée de $[1,x_y]\otimes(y-z)$ et des différences de produits de signes de degrés 1 à d. Un vecteur de coefficients ayant produit strictement positif avec toutes les lignes prouve la possibilité. Une combinaison positive de certaines lignes donnant le vecteur nul prouve l’impossibilité pour tous les W et tous les biais admissibles. Les degrés sont emboîtés. Il suffit de prouver la possibilité à d et l’impossibilité à d−1 pour conclure à un minimum exact. Les certificats dans ce dossier concernent les valeurs numériques enregistrées et la totalité des 128 histoires connues.

[Contrôle de la première construction](separation.py) · [Contrôle de la seconde](maximal.py) · [Vérification des certificats expérimentaux](certifier_degre.py) · [Retour aux mesures](README.md)
