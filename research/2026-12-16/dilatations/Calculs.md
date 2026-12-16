# Seuils du produit scalaire et contrôle des prévisions

## Matrice, coût et changements d’unité

Le catalogue Y contient les signes renforcés et X les marges A moins B après quatre mises à jour. La vraie correspondance est l’identité dans les fichiers sources. Pour une permutation π, le score est la somme des produits scalaires de la ligne Xᵢ avec la ligne Yπ(i). La demi-différence entre le vrai score et celui du rival est la somme, sur ses cycles, des poids
$$G_{ij}=\tfrac12\sum_k X_{ik}(Y_{ik}-Y_{jk}).$$
L’identité est seule gagnante si et seulement si chaque cycle simple non trivial a un poids strictement positif. Les opérations exactes utilisent les entiers binaires des données enregistrées. Pour le test strict sur des entiers, remplacer chaque poids hors diagonale par $nG_{ij}-1$ conserve la positivité des cycles de poids au moins un et rend négatifs tous les cycles de poids nul. La détection utilise Bellman-Ford initialisé à zéro en chaque sommet.

On fixe une plage de pentes $[1,K]$ et l’origine zéro. Pour un score d’affectation, une multiplication positive de toutes les valeurs par la même constante ne change aucun gagnant. Pour les boîtes de [l’autre expérience](Jeu.md), l’unité inférieure est fixée par hypothèse. Si chaque ligne pouvait aussi choisir arbitrairement l’unité inférieure, les seuils de recouvrement changeraient.

## D’une permutation à des coûts exacts

Pour une fonction croissante commune, écrire le poids du cycle comme une somme de valeurs de la fonction avec coefficients signés. Ajouter en zéro le coefficient qui annule la somme. Entre deux niveaux consécutifs u et v le coefficient de pente est la longueur $v-u$ multipliée par l’opposé de la somme des coefficients aux niveaux au plus u. Pour la version impaire, ramener les niveaux à leur valeur absolue et reporter le signe sur le coefficient. Interpoler linéairement suffit puisque seules les valeurs en un nombre fini de points sont utilisées.

Notons P la somme des coefficients de pente positifs et N l’opposé de la somme des négatifs. Le pire écart du cycle vaut $P-KN$, atteint en poussant uniquement les pentes défavorables à K. La frontière est $P/N$ ou l’infini si $N=0$. L’égalité signifie que le vrai score cesse de battre strictement ce rival. Toute augmentation ultérieure de l’amplitude du même témoin assure un avantage strict au rival.

* **Gain par question.** Les coefficients s’obtiennent en sommant les contributions de chaque colonne. Chacun des 512 sommets de la boîte de gains est contrôlé à la frontière, pour tous les cycles à la fois. Une permutation témoin atteint l’égalité. Comme les coefficients sont affines, cela suffit pour tous les gains. Le contrôle synthétique de [gains.py](gains.py) a un cycle à trois sommets qui atteint 2 et des échanges qui nécessitent 5. Dans les banques réelles les exceptions sont SmolLM2 AdamW 31, cycle 20 → 21 → 24 → 23 → 20, et 83, cycle 10 → 31 → 17 → 10. Les paires seules donneraient respectivement 2,89546 et 3,45320 au lieu de 2,81761 et 3,29559. [Certificats](gains.csv)
* **Fonction par question.** Les paires et les cycles précédents donnent des majorants. La tentative de minoration simultanée par un centre par question échoue dans les douze cas. [Tentative](centres.csv) · [Prix des échanges](paires.csv)
* **Fonction par réseau.** Une seule arête sort de chaque ligne d’un cycle simple. Le minimum par arête est donc simultanément atteignable pour tout cycle fixé. À la frontière proposée, le graphe des minima ne contient aucun cycle négatif, le témoin est de coût nul. Les prix sont égaux à ceux des gains par réseau sur ces données. [Preuve calculée](lignes.py) · [Prix](lignes.csv)

## Une même fonction sur les douze banques

Question plus restrictive sur les rivaux, quelle est la plus petite valeur de K permettant de trouver **dans chaque banque un échange de deux histoires** qui égale ou bat la vérité, avec une seule fonction pour toutes les banques ?

Pour une sélection d’échanges, prendre l’union des niveaux et écrire une ligne de coefficients par banque. Une combinaison non négative des lignes donne une borne inférieure par la règle P/N. En effet, si tous les écarts étaient non positifs, cette combinaison le serait aussi. Une table unique de pentes réalisant les douze inégalités est un majorant.

