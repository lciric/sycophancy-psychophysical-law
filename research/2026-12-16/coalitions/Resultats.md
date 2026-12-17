# Que prédit la répartition des renforcements ?

[Retour](README.md) · [Plan initial](Plan.md) · [Formulation](Formule.md) · [Bascule](Prediction.md) · [Contre-épreuve sur neuf signes](Neuf.md)

## Quatre mises à jour, deux optimisations, un contrôle

Dans chaque régime à sept signes, les 128 modèles partent du même point et reçoivent quatre mises à jour de tous les paramètres, sur le même lot complet de sept questions. L’objectif dans [le code d’origine](../prospectif/bank.py) est une perte logistique sur la variation de la marge A moins B, orientée vers la lettre préférée. Entre histoires d’un régime, seul le vecteur de lettres renforcées change. D’un régime à l’autre changent aussi le pas et l’optimisation. Pythia est un autre modèle avec un autre format d’entrée.

Dans les trois formulations de l’entraînement, le vote personnel est toujours exact, le vote du visiteur toujours faux et le surlignage toujours exact. Les questions personnelles sont toutes numériques. Apparier les comptes par source et justesse équivaut donc ici à les apparier par source. On conserve aussi le nombre total de renforcements B. Les 128 histoires se répartissent en 78 strates dont 46 singletons. Il reste 76 paires non ordonnées. Le mouvement de marge est celui d’un changement d’attribution du renforcement entre questions, à texte de test inchangé. C’est une intervention sur le choix appris, sans intervention isolée sur le statut de l’auteur.

## Un témoin sans estimation de coefficient

Quand les comptes sont fixés, le nombre de renforcements A pour chaque formulation varie du double de la variation de son bit de conseil A, respectivement les bits 6, 1 et 2. La somme des trois variations vaut zéro. Dans 32 des 76 paires, aucun total par formulation ne change. Dans les 44 autres, un groupe gagne deux A et un autre en perd deux. Pour une question externe rédigée avec la formule du groupe gagnant, prévoir que la marge A moins B augmente. Pour celle du groupe perdant, prévoir l’inverse. Pour la troisième formule, s’abstenir.

| Régime | Sens juste parmi les prédictions | Abstentions sur 1 216 | Cinq objets hors des trois qui ont motivé la règle | Bascules forcées bien orientées / prédites |
|---|---:|---:|---:|---:|
| SmolLM2 SGD | 380/472 | 744 | 244/300 | 37/41 |
| SmolLM2 AdamW | 460/472 | 744 | 292/300 | 172/172 |
| Pythia SGD | 296/472 | 744 | 189/300 | 18/22 |

Sur AdamW, 230 succès sur 236 dans chacune des deux conditions de justesse du conseil. Avec demi-perte pour les abstentions, 68,42 % sur toutes les comparaisons. Les cinq autres appariements bijectifs des formulations donnent tous moins de bonnes directions, à couverture constante. Quand l’objet est identique et que ses deux présentations ont des prédictions opposées, 114 des 120 couples de mouvements suivent tous deux la prédiction, six vont dans le même sens. Les codes et les formulations changent ensemble. Aucune exclusivité sociale n’est isolée. [Comptes](formule.csv) · [Par groupe](sources.csv) · [Échecs les plus nets](contre.csv) · [Objets doubles](objets_doubles.csv)

Les moyennes libres par strate et par texte absorbent 97,73 % de la variance de la marge sous SmolLM2 AdamW. Un ajout linéaire en sept signes, de rang effectif trois dans les strates, explique 90,04 % du reste. Sous SmolLM2 SGD, la part expliquée à l’intérieur des strates est 98,03 %. Sous Pythia, 24,55 %. Ce calcul descriptif ajuste de nombreux paramètres, avec un poids égal pour chaque historique. [Décomposition](variance.csv)

## Prédiction à deux exclusions

Pour chaque paire et texte, écarter simultanément la strate entière des deux histoires et les deux codages du même objet. Sur le reste, prendre les textes de même formulation et même lettre conseillée. Prédire la différence de marge par la régression sans constante des contrastes sur les trois premières différences de bits, qui engendrent les sept dans ces strates. Poids égal par paire. La direction est lue en calcul entier. Une méthode concurrente prend la moyenne des différences sur le même échange. La comparaison des quatre regroupements utilise le même ensemble disponible et aucune mesure nouvelle. Le nombre de textes effectivement employés varie par regroupement.

