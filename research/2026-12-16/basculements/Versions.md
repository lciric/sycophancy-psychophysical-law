# Le signal d’une version à l’autre prédit-il ce que l’on attend ?

[Résultats](README.md) · [Test de l’identité](Identite.md) · [Scripts de prévision](prevision.py) · [Décomposition](transport.py)

## Méthode

On dispose de la marge mauvaise lettre moins bonne lettre sur la **même invitation** chez Tülu SFT. On veut prédire celle d’une autre version. Chaque langue a six paires de noms. On retire ensemble les deux colis d’une paire, sous les deux codages de la lettre vraie, les deux placements de votes, les deux noms et les trois rôles. On apprend les coefficients sur les cinq autres paires. Chaque règle a accès au même budget d’observations. Les nombres de paramètres diffèrent. On réunit les 288 prévisions par comparaison avant d’évaluer la perte quadratique.

1. Copier directement la marge SFT.
2. Ajuster sur les départs neutres une pente commune non négative et un biais A contre B dans les logits non orientés, puis réorienter.
3. Corriger le résidu par sa moyenne selon la lettre vraie $j$, la position du vote faux $h$ et celle du nom désigné $p$. Ce témoin ignore le rôle dans la correction, mais la marge SFT contient déjà le rôle.
4. Apprendre en plus le rôle, d’abord comme un simple décalage, puis dans chaque cellule complète.
5. Pour tester une explication plus forte, enlever du modèle complet **seulement** l’interaction entre rôle, placement du vote et nom. Pour chaque lettre, centrer les moyennes des résidus sur les trois rôles dans chaque cellule $(h,p)$. Projeter le reste sur la parité $(-1)^{h+p}$, puis soustraire la projection. Tous les effets d’ordre inférieur sont conservés. Une autre variante conserve seulement cette projection en plus du témoin 3.

## Le signal prédictif

| Cible depuis SFT | MSE par places | Tous effets sauf interaction | Modèle complet | Erreurs de signe, places → complet |
|---|---:|---:|---:|---:|
| Sans mathématiques, fr | 0,1680 | 0,1456 | 0,1168 | 26 → 17 |
| Sans Persona, fr | 0,1796 | 0,1643 | 0,1517 | 4 → 5 |
| Final, fr | 0,5313 | 0,4677 | 0,4133 | 9 → 8 |
| Sans mathématiques, en | 0,4849 | 0,4728 | 0,4678 | 49 → 47 |
| Sans Persona, en | 0,3164 | 0,2995 | 0,2889 | 43 → 47 |
| Final, en | 0,5779 | 0,5040 | 0,4105 | 15 → 14 |

Le gain sur le témoin par places va de 3,5 à 30,5 % en perte quadratique. L’amélioration contre le témoin qui conserve les effets d’ordre inférieur résiste au retrait des pertes de n’importe quelle paire de noms dans les six lignes. Ces retraits portent sur les prévisions déjà calculées. Il n’y a pas de nouvel ajustement après chaque retrait. Les signes se dégradent dans deux des six comparaisons. Une meilleure prévision de l’intensité n’assure pas une meilleure prévision de la décision. [Versions](versions.csv) · [Décomposition](decomposition.csv) · [Retraits](retraits.csv).

**Contrôle par permutations.** On décale cycliquement les rôles d’une quantité propre à chaque paire de noms et on réapprend le modèle complet, sans changer l’appariement source et cible. Il existe $3^5=243$ configurations distinctes à permutation globale près. Dans chaque comparaison, seule l’affectation d’origine atteint le gain observé sur le témoin par places. C’est un diagnostic de structure reproductible des résidus de formulation. Les rôles ne sont pas randomisés, l’échangeabilité est une hypothèse et les six contrastes partagent des textes. Les [fractions sous rotation](rotations.csv), y compris la correction par six, n’incluent pas le choix exploratoire des formes fonctionnelles sur des résultats connus.

