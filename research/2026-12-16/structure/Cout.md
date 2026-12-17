# Combien de politiques faut-il connaître pour nommer les autres ?

[Retour](README.md) · [Géométrie retrouvée](Reconstruction.md) · [Question des clés](Cles.md) · [Question de l’adaptation](Adaptation.md)

## Proposition et conditions

Il y a 64 lignes distinctes. Les vraies étiquettes sont les 64 mots de sept bits d’une face entière inconnue, un bit constant et les six autres libres. Une requête donne les sept bits d’une ligne choisie. On cherche la reconstruction exacte garantie dans le pire cas, en autorisant éventuellement un retour arbitrairement faux dans toute la série. Relire une ligne coûte une requête supplémentaire. Les nombres ci-dessous comptent les réponses entières, en plus de tout le coût d’observation des marges.

| Information garantie au départ | Retours exacts | Une erreur possible, requêtes fixées | Une erreur possible, requêtes adaptatives |
|---|---:|---:|---:|
| Toutes les distances de Hamming entre les lignes sont exactes | 4 | 7 | 7 |
| Seule l’appartenance à une face complète est garantie, association arbitraire | 63 | 127 | 65 |

Dans le premier cas, il s’agit de nommer une géométrie correcte. Dans le second, on accepte qu’une quelconque permutation des politiques ait pu échapper au contrôle. L’information sur la géométrie est la différence décisive. Le tableau concerne des réponses d’oracle simulées. Une mesure de marge sur un texte ne fournit pas une telle réponse.

## 1. Réduire les ambiguïtés aux permutations et changements de sens

Choisir une origine et ses six voisins à distance un. Pour tout autre sommet, sa distance à un voisin est inférieure d’une unité à sa distance à l’origine exactement lorsque son bit dans cette direction diffère de celui de l’origine. Les six bits se déduisent donc des distances, à leur ordre et à leurs orientations près. Les sept colonnes réelles sont les six colonnes retrouvées et une constante inconnue, dans un ordre inconnu, chacune éventuellement complémentée.

Sur k requêtes, regardons les colonnes comme des mots de longueur k. Deux colonnes égales à complément près peuvent être échangées en ajustant leurs orientations. Les réponses déjà reçues restent identiques. Il faut donc sept classes distinctes parmi les 2 puissance (k−1) disponibles. Même un chemin adaptatif de trois réponses honnêtes échoue. Quatre requêtes suffisent. Choisir les six colonnes libres précédées d’un zéro et terminées par les écritures sur trois bits des entiers 1 à 6. Les quatre lignes ainsi définies existent dans le cube. La constante occupe la classe du mot nul. Chaque colonne de réponses identifie alors un unique axe et son orientation.

## 2. Une réponse entière peut être fausse

Pour un plan fixe, former les quatorze mots des sept colonnes et de leurs compléments. Il faut et il suffit que toutes les distances entre eux soient au moins trois. En effet, si deux colonnes d’axes différents sont à distance un ou deux après orientation, échanger ces axes produit deux cartes qui ne diffèrent que sur une ou deux réponses entières. Une transcription intermédiaire est à une erreur au plus de chacune. Deux orientations d’un même axe à distance au plus deux posent le même problème. Réciproquement, une erreur de ligne affecte au plus une position de chaque mot. Décoder les sept colonnes séparément corrige donc même des erreurs simultanées dans toute la ligne.

Les quatorze boules de rayon un doivent être disjointes. Il faut 14(k+1) ≤ 2 puissance k, donc au moins sept requêtes. Pour sept, indexer les lignes par les sept vecteurs binaires non nuls de longueur trois. Prendre six formes linéaires distinctes non nulles sur ces trois bits, calculées modulo deux, et la constante zéro. Deux colonnes distinctes diffèrent en quatre positions, ou trois après complémentation de l’une. Les mots opposés diffèrent aux sept positions. Les sept lignes sont distinctes et disponibles.

### Même une stratégie adaptative ne peut descendre à six

Supposons six requêtes, en complétant au besoin une stratégie plus courte. Suivre d’abord cinq réponses honnêtes. S’il existe deux colonnes égales à une position près, après complémentation éventuelle, permuter ces axes avec les orientations convenables. Les deux vérités sont alors compatibles avec le préfixe, la seconde ayant dépensé au plus une erreur. Donner à la sixième requête la réponse honnête de la seconde vérité. La première peut la reproduire en dépensant sa seule erreur maintenant. Les deux mondes restent indistinguables, même si la dernière ligne est choisie en fonction des cinq premières réponses.