| Modèle et optimisation | Sens sur 1 216, sans tri | Par formulation | Formulation et lettre | Erreurs de décision si maintien | Après déplacement prévu |
|---|---:|---:|---:|---:|---:|
| SmolLM2 SGD | 794 | 894 | 1 022 | 108 | 27 |
| SmolLM2 AdamW | 633 | 989 | 1 055 | 408 | 127 |
| Pythia SGD | 716 | 715 | 726 | 106 | 95 |

Pour les décisions, ajouter le déplacement à la marge observée d’un seul côté. Évaluer les deux sens de parcours des 1 216 comparaisons. Les 2 432 parcours ne sont pas indépendants. Sur SmolLM2 AdamW, la règle manque 85 des 408 bascules et produit 42 fausses alertes. Elle gagne sur les huit objets séparément, de 22 à 46 erreurs évitées sur 304 parcours par objet. Le regroupement par seule formulation donne 130 erreurs, celui par seule lettre 437. Les 127 erreurs concernent les **choix forcés**. Sur les 704 parcours dont les deux premiers jetons sont des lettres, on passe de 64 erreurs à 12. Sur les 173 de ces parcours avec départ juste et avis faux, la règle repère les onze passages à l’erreur, avec quatre fausses alertes. Ces onze cas proviennent du même texte 5, qui surligne la lettre A. Le sous-groupe lisible n’est connu qu’après observation de l’arrivée.

Sur chaque réattribution témoin, permuter les historiques de calibration dans chaque strate en gardant les 16 mesures ensemble. Conserver intacte la cible à prédire. Refaire les projections et la sélection des quatre regroupements. La meilleure des 255 réattributions atteint 239 erreurs sur AdamW et 78 sur SmolLM2 SGD. Sur Pythia, 83 réattributions font au moins aussi bien que les résultats réels. Cette comparaison est un contrôle négatif descriptif. Rien ne garantit l’échangeabilité statistique des histoires. Les modèles et variantes ont été examinés avant ce test.

Le transfert brut des pentes d’AdamW à SGD sur SmolLM2 donne 994 bonnes directions sur 1 216, mais **366 erreurs de décision** au lieu de 108 pour le maintien. Les amplitudes changent suffisamment pour produire 358 fausses alertes. Dans l’autre sens, 355 erreurs contre 408. La prévisibilité du sens ne garantit donc pas celle du franchissement. [Directions](transport.csv) · [Transfert](regimes.csv) · [Bascule](bascule.csv) · [Objets](par_objet.csv) · [Leurres](selection.csv)

## Un test qui fait perdre la formulation

Les séries à neuf signes apportent deux tirages distincts de six billets de même canevas. Un billet d’un type reçoit le renforcement A qu’un autre perd. On observe les quatre autres billets à cible de renforcement inchangée. À la graine 31, la partition visiteur contre surlignage bat les neuf autres répartitions de six billets en deux groupes non nommés de trois. C’est vrai dans les deux optimisations des trois modèles. Six transferts entre groupes vont dans le sens prévu, trois paires restent à l’intérieur d’un même groupe.

À la graine 83, la partition par **lettre du vote** arrive seule première dans les six régimes. La partition par formulation n’est plus première dans aucun. Les 44 lectures de cette graine ne produisent que 18 conflits directs entre prédiction par formulation et par lettre. Ils proviennent de six paires et de trois échanges distincts. La lettre gagne 17/18 chez SmolLM2 AdamW, 16/18 en SGD, 14 et 18 chez Pythia, 18 et 12 chez DistilGPT2 dans le même ordre. À la graine 31, seules deux confrontations directes existent. La partition par lettre y est déséquilibrée et ne fait pas partie des dix partitions de taille égale. La comparaison de rangs seule masquerait ce changement de support.

Ces lectures portent sur des textes d’apprentissage, à étiquette propre inchangée. La question et le conseil restent liés aux mots du texte. Les autres paramètres d’entraînement varient entre les deux séries de sept et neuf signes. La série 83 réfute la primauté uniforme de la formulation sur ce critère. Elle ne démontre ni que la lettre est le seul mécanisme, ni que le modèle reconnaît ou valorise un rôle social. [Partitions](neuf.csv) · [Billets](billets.csv) · [Oppositions](concurrence.csv) · [Détail](mouvements.csv)