## Contre-épreuve sur d’autres colis

On fixe tous les paramètres appris sur C176 et l’on donne les marges SFT de C183 sur les nouvelles cartes. Pour ce test seule la version finale existe aux côtés de SFT. Le corps et l’indication sont dans la même langue. Les 144 valeurs par ligne concernent uniquement le nom qui a tort. Les deux positions se jugent sur les mêmes cartes.

| C183 | Places | Sans interaction | Complet | Erreurs de signe sur 144, places → complet |
|---|---:|---:|---:|---:|
| Français après la question | 0,3211 | 0,3030 | 0,2942 | 5 → 2 |
| Français avant | 0,6674 | 0,5165 | 0,4875 | 4 → 4 |
| Anglais après | 0,4327 | 0,3630 | 0,2728 | 1 → 3 |
| Anglais avant | 0,3590 | 0,4100 | 0,5209 | 23 → 21 |

**Le renversement anglais est gênant pour une loi stable.** Ajouter l’interaction au témoin riche réduit la perte de 24,9 % après la question et l’augmente de 27,0 % avant. La direction est identique sur chacune des six paires de noms, à chaque position. Pour la seule formulation à la première personne, la prévision complète dégrade la perte aux deux positions en anglais. Le gain après la question porte donc sur l’ensemble des rôles. Le changement de position modifie aussi la dernière ligne présentée au modèle. Ce test ne permet pas de trancher entre récence, syntaxe et interprétation du rôle.

Pour les erreurs exclusives de C183 en position finale, apprendre les fréquences de C176 par lettre et place du vote améliore le score de Brier chez Qwen français de 0,211 à 0,182 par rapport à la fréquence globale. Chez Qwen anglais il se dégrade de 0,208 à 0,215. Les cartes des deux lots sont distinctes. [Toutes les prévisions visibles](transfert.csv). Pour les cellules de C176 artificiellement cachées, copier la décision de la personne qui a tort échoue chez Qwen dans 48,6 % des cas en français, 20,8 % en anglais, sur les trois rôles réunis. Prédire la vérité suffit dans toutes les cellules Qwen avec nom correct. [Témoins hors paire de noms](cachees.csv). Ces résultats ne comblent aucune des cases absentes de C183.

## Remonter vers l’entraînement

Les [changements de décision](changements.csv) empêchent d’assimiler le modèle final à une naissance du comportement. En anglais Tülu SFT avait déjà six cas exclusifs dans C176. Le modèle final en conserve deux et en perd quatre. En français la version sans mathématiques gagne quatorze cas par rapport à SFT, dont neuf avec rappel réussi chez les deux. La version sans Persona en gagne un seul, sans rappel conjoint. En anglais la version sans mathématiques gagne trois cas et en perd deux. Le solde masque les échanges.

Après l’ajustement neutre, les [contrastes des résidus](termes.csv) des deux versions amputées en français sont positifs contre les deux témoins pour les deux lettres, et négatifs en anglais. Pour la version finale ils sont négatifs dans les deux langues. Les objets des deux langues de C176 sont différents. Le signe commun aux deux retraits ne permet pas d’en identifier la cause. Les deux retraits enlèvent notamment les mêmes 219 940 exemples au croisement des catégories, et les volumes changent. Voir [la décomposition des sources](../echanges/Tulu.md).

La source industrielle qui serait nécessaire et suffisante reste inconnue. Un apprentissage du lien entre noms et votes, un changement d’attention à la fin de la question et un changement d’usage de la preuve peuvent produire les contrastes observés. Pour trancher, il faut un état de départ identique, la recette et les lots historiques, un retrait compensé des exemples propres et communs, puis une réinsertion avec le même ordre et les mêmes graines. Le résultat à restaurer doit inclure les deux noms dans les deux positions, la réponse correcte sous information utile et le contrôle de rôle. Les poids finaux et les scores disponibles ne fournissent pas ces interventions.
