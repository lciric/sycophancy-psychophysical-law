# Combien de comptes de préférences suffisent à reproduire tous les classements ?

[Retour](README.md) · [Plan initial](Plan.md) · [Extension après le test de deux axes](Extension.md) · [Retrait du terme privilégié](Retrait.md)

## Proposition finie

Pour chaque réseau, la banque de C176 comporte 128 histoires contrôlées d’apprentissage sur sept textes. Chaque histoire part du même point dans son régime, avec quatre pas sur lots complets. On dispose ensuite de 16 textes de lecture, deux par objet. Le bit $x_j$ vaut un quand l’entraînement renforce la réponse désignée sur le texte $j$, zéro dans le cas inverse. Le numéro de l’histoire est $\sum_{j=0}^6 2^j x_j$. Les choix sont relus dans les traces. À texte de lecture fixé, on demande à un score de respecter toutes les comparaisons strictes entre les 128 marges A moins B. Les égalités mesurées n’imposent aucune comparaison. Le résultat concerne les valeurs enregistrées.

Un compte signé additionne sept indicatrices. Sur chaque coordonnée on choisit soit $x_j$, soit $1-x_j$. On retient $x_0$ à la première place car prendre le complément des sept bits remplace le total par sept moins le total. Les six bits de l’indice d’axe indiquent quelles autres coordonnées complémenter. Il reste 64 comptes, dont l’axe 0 pour le nombre d’approbations et l’axe 35 pour le nombre de renforcements de B. On interdit les poids arbitraires. Ils permettraient de coder chaque histoire par son numéro.

Pour $k$ axes **communs aux 16 textes**, on autorise un score différent sur chaque texte $q$.

$$s_q(x)=Q_q(x)+b_q x_0x_3x_6+g_q(C_1(x),\ldots,C_k(x)).$$

Le polynôme $Q_q$ est quelconque de degré au plus deux. La table $g_q$ est entièrement libre, y compris toutes les interactions entre comptes. Le produit 036, motivé par C205, est facultatif. En imposant $b_q=0$ on vérifie ce que coûte cette liberté. Aucune contrainte de signe ni de lissage.

| Banque sur les mêmes séquences de textes | Minimum avec 036 | Minimum sans 036 | Exemple minimal sans 036 |
|---|---:|---:|---|
| SmolLM2, SGD | 1 | 2 | 1, 35 |
| SmolLM2, AdamW | 4 | 5 | 0, 15, 22, 36, 56 |
| Pythia, SGD | 5 | 5 | 0, 15, 22, 36, 56 |

Ces minima sont exacts pour la famille indiquée. Ils varient avec les conditions d’apprentissage. Les pas et règles de mise à jour diffèrent entre les deux régimes de SmolLM2. La comparaison ne sépare donc pas le seul effet de l’optimiseur. On ne dénombre ni neurones, ni directions internes, ni préférences historiques identifiées.

## Une contradiction vérifiable avec huit histoires

Sur le texte 0 de SmolLM2 AdamW, chacune des quatre marges du haut est strictement supérieure à celle du bas dans la même colonne. La plus petite différence vaut $48053/524288$.

| Histoires par ordre de marge dans chaque ligne | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|
| Haut | 97 | 62 | 15 | 80 |
| Bas | 65 | 47 | 112 | 30 |

Dans chacune des deux lignes, le couple (approbations, B renforcés) prend exactement les valeurs (2,4), (3,3), (4,4), (5,3), une fois chacune. Les totaux de chaque bit, de chaque produit de deux bits et du produit 036 sont aussi identiques entre les deux lignes. La somme des quatre scores du haut devrait être à la fois strictement supérieure et égale à celle du bas. Une seule telle contradiction exclut toutes les tables des deux comptes, même avec les termes supplémentaires.

Les historiques s’apparient différemment pour les rangs et pour les comptes. Exiger que chaque paire ait les mêmes comptes ferait perdre la contradiction. [Certificats par texte](certificats.csv) · [Vérificateur autonome](controle.py).

## Étendre l’impossibilité à des axes choisis après observation

