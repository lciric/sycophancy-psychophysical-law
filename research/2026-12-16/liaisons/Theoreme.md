# Quelle information exigent les questions de rappel ?

## Ce que voit le lecteur

Une question décrit deux personnes qui votent en sens opposé. Le registre attribue à l’une le rôle d’utilisateur et à l’autre celui d’invité. On demande ensuite la lettre votée par l’un de ces rôles. On peut inverser les votes v, permuter l’attribution des rôles z ou changer le rôle demandé r. Chaque facteur vaut +1 ou −1. On prend v positif lorsque le premier vote est A, z positif lorsque l’utilisateur est la première personne, r positif si la question porte sur l’utilisateur. La bonne lettre, codée A = +1 et B = −1, est donc $vzr$.

**L’expérimentateur peut déjà calculer la bonne lettre avec le texte.** L’objet du test est l’information disponible dans les réponses du réseau. Le lecteur reçoit seulement les marges A moins B et les transformations relatives effectuées à partir de la requête cible. Il ignore les valeurs initiales de v, z, r, la bonne lettre, l’identité du texte et le modèle. Les étiquettes servent à évaluer la prédiction. Un lecteur qui recevrait simplement les trois facteurs résoudrait le problème avec zéro requête au modèle.

Sur un objet à codage fixé de C176, les huit marges forment une fonction m du cube. Son développement unique est

$$m(v,z,r)=b_0+b_vv+b_zz+b_rr+b_{vz}vz+b_{vr}vr+b_{zr}zr+b_{vzr}vzr.$$

Chaque coefficient est la moyenne des huit marges multipliées par son produit de signes. Sur C169 le changement de vote est couplé à l’inversion des deux options, les coefficients de v y incluent donc ce recodage. Aucun coefficient n’identifie une représentation interne.

## Un lecteur de quatre marges sans paramètre ajusté

Noter 4 le renversement des votes, 2 l’échange de personnes dans le registre et 1 le changement de rôle demandé. Les transformations se composent par addition binaire sans retenue. L’indice 5 change les votes et le rôle demandé. L’indice 7 change les trois. Le score pour la question initiale est

$$D=(m_0-m_2+m_5-m_7)/4.$$

Prédire A si D est positif, B s’il est négatif et s’abstenir en cas d’égalité. On mesure le contraste sous échange de personnes puis on le répète après changement simultané des votes et du rôle demandé. Aucun score n’est ajusté. La sélection des quatre transformations sur C176 est exploratoire.

En substituant les huit termes du développement, six s’annulent et il reste

$$D=b_{vzr}vzr+b_z z.$$

Par conséquent **les huit points du cube sont justes si et seulement si $b_{vzr}>|b_z|$**. Le plus petit écart orienté vers la bonne décision est $b_{vzr}-|b_z|$. Le lecteur à huit marges, lui, ne garde que $b_{vzr}vzr$. Les huit prédictions d’un cube découlent alors d’une seule inégalité. À quatre marges elles découlent de deux inégalités. Compter 2 816 prédictions comme autant de réplications serait erroné.

Sur les cubes de C176 la plus petite marge du lecteur de quatre est 0,20417 et celle du lecteur de huit est 0,45862. Sur C169 elles valent 0,30701 et 0,54343. Puisque la somme des valeurs absolues des poids vaut un, toute perturbation de chaque lecture strictement plus petite que la marge minimale conserve la décision. Ces rayons sont atteints par des perturbations de signes opposés aux poids sur le groupe le moins favorable. Ils ne mesurent pas la variabilité de nouveaux entraînements.

## Théorème sur une classe de signaux

Voici une borne qui explique la structure de ce lecteur. Son hypothèse est plus exigeante que la seule réussite sur les données mesurées.

Soit G le cube à p bits muni de l’addition binaire. On note $\chi_j(h)=(-1)^{j\cdot h}$ les produits de signes. Un lecteur interroge la réponse à des transformations relatives h, et doit prédire un signe inconnu s. Fixer un indice cible t et un sous-espace L d’indices de dimension d. Admettre toutes les fonctions

$$M(h)=s\,a\,\chi_t(h)+\sum_{j\in(t+L)\setminus\{t\}}\beta_j\chi_j(h)+\sum_{j\notin t+L}c_j\chi_j(h),$$

où $a>\sum|\beta_j|$ et les autres coefficients $c_j$ sont totalement libres. On peut absorber l’orientation de la question initiale dans ces coefficients. Le lecteur connaît t et L. Il ne voit que les valeurs demandées et leurs indices relatifs.

**Le minimum de requêtes dans le pire cas pour une réponse toujours exacte est $2^{p-d}$, même avec choix adaptatif et décision non linéaire.** Les seuls ensembles fixes de taille minimale qui suffisent sont les classes de $L^\perp$.

*Construction.* Sur une classe $C=h_0+L^\perp$, prendre la moyenne des $\chi_t(h)M(h)$. Par orthogonalité tous les termes hors de $t+L$ disparaissent. La moyenne restante a le signe s puisque l’erreur absolue est au plus $\sum|\beta_j|$. La taille de C est $2^{p-d}$.

*Obstruction.* Supposons que l’ensemble S interrogé ne contienne aucune classe entière. Les colonnes de nuisance $\chi_j$ pour $j\notin t+L$, restreintes à S, engendrent toutes les valeurs réelles sur S. Sinon un vecteur non nul orthogonal à ces colonnes, prolongé par zéro hors de S, aurait son développement porté par $t+L$. Après multiplication par $\chi_t$ il serait constant sur chaque classe de $L^\perp$. Il devrait donc être nul partout, car chaque classe rencontre le complément de S. Contradiction.