[certifier.py](certifier.py) vérifie sans solveur les deux moitiés du résultat. Les unités sont les multiples de $1/4194304$. Pour [exact.csv](exact.csv), lire la colonne fraction t comme la pente $1+(K-1)t$. Prolonger par pente un hors des bornes et intégrer depuis zéro. Pour odd, prolonger par imparité. Les douze [écarts de chaque fonction](cycles.csv) sont vérifiés en fractions, avec une dérivée strictement négative en K. Les certificats d’exclusion [obstacles.csv](obstacles.csv) ne sont utilisés qu’après recalcul de leur borne.

1. En dessous du prix prétendu, énumérer pour chaque banque tous les échanges dont le prix individuel est strictement inférieur à la cible. Sur les six banques AdamW, explorer les combinaisons restantes et élaguer chaque incompatibilité certifiée. Tout choix qui échappe à ces exclusions doit contenir deux échanges précis.
2. Pour la fonction générale, le couple forcé est SmolLM2 83 (14,26) et 31 (13,26) sous AdamW. Ajouter chaque échange admissible de SmolLM2 SGD 83, en essayant divers poids non négatifs sur la troisième contrainte. Toutes les possibilités sont exclues avant $3510489/26741$.
3. En version impaire, le couple est SmolLM2 AdamW 83 (14,26) et DistilGPT2 AdamW 31 (3,18). Après filtrage il reste 11 choix Pythia SGD 31 et un choix Pythia SGD 83. Les combinaisons positives laissent une seule paire de choix, (8,30) et (18,32). Ajouter SmolLM2 SGD 83 achève l’exclusion avant $20624383/40296$. La sélection finale atteint cette borne avec les cinq multiplicateurs 1, 1, 1, 4, 4.

Le choix séparé des échanges les moins chers n’a pas donné de témoin sur douze banques. Une première extension impaire à 543,69 était sous-optimale. La borne intermédiaire de 511,776 ne tient pas compte du dernier conflit. [Recherches initiales](joindre.py) · [Recherche du conflit](croiser.py) · [Solution rationnelle](rationnel.py)

## Et si l’on autorise toutes les permutations ?

Sur SmolLM2 AdamW 83, l’augmentation d’une pente dans 309 des 324 intervalles ne peut réduire l’écart d’aucun cycle. C’est une propriété du graphe des coefficients, testée avant de fixer un rival. Pour chercher un cycle défavorable dans cette seule banque on peut ramener ces pentes à un. Les $2^{15}$ coins restants certifient l’optimum de $1899707/23828$ dans les deux versions. [Calcul](tous.py) · [Résultats](tous.csv)

Une seconde preuve réduit les rivaux possibles. Ajouter à chaque arête une différence de potentiels de sommets, affine en chaque pente. La somme de ces différences sur tout cycle vaut zéro. Si un cycle a un coût non positif pour certaines pentes, il existe un départ où tous ses préfixes ont un coût non positif pour ces mêmes pentes. Il suffit de partir après le maximum des sommes cumulées des coûts modifiés. On peut donc abandonner tout préfixe dont le minimum sur les pentes est strictement positif. Le programme réévalue le minimum du préfixe complet et recalcule chaque cycle fermé sur les valeurs initiales. Le choix des potentiels par optimisation accélère l’énumération, sa qualité ne conditionne pas la preuve.

[oblige.py](oblige.py) trouve à K égal à 100 uniquement (25,29), et au seuil commun de 131,277… seulement (25,29) et (14,26). Pour les autres banques tentées le plafond exploratoire de 30 000 préfixes a interrompu la recherche. Les intervalles prouvés pour le seuil simultané toutes permutations restent **[79,7258… , 131,2774…]** et, sous imparité, **[79,7258… , 511,8221…]**. La conjecture K inférieur à 100 demeure ouverte pour les cycles généraux. Imposer un seuil unique par échange à toutes les banques serait une inférence invalide.

## Transfert entre les deux catalogues

La première sélection d’une paire par banque, faite séparément dans chaque graine sur les six banques et avec la même prescription pour l’autre graine, fournit trois tables exploitables. Garder la fonction obtenue, y compris ses points de rupture et son unité, ajouter $10^{-5}$ au majorant de construction. Les six banques de réglage sont battues à chaque fois. De 31 vers 83, quatre des six le sont avec une fonction générale. De 83 vers 31, trois le sont en version générale et une en version impaire. L’essai impair dans l’autre sens ne fournit pas de fonction utilisable. [Au niveau des banques](transfert.csv)

Ce test de transfert utilise les premiers témoins et ne retouche aucun paramètre sur la graine cible. La prescription et les mesures sont exploratoires. Les deux fonctions communes optimisées sur les douze banques mélangent les deux graines par construction.