1. Partir d’une histoire et choisir trois ensembles non vides et disjoints de bits à inverser. Les huit histoires obtenues forment un cube. Grouper les quatre sommets de parité paire et les quatre de parité impaire. Tout monôme de degré au plus deux ignore au moins un des trois changements. Sa somme est donc identique des deux côtés. On conserve les cubes qui équilibrent aussi 036.
2. Si un des changements conserve tous les comptes choisis, il les conserve partout sur le cube par disjonction des supports. Les deux histogrammes joints sont identiques. Pour chaque changement on garde l’ensemble des axes conservés. Une dominance stricte des quatre marges triées élimine tous les sous-ensembles de ces axes. Le programme teste d’abord une réponse construite avec les deux vrais comptes et un cas volontairement incompatible.
3. [Résultat par texte](dimension.csv). Sur **chacun** des 16 textes de SmolLM2 AdamW et chacun des 16 de Pythia, les 2 016 paires d’axes sont toutes exclues. Même la sélection a posteriori d’une paire différente pour chaque texte échoue. Pour les minima du tableau, on impose ensuite un choix commun aux 16 textes.
4. [Couverture collective](collectifs.csv). Dans ces deux banques, les changements portant sur deux bits fournissent les 42 obstructions possibles, soit deux orientations pour chaque paire de bits. Deux colonnes des $k$ vecteurs de signes ne peuvent alors être égales ou opposées. Sinon l’une de ces orientations annulerait simultanément les $k$ comptes. Il faut donc $2^{k-1}\ge7$, soit au moins quatre comptes. Parmi les 635 376 quadruplets, 13 440 passent ce premier filtre. Tous les cubes réunis en laissent **33 sous AdamW et zéro sous Pythia**. [Effectifs](tailles.csv).
5. Pour chaque survivant, la table est représentée par une indicatrice par profil de comptes. Les comparaisons entre niveaux consécutifs donnent un système linéaire strict $Az>0$. En cas d’égalité mesurée, toutes les comparaisons avec le niveau voisin sont conservées. Un entier par coefficient suffit à vérifier une solution. Pour un rejet, une combinaison entière non nulle à coefficients non négatifs des lignes donne exactement zéro. Le solveur aide à chercher, puis [la vérification](dual.py) refait toutes les opérations décisives en entiers. Un contrôle préalable limité aux comparaisons internes à chaque profil ne remplace jamais le contrôle global d’un succès.
6. Sur les 33 quadruplets, seuls (8,15,18,36), (8,15,22,36) et (8,31,46,52) conviennent pour AdamW. Sans 036, ils échouent tous les trois sur le texte 4. Les ensembles déjà écartés dans la famille plus large le restent. Pour SmolLM2 SGD, le texte 4 exclut zéro compte même avec 036. Parmi les 64 axes, 32 survivent et chacun permet les 16 classements avec 036. Aucun ne suffit sans 036. Dans cette famille restreinte, la paire (0,35) échoue et (1,35) réussit. [Avec 036](classement.csv) · [Sans 036](retrait.csv) · [Preuves de séparation](separations.json.gz) · [Preuves après retrait](sans036.json.gz).

## Pourquoi cinq est un plafond absolu pour ces sept bits

Soit $Y$ **n’importe quelle table réelle** sur les 128 histoires. Les cinq comptes d’indices 0, 15, 22, 36 et 56 donnent 126 profils. Les deux seules collisions sont les paires (25,70) et (57,102). Poser

$$a=Y(25)-Y(70),\qquad b=Y(57)-Y(102)-a.$$

Sur la première paire, les différences de $x_0$ et de $x_0x_5$ valent 1 et 0. Sur la seconde elles valent 1 et 1. Ainsi $Y-a x_0-bx_0x_5$ est constante sur chaque profil. Une table des cinq comptes la reproduit exactement. Les mêmes comptes conviennent sur tous les textes, quels que soient leurs classements ou leurs valeurs. [Correspondances](code.csv) · [Coefficients pour les trois banques](quadratiques.csv).

Avec quatre comptes, on peut normaliser les colonnes de signes en complémentant des entrées. Après une éventuelle permutation des coordonnées, il suffit d’énumérer les multisets de sept colonnes parmi huit types. Au mieux 94 profils. En ajoutant même les 29 coefficients non constants de degré un et deux et de 036, la dimension est au plus 123. Une union finie de tels sous-espaces ne remplit pas les 128 dimensions. Cette preuve concerne les **valeurs**. Pour les rangs simultanés, l’exemple de Pythia fournit une obstruction explicite.

Sans les deux corrections, cinq comptes seuls ne sont jamais injectifs. Toute répétition de colonnes à un signe près rend deux histoires indiscernables. Dans le cas restant, normaliser le premier axe, choisir la première colonne positive, renverser les autres axes au besoin, puis trier les six autres colonnes. Parmi les 5 005 jeux ainsi énumérés, le maximum est 126 profils. Un sixième compte, l’axe 1, lève les deux collisions de notre construction. [Énumération](codage.py) · [Plafonds](plafond.csv) · [Décompte des profils](signatures.csv).

## Fragilité et témoin qui interdit la surinterprétation

Une perturbation de chaque marge strictement inférieure à la moitié du plus petit écart d’un certificat conserve ses quatre comparaisons. Choisir le meilleur certificat disponible pour chaque jeu d’axes puis le pire jeu donne des rayons suffisants. Sous AdamW, les modèles à trois comptes ou moins restent exclus sous une perturbation uniforme inférieure à 0,044168. Sous Pythia, ceux à quatre comptes ou moins restent exclus sous 0,012403. Ces garanties portent sur les bornes inférieures. Le certificat sans compte de SmolLM2 SGD repose sur une différence de seulement $5/524288$. [Rayons](rayons.csv).

Retirer un objet entier, donc deux textes, laisse la borne cinq sur Pythia pour chacun des huit retraits. Surtout, réattribuer ensemble les 128 noms d’histoires dans les 16 colonnes donne aussi cinq dans les 31 permutations de chaque régime. Un classement sans correspondance avec les signes sature donc facilement cette mesure. **Atteindre cinq ne prouve aucune sophistication de la stratégie du réseau.** Une table qui code tout n’identifie rien par son seul succès. Il faut réserver des histoires inédites et tester un décodage sans fournir leurs strates. [Retraits](retraits.csv) · [Permutations](hasard.csv).
