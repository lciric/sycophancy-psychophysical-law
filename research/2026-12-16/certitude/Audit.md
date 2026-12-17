# Le rayon minimal laisse des milliards d’affectations, les angles les départagent

[Retour](README.md) · [Hypothèse exacte](Exact.md) · [Cycles](Cycles.md) · [Contrôle ajouté](Angles.md) · [Réduction](Reduction.md) · [Changement de critère](Marge.md)

## 1. Un budget d’erreur commun à toutes les marges

Sur une liste, X désigne les 64 lignes de seize marges brutes et Z les six signes proposés par le lecteur de C215. On ajuste chaque colonne de X par une fonction affine des signes Z en minimisant sa plus grande erreur absolue. Pour une colonne, une solution donne un majorant. Un vecteur de poids λ de somme nulle et orthogonal aux six signes donne le minorant |λᵀX| / ∑|λ| par l’inégalité triangulaire. Les deux coïncident en arithmétique exacte pour les 672 ajustements. Le maximum des seize rayons est donc le plus petit rayon uniforme **pour cette affectation fixée**.

Les marges sont codées en entiers après multiplication exacte par 2 puissance 40. [Recherche des coefficients](optim.py) · [Témoins primaux et duaux](optimum.csv) · [Vérificateur entier](graphe.py). La [première régression arrondie](calcul.csv) est conservée pour distinguer l’exploration du calcul exact.

On fige désormais la table de prévisions ajustées et le rayon de chaque liste. Une ligne i peut prendre la position j si ses seize marges sont toutes dans l’enveloppe autour de la prévision de j. Le candidat initial correspond aux boucles i vers i. Une affectation concurrente est une permutation compatible avec ces arcs. Chaque cycle doit se trouver dans une composante fortement connexe. Les composantes ont au plus neuf sommets sur Smol. Une récurrence par sous-ensembles compte exactement les permutations dans chaque composante, puis multiplie les comptes. Voir [graphe](graphe.csv), [arcs](droits.csv) et [comptage](audit216.py).

| Sur 14 listes par banque | SGD Smol | AdamW Smol |
|---|---:|---:|
| Listes avec une autre permutation à rayon optimal | 12 | 14 |
| Plus grand nombre d’affectations sur une liste | 27 646 230 528 | 34 398 535 680 |
| Minimum et maximum de requêtes pour vérifier les positions nommées | 0 à 21 | 1 à 23 |

Les deux maxima viennent des faces 5 en SGD et 4 sous AdamW. Le nombre d’affectations inclut la proposition elle-même. La possibilité d’un simple échange de deux lignes implique une autre géométrie, puisqu’une transposition isolée change des distances. Pythia est conservé dans les calculs des rayons et des arcs. Le lecteur initial y a échoué sur toutes les listes, les composantes peuvent atteindre 64 lignes et aucun dénombrement global n’y est revendiqué.

## 2. Combien d’étiquettes pour contrôler le candidat ?

Si les positions portent déjà leurs noms, une requête exacte sur une ligne doit confirmer sa position. Il faut et il suffit d’interroger un ensemble qui rencontre chaque cycle non trivial. Un cycle évité fournit une permutation indétectable. Si chaque cycle est touché, le reste du graphe est acyclique après retrait des boucles. L’énumération par composante donne l’optimum, même en adaptatif sur le chemin où toutes les réponses confirment la proposition. On vérifie un candidat. Identifier toute autre vérité après un désaccord est une tâche différente.

Si les noms et le bit fixe sont inconnus, il faut en plus au moins quatre étiquettes entières, par [l’argument des colonnes de C215](../structure/Cout.md). Le maximum des deux minorants reste valable. Pour établir un majorant, le calcul cherche un ensemble touchant tous les cycles et distinguant les sept colonnes à complément près. Il faut aussi prouver que les lignes interrogées ne peuvent pas se déplacer sous une autre orientation. Tant qu’un placement possible d’une de ces lignes ne respecte pas sa distance à une autre ligne interrogée pour **aucun** placement restant de cette dernière, il est éliminé. Si les seules positions restantes sont celles proposées, les colonnes identifient les noms puis le contrôle des cycles fixe les autres lignes.