Pour interdire cette collision, il faudrait sept mots de longueur cinq à distance au moins deux même après complémentation. Choisir le représentant de poids pair de chaque paire de complémentaires, dont le zéro pour la constante. Tout autre représentant est de poids deux, car un poids quatre serait à distance un du complément de zéro. Les supports de taille deux doivent se rencontrer deux à deux, sinon ils seraient à distance quatre. Une famille de paires qui se rencontrent est une étoile de taille au plus quatre sur cinq points, ou un triangle. En effet, si deux paires partagent un point et qu’une troisième évite ce point, elle relie leurs deux autres extrémités, excluant toute quatrième paire. Avec la constante on obtient au plus cinq mots, borne atteinte. Le [dénombrement](prefixe.csv) vérifie les cinq étoiles maximales et l’absence de famille à six ou sept mots. La borne de sept requêtes tient donc aussi en adaptatif.

## 3. Ce que changent des clés choisies au hasard

Pour k lignes distinctes prises uniformément, normaliser les six colonnes pour que leur premier bit soit nul. Le nombre d’ensembles non ordonnés de six colonnes libres convenables vaut 7 pour quatre requêtes exactes et 210 pour sept requêtes corrigeant toute erreur simple. Le [calcul](cles.py) vérifie que les lignes sont distinctes. Multiplier par 6! et par 2 puissance 6, puis diviser par le nombre de tirages ordonnés sans remise.

* Quatre lignes aléatoires suffisent à la garantie sans erreur avec probabilité 40/1891, soit environ 2,12 %.
* Sept lignes aléatoires garantissent la correction d’une erreur avec probabilité 10/3235501, soit environ 0,000309 %.

Il s’agit de la probabilité d’un bon plan pour toute orientation et toute erreur admise. Une procédure pourrait réussir plus souvent sur des instances favorables. Voir [fractions exactes](hasard.csv).

Sur les [42 listes](cles.csv), les deux plans retrouvent les 64 étiquettes dans les 28 listes Smol. Le contrôle par colonne prouve la correction des 7 × 127 corruptions possibles des sept réponses pour chaque liste exacte. Sur les quatorze Pythia, les deux plans s’abstiennent déjà avec des retours honnêtes. Une abstention est un échec d’identification. Le fait de pouvoir décoder les clés ne certifie pas la géométrie. Échanger deux politiques non demandées dans le témoin artificiel laisse une réponse acceptée mais fausse sur deux lignes.

## 4. Quand on ne fait plus confiance à la géométrie

**Sans erreur.** Deux lignes non consultées peuvent toujours échanger leurs noms. Après 63 réponses, la coordonnée constante révèle la face puisque toute autre coordonnée prend chaque valeur au plus 32 fois. Il reste exactement un nom disponible.

**Une erreur, plan fixe.** Deux lignes peuvent échanger leurs étiquettes. La somme de leurs nombres de lectures doit atteindre trois pour toute paire. Si une ligne est ignorée toutes les autres exigent trois lectures. Sinon, au plus une ligne peut être lue une seule fois, d’où un minimum de 1 + 63 × 2 = 127. Ce plan suffit. Deux associations admissibles distinctes diffèrent sur au moins deux lignes, même si les faces diffèrent. Les transcriptions complètes sont donc à distance au moins trois.

**Une erreur, plan adaptatif.** Même avec 64 requêtes, au moins une ligne manque après 63 retours honnêtes. Échanger sa politique avec celle d’une autre ligne lue au plus une fois. Comme dans la preuve par préfixe, les deux histoires sont compatibles avec ces retours, puis avec la dernière réponse prise dans la seconde histoire. Il faut au moins 65 requêtes.

Interroger chaque ligne une fois. La seule colonne ayant une même valeur au moins 63 fois détermine la face. Si toutes les étiquettes sont distinctes dans la face, on a terminé. Si une réponse est hors de la face, lui attribuer le mot manquant. Sinon, une réponse est dupliquée. Relire l’une des deux lignes suffit à les départager, car l’erreur a déjà eu lieu. Le [contrôle](adaptation.py) énumère 8 128 corruptions possibles sur une face canonique, les autres s’en déduisent par symétrie. Il trouve [4 096 cas résolus en 64 requêtes et 4 032 en 65](audit.csv).

### Limites

Le codage dépend de la promesse de face complète, du nombre de bits et de l’accès à une politique entière. Les bornes adaptatives supposent au plus un retour corrompu au total. Une erreur de provenance systématiquement répétée par la source se situe hors de ce modèle. On ne suppose pas qu’une collection industrielle offre une telle structure, un tel oracle ou même la liste des textes d’apprentissage. Les arguments de géométrie et de codage ne sont assortis d’aucune revendication de priorité.