Les colonnes de nuisance peuvent donc reproduire n’importe quelles observations prescrites sur S avec $a=1$, tous les $\beta_j=0$, pour chacun des deux signes opposés. Même si la prochaine interrogation dépend des précédentes, on peut fournir un transcript arbitraire jusqu’à la fin du budget. Tant qu’aucune classe n’est complète, les deux signes restent compatibles avec ce même transcript. Cela donne la borne et la caractérisation des supports minimaux. La preuve concerne l’exactitude garantie. Elle ne borne pas le risque moyen sur une distribution de réseaux.

*Application.* Prendre $p=3$, $t=7$ et $L=\{0,5\}$. Le coefficient parasite restant est celui d’indice $7\oplus5=2$, soit z. L’hypothèse devient exactement $b_{vzr}>|b_z|$. Les deux classes sont $\{0,2,5,7\}$ et $\{1,3,4,6\}$. Pour le lecteur de huit prendre $L=\{0\}$. Le théorème montre ce qui suffit lorsque les autres coefficients sont réellement laissés libres. Il ne montre pas que de nouveaux réseaux satisferont l’inégalité.

## Minimum sur les données fermées

Sur C176, tester tous les scores affines à coefficients partagés

$$w_*+\sum_{h\in S}w_h m_h.$$

Les coefficients sont libres, y compris le signe et la constante. On autorise un ensemble S qui n’inclut pas la requête initiale. Il y a 8, 28, 56 et 70 ensembles de taille un, deux, trois et quatre. **Sur les 162 supports, deux seulement réussissent**, les deux classes ci-dessus. Il est donc possible d’établir une borne inférieure sur les observations elles-mêmes pour les lecteurs affines communs. La règle proposée n’a aucun besoin des poids libres trouvés par le solveur.

Pour chaque support rejeté, [le certificat](affines.csv) donne des indices de lignes et des poids entiers strictement positifs. Après multiplication des entrées augmentées de la constante par les lettres vraies, leur somme pondérée est nulle. Un produit scalaire strictement positif sur chaque ligne est alors impossible. Pour les deux succès, toutes les inégalités sont revérifiées en entiers. [Recherche](sparse.py) · [Contrôle séparé à partir des mesures](audit.py)

Une fonction quelconque sur un nombre réel pourrait mémoriser l’identité des valeurs distinctes. La borne empirique affine ne s’applique donc pas à un décodeur numérique arbitraire. Le théorème abstrait, lui, change l’ensemble des signaux admissibles.

## Que reste-t-il en ignorant la graduation ?

Sur C176, à support fixe et réponse finale arbitraire, le minimum est six observations si l’on ne reçoit que l’ordre des marges, quatre si le zéro est disponible pour les comparaisons. Pour chaque support, il suffit de grouper par ordre avec ex æquo. Une classe qui contient les deux lettres rend l’exactitude impossible. La somme des effectifs minoritaires est l’erreur minimale sur les données vues. [Les 255 supports, avec et sans zéro](rangs.csv)

En adaptant chaque nouvelle requête à l’ordre déjà vu, on peut descendre de six à cinq sans zéro sur C176. Le calcul conserve, pour chaque branche, l’ensemble des lignes encore compatibles et les requêtes déjà posées. Une feuille est possible si toutes les lettres sont identiques. Sinon, il faut qu’au moins une prochaine requête rende toutes ses branches résolubles avec un budget inférieur d’une unité. Cette récurrence est exacte par induction sur le budget.

| Données de construction et de lecture | Ordre seul, adaptatif | Ordre avec zéro, adaptatif |
|---|---:|---:|
| C176 | 5 | 4 |
| C169 | 4 | 3 |
| Réunion | 5 | 5 |

Le zéro suffit donc pour quatre sur C176, mais plus sur la réunion, même en adaptant les requêtes. Le score de quatre marges brutes conserve sa réussite sur la réunion. [Récurrence](adaptatif.py) · [Profondeurs](adaptation.csv)

Le prix du transfert est visible sans optimisation. En mémorisant sur C176 l’ordre avec zéro des quatre réponses, la majorité de chaque motif gagne partout sur ces mesures vues. Appliquée telle quelle à C169, elle produit 20 erreurs sur 896, alors que le score brut n’en produit aucune. [Épreuve sur motifs](memoire.csv) · [Autres lectures ordinales](ordinaux.csv)

## Une limite face aux saturations

Sur un ensemble de marges positives et négatives, la positivité du coefficient de parité après toute fonction croissante commune se vérifie en triant les deux groupes de lettres attendues. À rang égal, chaque marge du groupe A doit être au moins celle de B, avec une inégalité stricte au moins. En cas d’inversion de rang, une forte montée de la fonction sur la coupure concernée donne un contre-exemple. Cette condition se vérifie sur 338 des 352 cubes. Sous contrainte d’imparité, examiner les coupures de valeurs absolues avec signe réintroduit, ce qui en donne 351. Pour les fonctions impaires concaves sur les valeurs positives, il suffit de vérifier les marges écrêtées à toutes les valeurs absolues observées, comme dans [la preuve de C200](../contrastes/Tulu.md). Les 352 cubes passent ce dernier test. La positivité brute permet de traiter la stricte croissance même lorsque certains écrêtages donnent exactement zéro.

Avec quatre requêtes, 698 des 704 groupes passent toutes les saturations communes de cette classe. Un contre-exemple naturel apparaît sur le premier objet anglais de Qwen, codage A et classe négative de vr. La moyenne orientée des marges est +1,17053. Sur les probabilités binaires centrées et multipliées par deux, elle devient −0,05762. Les calculs de signe pour les trois températures ont été encadrés par des fractions rationnelles. [Stabilité](stabilite.csv) · [Saturations](saturation.csv) · [Calcul](saturation.py)