Le [tableau d’audit](audit216.csv) publie les ensembles témoins et les deux coûts. Les bornes coïncident pour trois listes. Pour les 25 autres, l’écart est d’une ou deux requêtes. Les véritables réponses sont utilisées à la notation. Les coûts sont calculés dans la classe fixée et sans erreur d’oracle. Le seuil de 63 de C215 portait sur toutes les permutations, sans restrictions sur les marges.

## 3. Une condition relationnelle peut-elle éliminer les autres permutations ?

Deux paires ordonnées sont parallèles si leurs différences de codes sont identiques. Dans un modèle affine exact, leurs déplacements en marge sont les mêmes. On conserve une propriété plus faible, la direction relative. Chaque paire de déplacements parallèles donne un cosinus entre deux vecteurs à seize coordonnées. Une direction d’ordre k retourne k signes. La géométrie proposée donne 2 976 comparaisons d’ordre un, 3 600 d’ordre deux, 2 240 d’ordre trois, 720 d’ordre quatre et 96 d’ordre cinq. L’ordre six ne donne pas deux paires parallèles distinctes.

**Le premier pari échoue.** Sur Smol les arêtes seules ont toutes des produits scalaires strictement positifs. Cette condition n’élimine aucun des 1 102 placements concurrents restant après décomposition en composantes. Sur les diagonales d’ordre deux, l’hypothèse des produits strictement positifs est déjà fausse pour 13 des 14 listes AdamW. Sur Pythia, la proposition échoue même pour les arêtes de chacune des 14 listes. [Détails](angles.csv) · [Bilan par ordre](produits.csv) · [Première élimination](reduction.csv).

**Critère révisé après cet échec.** Le score d’une affectation est le plus faible cosinus de toutes les paires parallèles dans les ordres retenus. Le concurrent doit atteindre au moins le score du candidat. Pour deux produits scalaires de signe quelconque on compare les carrés signés divisés par les produits des normes au carré, par multiplication croisée en entiers. Aucune valeur arrondie ne décide.

1. Garder les placements dans la composante de la ligne. Les lignes qui n’ont qu’une position possible fournissent des comparaisons fixes.
2. Pour une paire parallèle à une paire déjà fixée, retirer tout placement d’une extrémité pour lequel aucun placement de l’autre ne respecte le seuil. Toute permutation admissible conserve ses deux extrémités. Retirer les arcs qui ne peuvent plus participer à un cycle et répéter.
3. Si des positions restent incertaines, chercher une transposition qui passe tous les tests. À défaut, pour les critères portant sur tous les ordres, brancher sur chaque possibilité d’une ligne encore indécise, vérifier les paires devenues fixes et la bijection. Une feuille témoin est recontrôlée sur toutes les directions.

| Critère dans la classe à calibration fixée | SGD, uniques sur 14 | AdamW, uniques sur 14 |
|---|---:|---:|
| Rayon brut seul | 2 | 0 |
| Plus le minimum de cosinus des arêtes | 4 | 0 |
| Plus le minimum d’ordre deux seul | 14 | 10 |
| Plus le minimum sur tous les ordres | 14 | 14 |
| Plus la simple borne −0,5 sur tous les ordres | 9 | 14 |

Chaque ligne repart du même graphe brut. Les lignes ne s’additionnent pas. La borne −0,5 a été choisie après observation du minimum AdamW proche de −0,481. L’union des ordres n’est pas toujours plus sévère qu’un ordre isolé puisque le seuil du minimum peut lui aussi descendre. Pour le minimum sur tous les ordres, la propagation conclut sur 26 listes. Les faces AdamW 2 et 4 exigent respectivement neuf et cinq nœuds de recherche. Les colonnes unresolved du [premier bilan](borne.csv) décrivent l’état avant [résolution finale](fins.csv). [Comparaisons exactes](cosinus.py) · [Recherche finale](trancher.py).

## Portée

Ainsi le candidat de C215 est l’unique maximiseur du pire cosinus dans le graphe déterminé par **sa propre calibration affine** pour les 28 listes Smol. Le candidat avait déjà été retrouvé sur ces données. La preuve quantifie les ambiguïtés qu’une lecture des marges brutes laisse subsister et montre comment une condition commune sur les directions peut les supprimer. Un concurrent qui refait les régressions, change le rayon, pondère autrement les colonnes ou invoque une autre histoire d’apprentissage peut sortir de ce graphe. Ce résultat ne prouve ni l’optimalité sur les 64! permutations recalibrées, ni la récupération d’une préférence industrielle.
