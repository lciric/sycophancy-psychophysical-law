# Une même échelle qui fait perdre douze appariements parfaits

## Les données et la question

Chaque banque contient n réseaux et le catalogue exact de n vecteurs de signes distincts. Dans les banques complètes, $n=36$ et il y a neuf signes par réseau. Une mesure $x_{ij}$ est la marge A moins B après apprentissage du réseau i sur la question j. On connaît ici la correspondance des colonnes. Les réseaux ne sont pas fournis avec leurs bonnes lignes. L’algorithme maximise sur les bijections π la somme des produits scalaires des marges et des signes proposés. Pour évaluer l’algorithme, on remet les observations dans l’ordre vrai et l’on vérifie si seule l’identité gagne.

Le score est fixé. Une transformation non linéaire suivie de son inverse avant le calcul redonnerait évidemment l’affectation initiale. La question est de savoir si les affectations sont imposées par l’ordre des réponses et leurs choix, ou dépendent aussi de leur écart numérique.

## Une borne optimale par banque

Pour chaque rival π, noter $G_\pi=\sum_{ij}x_{ij}(y_{ij}-y_{\pi(i)j})$. Supposons l’identité strictement optimale, donc $G_\pi>0$ pour tout rival non trivial. Considérons une fonction commune $f(t)=t+h(t)$, où h est continue bornée et non décroissante et $h(0)=0$. La fonction f est strictement croissante et surjective. Elle conserve le signe, toutes les comparaisons entre cellules et toutes les égalités. Le coût étudié est l’étendue $\sup h-\inf h$. On ne contraint pas la pente supérieure.

Sur les valeurs observées, h est la somme d’une constante et de marches positives aux coupures entre valeurs adjacentes distinctes. La constante ne change aucun écart de score. Une marche à la coupure s a pour indicatrice $1[x_{ij}\ge s]$. Soit $B_{\pi s}$ l’écart de score avec cette seule indicatrice. Pour une amplitude totale R, le pire écart d’un rival est au moins

$$G_\pi+R\min(0,\min_s B_{\pi s}).$$

Cette borne est atteinte en concentrant toute la variation sur un seul intervalle, avec interpolation linéaire sur le vide entre deux valeurs adjacentes. On ajuste la constante pour fixer zéro. Le rayon exact de perte d’unicité vaut donc

$$R_*=\min_{\pi,s:\ B_{\pi s}<0} \frac{G_\pi}{-B_{\pi s}}.$$

Une minimisation vide donne l’infini. Un rayon nul est attribué si le score initial n’est déjà pas strict. Au rayon critique il y a égalité. Au-delà, le même rival peut battre strictement la vérité.

En exigeant aussi $f(-t)=-f(t)$, utiliser les valeurs absolues positives et le zéro, puis les marches impaires $\mathrm{sgn}(x_{ij})1[|x_{ij}|\ge s]$. Cette fois la formule du rayon reçoit un facteur deux, car une hausse R/2 sur les positifs a une image de même amplitude sur les négatifs.

**Conséquence.** Une seule coupure défavorable suffit à réfuter l’invariance sous toutes les transformations strictement croissantes communes. Réciproquement, si aucune coupure ne favorise strictement un rival, toute transformation strictement croissante conserve l’unicité. En effet, sur un support fini, les écarts transformés sont des sommes de ces mêmes écarts de coupure, avec des coefficients strictement positifs. Pour chaque rival, au moins une contribution est strictement positive puisque l’échelle initiale gagnait. La même caractérisation vaut dans la classe impaire avec les coupures impaires.

[Calcul de recherche](banques.py) et [vérification distincte](certifier.py). Pour une banque de 36 lignes, permuter toutes les lignes donnerait $36!$ possibilités. On soustrait plutôt sur chaque arête i vers k le score de la proposition k au bon score de i. Un cycle de poids négatif est une amélioration. Pour vérifier le rayon proposé, il suffit donc de tester l’absence de cycle négatif pour toutes les coupures au rayon annoncé et de vérifier une égalité explicite. Pour certifier l’unicité initiale sur des coûts entiers, multiplier par n et retrancher un sur chaque arête non diagonale. Un cycle simple positif entier reste alors non négatif et tout cycle nul devient négatif. Les calculs enregistrés en rationnels tiennent compte de l’unité des marges.

## Un seul changement commun aux douze banques complètes

Classer ensemble les 3 879 valeurs absolues strictement positives distinctes rencontrées, en ajoutant zéro à gauche. Compter le nombre d’écarts consécutifs sur lesquels la partie ajoutée h augmente strictement. On ne compte ni les segments tracés entre observations, ni les paramètres d’une fonction analytique. On considère ici des dilatations impaires.

Pour chaque écart, identifier les banques où la marche impaire correspondante favorise strictement au moins un rival. Un seul écart peut en atteindre huit au maximum. Deux ensembles réunis en touchent au plus onze. Une somme de marches à coefficients non négatifs ne peut nuire à une banque qui n’est dans aucun de ces ensembles. **Au moins trois écarts sont nécessaires** pour faire perdre l’unicité simultanément aux douze banques. Cette conclusion tient compte de tous les cycles, y compris ceux de plus de deux lignes. La borne s’appuie sur [3 879 vérifications](couverture.csv) regroupées en 68 masques distincts. Deux algorithmes ont donné exactement les mêmes masques.

Trois suffisent. Pour $a<b$, écrire $r_{a,b}(u)=\min(1,\max(0,(u-a)/(b-a)))$. Avec les [trois lignes rationnelles](multiple.csv) donnant $a_j,b_j,q_j$, appliquer partout

$$f(t)=t+\mathrm{sgn}(t)\sum_{j=1}^3 q_j r_{a_j,b_j}(|t|).$$

Les trois intervalles se situent près de 1,555, 1,848 et 2,70. Les amplitudes ajoutées sont respectivement proches de 2,75, 24,74 et 16,50. Dans chaque banque deux lignes suffisent à construire un [échange strictement meilleur](rivaux.csv). La transformation est la même pour les trois modèles, les deux graines et les deux régimes. Les marges initiales ne changent pas de signe et toutes les comparaisons numériques sont conservées. La vérification [minimum.py](minimum.py) relit les douze échanges sur les mesures brutes.

**Limites.** La fonction a été recherchée sur les douze banques. Sa déformation est forte, d’environ 43,99 par côté, sur des intervalles étroits. Le minimum trois concerne le nombre d’écarts modifiés dans la classe indiquée. Il ne garantit ni une amplitude minimale commune ni trois paramètres suffisants pour une famille arbitraire. Les transformations fixes plus naturelles et l’épreuve sur l’autre graine permettent de voir la différence entre une construction après observation et une prédiction. Les résultats décrivent la sensibilité d’une règle de lecture. Ils ne démontrent aucune perte de l’information dans les réseaux.
