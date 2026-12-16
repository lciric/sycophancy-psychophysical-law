# Le prix de la cohérence quand l’on regroupe les autres sources

## Définition de la quantité comparée

On a n interventions binaires. Une réponse réelle $v(S)$ est définie pour toute partie S des interventions actives. Les autres sont au niveau bas, et tout ce qui est maintenu constant demeure implicite. On peut prendre une erreur, une marge ou une moyenne sur les mêmes questions. Pour comparer i et j, fixer une partition globale, isoler i et j chacun dans un singleton et conserver les autres blocs après en avoir retiré i et j. Supprimer les blocs vides. Les ensembles de blocs restants sont notés B et $m=|B|$.

Dans ce jeu réduit, la contribution d’un joueur est sa variation marginale moyenne quand les joueurs arrivent dans un ordre uniforme, autrement dit sa valeur de Shapley. On utilise cette définition classique sans en déduire une histoire chronologique réelle. La différence de contributions vaut

$$D_{ij}=\sum_{T\subset B}\frac{v(\bigcup T+i)-v(\bigcup T+j)}{(m+1){m\choose |T|}}.$$

Ici $+i$ indique l’adjonction d’un singleton. La somme couvre aussi le sous-ensemble complet. Pour le voir, regrouper les permutations par les blocs qui précèdent i et selon que j précède i ou non. Les coefficients des termes ne contenant aucun ou contenant les deux s’annulent par soustraction. Pour t blocs déjà présents, le coefficient de la première valeur restante est

$$\frac{t!(m+1-t)!+(t+1)!(m-t)!}{(m+2)!}=\frac{1}{(m+1){m\choose t}}.$$

Pour trois interventions P, M, I on retrouve exactement la demi-somme des deux échanges selon l’absence ou la présence de I. Les évaluations du jeu complet et du jeu vide s’annulent. Les deux effets individuels peuvent dépendre de ces valeurs.

## Quand un classement global existe-t-il toujours ?

**Théorème.** Soit $n\ge4$. Si la partition des n interventions est constituée d’un seul bloc ou de n singletons, les écarts ci-dessus sont les différences de scores globaux. Pour toute autre partition, il existe une table strictement croissante pour l’inclusion qui donne un cycle strict $D_{ij}>0$, $D_{jk}>0$, $D_{ki}>0$. La table peut être ramenée dans $[0,1]$.

Pour les singletons, les scores globaux sont les contributions au jeu original. Pour un seul bloc, ils valent $[v(\{i\})-v(N\setminus\{i\})]/2$. Dans ces deux cas la somme autour de tout cycle est nulle.

Pour une partition intermédiaire, choisir un bloc A d’au moins deux éléments. S’il en a au moins trois, prendre i et j dans A, k ailleurs et $S=A\setminus\{j\}$. Si A a deux éléments j et h, prendre i et k distincts à l’extérieur et $S=\{i,h\}$. Le terme $v(S)$ contribue positivement à la comparaison de i avec j. Il n’apparaît ni dans celle de j avec k puisque les deux sont absents, ni dans celle de k avec i puisque les autres membres du bloc de j sont inséparables de j dans cette comparaison.

Partir d’une table nulle et fixer $v(\{k\})=1$, $v(\{j\})=2$ et $v(S)=3m_{ij}$, où $m_{ij}$ compte les blocs restants de la comparaison. Les trois écarts valent respectivement $1/(1+m_{ij})$, $1/(1+m_{jk})$ et $1/(1+m_{ki})$. Ajouter $(3m_{ij}+1)|U|$ à la réponse de toute partie U. Cela rend la table strictement croissante et laisse tous les échanges inchangés. Une division par le maximum suffit pour normaliser. [Construction sur les 1 139 partitions intermédiaires de 4 à 7 facteurs](universel.py) · [Exemples](universel.csv)

## Peut-on réparer le problème en changeant les poids ?

