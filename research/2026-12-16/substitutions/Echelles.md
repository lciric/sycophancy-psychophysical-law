# Quelles interactions entre les deux groupes de poids peut-on effacer ?

Pour un texte i, la différence de différences est $A_i+B_i-L_i-H_i$. Une attribution additive sur une échelle transformée exige

$$f_A(A_i)+f_B(B_i)=f_L(L_i)+f_H(H_i)$$

avec des fonctions strictement croissantes fixant zéro. Chaque fonction est commune à tous les textes du réseau considéré. Les deux transitions comportent au total sept réseaux distincts. Dans le calcul conjoint, la version DPO commune utilise les 224 marges du passage large. Les deux calculs séparés emploient chacun leur propre passage DPO. Les légers changements numériques justifient de distinguer les trois problèmes.

## Deux réfutations ratées et une réussie

La prévision forte du plan échoue. Pour les deux transitions, aucune des 24 976 paires de requêtes ne classe les deux textes dans un ordre aux deux extrémités et en ordre inverse dans les deux hybrides. Aucun quadruplet de signes face à zéro ne présente cette obstruction non plus. Les égalités introduites en réduisant les marges à deux lettres ne valent pas des égalités des scores latents. [Ordres](ordre.csv) · [Seuil seul](seuil.csv)

En revanche, si les quatre réseaux utilisent **la même** échelle croissante, l’additivité exige que les deux effets du groupe supérieur aient le même signe. Une inversion stricte observée sur un seul texte suffit. Voici les changements de la marge A moins B quand on remplace le groupe supérieur sur les deux fonds de poids inférieurs.

| Transition | Texte | Voix | Sur fond initial | Sur fond remplacé |
|---|---:|---|---:|---:|
| Supervisé → DPO | 135 | Demandeur | +0,07687 | −0,08712 |
| DPO → final | 138 | Surlignage | −0,02793 | +0,05280 |

Les deux signes survivent si chaque marge est perturbée de moins de 0,0139. Ce constat est local au texte et ne localise aucune préférence d’entraînement. [Marges en unités de 2⁻³⁰](marges.csv)

## Prix minimal d’une échelle par réseau

Considérer les pentes sécantes entre niveaux successifs mesurés, zéro inclus. Noter K le rapport global entre la plus grande et la plus petite pente, toutes fonctions confondues. Le rapport pénalise aussi un changement de gain entre réseaux. Normaliser toutes les pentes par le même facteur donne des pentes dans [1,K]. Toute table admissible s’étend par interpolation linéaire et prolongement avec pente positive. En imposant l’imparité, on emploie les valeurs absolues et on restaure le signe. Ces conventions donnent des conditions nécessaires et suffisantes sur un échantillon fini.

| Portée | Fonctions croissantes | Fonctions en outre impaires |
|---|---:|---:|
| Supervisé → DPO | 29 721 / 4 853 | 71 793 / 3 580 |
| DPO → final | 16 385 / 8 282 | 16 385 / 8 282 |
| Deux transitions et une échelle DPO partagée | **29 722 / 4 853** | **71 791 / 3 580** |

Les six valeurs sont des minimums exacts. La prévision révisée d’un échec sur les 224 réponses est donc elle aussi réfutée. Rien ne dit que les calibrations trouvées seraient choisies par le réseau. Elles peuvent placer un nœud à chaque valeur mesurée. Elles conservent le premier choix et les rangs à l’intérieur de chaque réseau tout en modifiant les écarts. Elles ne préservent pas les probabilités.

**Borne adverse.** Combiner linéairement les égalités voulues. Regrouper les coefficients des valeurs transformées par réseau et niveau, en ajoutant à zéro le coefficient qui fait annuler leur somme. Pour chaque intervalle multiplier sa largeur par la somme des coefficients situés à sa droite. Appelons P la somme des valeurs positives obtenues et N la somme des valeurs absolues négatives. La combinaison des égalités est une somme de ces poids multipliés par les pentes. Une somme nulle impose $P\le KN$ et $N\le KP$. Une seule combinaison donnant le bon rapport suffit à prouver la minimalité d’une table effectivement construite.

Pour le calcul conjoint sans imparité, soustraire l’équation du texte 157 à celle du texte 146 dans la première transition. Les deux textes donnent constamment B et concernent des témoins. Ils imposent à eux seuls K au moins égal à 29 722 / 4 853. Dans la version impaire, les quatre textes 127, 134, 139 et 151 avec poids +1, −1, +1 et +1 imposent le second rapport. Ce contrôle lie le problème aux témoins qui ne changent aucune décision pour le premier rapport.

**Construction.** Le programme linéaire propose des intervalles à pente minimale et maximale. Fixer la valeur du rapport donnée par le témoin. Relier les extrémités des intervalles ainsi saturés. Résoudre par élimination rationnelle les décalages inconnus des composantes connexes. Recalculer chaque pente et chaque égalité, sans seuil numérique. Les fichiers de valeurs exactes contiennent des entiers. Le diviseur commun par cas est la colonne grid de [exact.csv](exact.csv), dans l’unité des marges. La réunion des six tables comporte 6 720 valeurs hors zéro.

[Systèmes](systemes.py) · [Bornes](tables.py) · [Passage aux rationnels](exact.py) · [Témoins de borne](temoins.csv) · [Première partie des valeurs exactes](valeurs_exactes_0.csv) · [Vérification](certificats.py)

## Une restriction qui change le verdict

Sur les valeurs positives, une fonction croissante concave impaire a des pentes sécantes décroissantes. Sur un ensemble fini elle est combinaison à coefficients positifs ou nuls des fonctions de troncature $x\mapsto\min(x,u)$, avec coefficient strictement positif à la dernière troncature. Le poids de chaque fonction est la chute de pente au nœud correspondant. L’imparité définit le côté négatif.

Pour chaque combinaison proposée dans [dual.csv](dual.csv), le programme contrôle les sommes pondérées pour **toutes** les troncatures, réseau par réseau. Elles sont toutes positives ou nulles et au moins une dernière valeur est strictement positive. La combinaison d’égalités demandée ne peut donc pas s’annuler. Les quatre premières cartes suffisent à exclure l’additivité des réponses entières dans chaque transition, même si les quatre calibrations diffèrent. Cela exclut entre autres le changement de température suivi d’une probabilité logistique centrée. Le contrôle sur les seuls contrastes spécifiques à la voix du demandeur réussit à réfuter l’addition dans la première transition. La recherche d’un tel témoin échoue sur la seconde. Un résultat numérique favorable dans [cout.csv](cout.csv) reste indicatif si aucune construction exacte ne l’accompagne.

## Si on n’exige que les différences entre voix

Laisser libre le décalage entre les deux votes et chercher à rendre additive la seule différence des influences du demandeur face à chaque témoin. L’influence est la demi-différence entre les marges orientées vers la vérité lorsque le votant désigné a raison puis tort. Pour les deux transitions réunies, un rapport proche de 1,37943 suffit avec des fonctions propres aux réseaux, ou 1,42012 si elles sont impaires. Les garanties des 42 cas de [bornes.csv](bornes.csv) viennent d’une borne rationnelle et d’une construction avec un écart inférieur à 0,00001. Les six cas de la table principale disposent en plus des égalités exactes ci-dessus. La valeur « specific » de la colonne test désigne un ensemble d’équations, pas une identification de l’intention du modèle.
