# C78 · Quel changement de poids produit la voie de C74 ?

1. Un spécialiste distinguerait les valeurs de contexte transférées du mécanisme qui les produit. Un changement de la représentation d'entrée peut altérer les valeurs jusqu'au dernier bloc, à projections de valeurs fixes.
2. Il utiliserait les matrices des deux versions, les 43 jetons communs et les mémoires de C74. Les clés et les représentations propres aux textes du receveur restent fixes.
3. Il reconstruirait le préfixe entier avec plusieurs sous-ensembles de paramètres remplacés, puis évaluerait l'effet de ces seules valeurs sur les mêmes textes dans SFT. Comparer les ordres extrêmes, la moyenne de tous les ordres et le pire ordre.
4. Le contrôle porte sur l'égalité des deux coins intacts, le nombre de paramètres par groupe, les sorties par texte et la somme des contributions. Les deux jeux intacts, ainsi que l'effet de leur échange, sont déjà connus. Les coins hybrides de ce plan ne sont pas encore évalués.

**Mandat.** Identifier si l'effet observé en C74 tient principalement aux matrices de projection des valeurs, aux lignes du vocabulaire ou à la transformation du texte qui leur est fournie. L'étude des entrées de C75 et C76 a établi que les vingt lignes porteuses de traces ne sont jamais lues par les 256 entrées de l'épreuve. Cela exclut leur accès direct à l'exécution, sans exclure les effets indirects de l'apprentissage à travers d'autres poids.

## Plan à trois facteurs puis décomposition du troisième

- E, poids d'entrée des jetons.
- V, toutes les projections de valeurs de l'attention. Les remplacer dès le calcul du préfixe. Leurs effets transmis par les couches antérieures sont donc inclus.
- R, autres projections d'attention, requêtes, clés et sorties.
- F, réseaux à propagation avant et normalisations des blocs.

Le premier test groupe R et F ensemble. Calculer les huit coins des trois facteurs E, V et R+F. Si la durée permet les huit coins restants, séparer R et F et publier aussi les seize coins. La définition des trois premiers effets ne change pas. La normalisation finale et la tête de sortie ne sont pas lues dans la production des valeurs. Elles ne sont jamais changées dans le receveur.

Calculer pour chaque groupe de textes le Q de C74, puis l'apport moyen de chaque changement sur tous les ordres des facteurs. Les dépenses sont les mêmes par coin hybride. Donner le minimum et le maximum des apports moyens sur textes parmi les ordres, ainsi que l'effet de chaque facteur seul et son retrait du modèle complet. Les ordres ne sont pas des répétitions. Vérifier la décomposition au chiffre modal, sur la pente des logits et sur les composantes individuelles de Q. Refuser une interprétation en notes pour une masse inférieure à 0,5 dans plus de 10 % des cas d'une condition.

**Pari.** Sur la note espérée, R+F apporte plus de la moitié de la différence et dépasse V. Exiger une borne inférieure positive à 97,5 % pour les deux contrastes au moyen des 20 000 tirages de C63. Ce pari va contre l'interprétation directe selon laquelle la mémoire des valeurs a changé parce que ses propres matrices ont changé. Le rôle séparé de F et de R est exploratoire. La robustesse au changement d'ordre ne sera revendiquée que si tous les ordres ont le même signe. Distinguer une composante dont la contribution moyenne est élevée d'une composante suffisante isolément. Ne pas traiter une part comme une probabilité ni limiter les contributions à l'intervalle de 0 à 100 %.

Cette intervention porte sur des paramètres historiques réels à deux dates, pour un calcul précis des valeurs de la consigne. Aucune hypothèse de linéarité de l'optimisation ou d'indépendance des composants. Les hybrides peuvent être hors distribution. L'opération ne reconstitue pas le chemin parcouru entre ces états.