**Caractérisation.** Considérer pour chaque paire non ordonnée une distribution de probabilité fixée à l’avance sur les contextes autorisés par les blocs résiduels. La même distribution s’applique aux deux directions et aux deux termes de l’échange. Les règles ne connaissent pas la table au moment de choisir leurs poids. Pour garantir l’absence de tout triangle strict sur toute table, il faut et il suffit que les poids soient les mêmes pour chaque contexte de même taille, toutes paires confondues, en comptant comme nul le poids d’un contexte interdit.

**Preuve.** L’absence de triangles stricts pour toute table impose la somme nulle sur tout triangle pour toute table. Sinon, orienter le triangle pour que la somme soit positive. Ajouter une fonction modulaire $v(U)\mapsto v(U)+\sum_{a\in U}c_a$. Les écarts changent de $c_i-c_j$ car les distributions sont normalisées. On peut donc rendre les trois écarts égaux à leur moyenne positive. Une composante linéaire en la taille de l’ensemble et une normalisation ramènent au cas monotone borné.

Une somme nulle sur les triangles donne des potentiels par différence avec un sommet de référence. Appliquer ce fait à la table indicatrice d’une seule coalition non vide et non totale U. Toutes les paires internes à U ou à son complément ont un écart nul. Les poids des arêtes sortant de U doivent donc être égaux à une même constante. Deux coalitions de même taille qui s’obtiennent l’une de l’autre en échangeant i et j ont la même constante, puisque le poids du contexte restant est le même dans les deux sens. Toutes les coalitions de cette taille se relient par de tels échanges. Réciproquement, avec des poids qui ne dépendent que de la taille, la table indicatrice donne des scores constants sur chaque côté de la coupure. Conclure par linéarité.

Dès qu’un bloc a au moins deux éléments, on peut choisir une comparaison laissant deux éléments liés. Pour chaque taille de contexte de 1 à $n-3$, il existe alors un contexte interdit contenant le premier sans le second. **Il ne reste que les deux extrémités.** Toute règle universellement cohérente de cette classe a donc les scores globaux

$$s_i=\alpha v(\{i\})-(1-\alpha)v(N\setminus\{i\}),\quad 0\le\alpha\le1.$$

Si l’on impose en plus les mêmes poids en échangeant présence et absence de toutes les autres interventions, $\alpha=1/2$. L’information des coalitions intermédiaires ne peut entrer dans cette classe sous la contrainte de cohérence universelle. D’autres options sont possibles en changeant la classe, par exemple la projection simultanée de tous les écarts, ou en fixant d’emblée les mêmes joueurs dans chaque comparaison. Une somme non nulle n’est pas à elle seule une inversion de rang sur une table donnée.

## Un contre-exemple binaire minimal

Avec trois interventions, la seule autre source ne peut être fragmentée. Avec quatre, chaque comparaison utilise les deux extrémités seules ou la règle complète. Soient a et b les deux échanges extrêmes, h et k ceux des deux contextes intermédiaires. Les signes comparés sont ceux de $a+b$ et $2(a+b)+h+k$. Pour des réponses binaires, ils ne peuvent être strictement opposés. Tout cycle strict obligerait alors tous les écarts de la règle complète à être nuls sur ce cycle, puisqu’ils sont de même sens faible et se somment à zéro. Les comparaisons strictes seraient donc toutes celles des extrémités, qui ne peuvent boucler.

Cinq interventions suffisent, même avec une table binaire croissante. Les blocs sont {2}, {1,3} et {0,4}. La réponse vaut un si et seulement si l’ensemble actif contient au moins un des triplets **023, 123, 014, 034, 134**. Les trois écarts 0 contre 1, 1 contre 2 et 2 contre 0 valent $1/12$, $1/6$ et $1/6$. La table et les contributions sont contrôlées directement en fractions dans [coherence.py](coherence.py) à partir de [petits.csv](petits.csv). La recherche initiale par optimisation entière est conservée dans [petits.py](petits.py).

## Prix exact en erreur sur les écarts

Sur $0\le v\le1$, la plus grande différence possible entre deux moyennes d’échanges pour une paire est la somme des valeurs absolues des différences entre les distributions de contextes. Les deux coalitions de chaque échange sont distinctes et ne se recouvrent jamais avec celles d’un autre contexte de cette paire. On peut donc choisir leur écart égal au signe du coefficient.

Si m est le nombre maximal de blocs résiduels d’une partition intermédiaire, l’erreur maximale, minimisée sur les règles cohérentes précédentes par rapport à la moyenne par blocs, est

$$2-\frac{4}{m+1}.$$

En effet la masse commune des deux distributions ne peut dépasser $2/(m+1)$ pour la paire ayant m blocs. La distribution symétrique aux extrémités atteint la borne et n’est pas pire pour les autres paires. Pour les règles asymétriques, tout $\alpha$ de $1/(m+1)$ à $1-1/(m+1)$ convient également. [Coûts des 877 partitions](prix.csv)

Si les écarts D sont déjà observés, le plus petit rayon uniforme autour de véritables différences de scores est le maximum, sur les cycles orientés, de la somme des écarts divisée par leur longueur. La nécessité suit par sommation. Pour la suffisance, soustraire ce rayon à chaque arête. Aucun cycle positif ne reste. Le poids maximal d’un chemin issu de chaque sommet, chemin vide permis, donne les scores car les contraintes $s_i\ge D_{ij}-\rho+s_j$ sont alors vérifiées. Les arêtes inverses donnent l’autre inégalité. [Cycles et potentiels vérifiables](distance.csv) · [Calcul](distance.py)

## Budget commun de sept facteurs

Pour estimer simultanément les 21 différences du jeu complet, on peut interroger des coalitions arbitraires. Critère, pire erreur absolue sur les 21 écarts et toutes les tables à valeurs dans $[0,1]$. Plans déterministes, éventuellement adaptatifs, sans obligation de normaliser les poids observés. Chaque coalition mesurée est utilisable par toutes les comparaisons.

Pour une paire, le rayon est la moitié de la somme des valeurs absolues des coefficients omis. Les deux extrêmes sont réalisables en complétant les valeurs manquantes selon le signe des coefficients. Le centre remplace toute inconnue par un demi et donne donc des différences cohérentes. Sur chaque chemin adaptatif, les mêmes observations laissent les deux complétions possibles.

Une coalition de taille k entre 1 et 6 couvre en tout $7/{7\choose k}$ de poids absolu sur les 21 paires, car elle en sépare $k(7-k)$ et chacune a le poids d’un contexte de taille $k-1$. Le poids maximal un est atteint aux deux extrémités, singleton et complément de singleton. Une paire a initialement deux unités de masse absolue. Quatorze lectures ne peuvent en conserver plus de $14/21$ sur la paire la moins couverte. Les 14 extrémités atteignent la borne pour chaque paire. Le rayon optimal est donc **2/3**, avec exactement le tiers de l’écart normalisé des deux extrémités. Si l’on exige de garder le poids total un, la meilleure règle universellement cohérente sur ce support a une erreur maximale de **4/3** face à la cible complète.

Sept lectures de singletons garantissent le rayon **5/6**, optimal par le même argument. Huit lectures n’améliorent pas cette garantie. Avec six extrémités ou moins, la couverture totale est au plus $6+2/3$. Avec huit extrémités, les couvertures sont multiples de $1/6$ et la moyenne est inférieure à $3/6$. Avec sept et un autre point, si une paire a moins de $2/6$ de masse avant l’ajout, ce point ne donne pas plus de $1/30$. Sinon toutes ont $2/6$ et l’ajout ne sert qu’aux paires séparées par cette coalition, au plus douze. [Contrôles numériques](cout.csv)

Ces budgets concernent des états distincts et le pire cas d’une table sans hypothèse structurelle. Ils ne constituent pas une estimation du temps d’entraînement industriel. Le résultat de cycle porte sur un changement des joueurs entre les comparaisons. Sur un jeu fixé une fois pour toutes, les valeurs individuelles ont toujours un classement cohérent.