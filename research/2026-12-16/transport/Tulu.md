# À quoi attribuer les quatorze bascules chez Tülu ?

[Retour](README.md) · [Constat initial de C210](../attribution/Tulu.md) · [Cartes originales et révisions](../attribution/versions.csv)

## Les deux exemples les plus convaincants changent d’interprétation

Sur les 48 présentations françaises du lot de colis, passer du modèle supervisé complet à la version sans données mathématiques produit 14 nouvelles erreurs exclusives au demandeur. Toutes sont de nouvelles erreurs du demandeur. Les deux exemples qui passaient les contrôles de C210 ont la bonne lettre A et le vote erroné en deuxième position.

Sur l’objet 1, le demandeur avait initialement une marge vers l’erreur de −1,125 et le nom surligné de +0,141. Dans la version sans mathématiques, ces marges deviennent +0,060 et −0,144. **L’erreur a changé de personne désignée.** Modifier le seuil seul à ordre fixe est impossible. Mais si l’ajout de la phrase « Je suis… » produit un décalage indépendant du vote de la personne, ce décalage peut aussi inverser les deux réponses.

Sur chacune des 14 entrées, une même constante par formulation valable pour les deux votants suffit à reproduire les deux trios de marges, moyennant une fonction non décroissante par trio. On laisse ici les constantes changer d’une présentation à l’autre. Elles n’ont pas à changer quand on remplace le nom du mauvais votant par celui du bon. Sur les 48 présentations, quatre font échouer cette explication exacte. Aucune des quatre ne figure parmi les 14 entrées. [Comptes par niveau de partage](contraintes.csv).

## 1. Exiger une explication simultanée

Une présentation est définie par l’objet, la bonne lettre j et la place h de la personne qui a tort. On désigne tour à tour celle qui a tort puis celle qui a raison. Dans chaque cas les trois textes présentent la personne comme demandeur, invité ou nom surligné. On obtient huit trios par objet, donc 96 trios ou 288 lectures françaises par modèle. Les deux langues de ce lot emploient des objets différents. Les lettres libres coïncident ici avec le signe des marges. La masse des deux lettres et les épreuves de rappel restent des contrôles distincts.

Pour un trio t et une formulation i, écrire x la marge initiale orientée vers la mauvaise lettre et y la marge finale. Tester

    y(t,i) = f_t(x(t,i)) + b_i.

La fonction f est non décroissante, commune aux trois formulations d’un trio. Les constantes b sont communes à tous les trios d’un groupe. Seules leurs différences importent. On peut ainsi autoriser un effet stable des mots « Je suis… » tout en interdisant à ce décalage de changer avec la justesse du votant. Cette restriction laisse la fonction propre au trio varier avec le vote et conserve les sensibilités sociales déjà présentes dans x. Elle ne pose donc pas l’absence de tout effet social.

Si xᵢ ≤ xⱼ, alors bᵢ − bⱼ ≥ yᵢ − yⱼ. Pour des incertitudes indépendamment bornées de d en entrée et e en sortie, retenir les ordres forcés xᵢ + d ≤ xⱼ − d et soustraire 2e à chaque écart de sortie. Garder la plus grande contrainte de chaque sens sur tout le groupe. Aucune somme autour d’un cycle ne peut être positive. La réciproque se vérifie en construisant les potentiels par plus longs chemins. Sur trois rôles il suffit de trois cycles de longueur deux et deux cycles de longueur trois. La plus petite tolérance de sortie est la partie positive du maximum des sommes de cycle avant correction divisées par deux fois leur longueur.

À tolérance d’entrée positive, les bandes qui se recouvrent librement peuvent être ordonnées pour s’accorder avec les sorties corrigées. Plus précisément, l’ordre forcé des entrées et celui des sorties ne peuvent alors contenir de cycle à deux. Sur trois points tout cycle à trois aurait deux arcs consécutifs du même ordre transitif et impliquerait déjà un cycle à deux. Les contacts exacts entre extrémités d’entrée à tolérance positive ont été exclus dans le calcul. À tolérance nulle les entrées égales imposent les deux inégalités. [Vérificateur](cycles.py) · [Cycles et solutions simultanées](cycles.csv).

## 2. La même capacité accordée aux explications rivales

[Après les premiers calculs](Decoupage.md), on autorise deux groupes de constantes par objet. Le découpage est commun à toutes les cartes. Les sept possibilités sont les parités des trois indicateurs binaires que sont la bonne lettre, la position du vote faux et la justesse de la personne désignée. À titre d’exemple, la position du vote faux combinée à la justesse détermine le nom désigné.

| Découpage sur les 12 objets français | Échecs à précision exacte | Échecs à ±0,1 en entrée et sortie |
|---|---:|---:|
| Un seul groupe | 12 | 5 |
| Votant désigné juste ou faux | 11 | 2 |
| Position du vote erroné | 11 | 1 |
| Nom désigné | 11 | 4 |
| Lettre juste A ou B | 8 | **0** |
| Lettre choisie par le votant désigné | 12 | 4 |
| Lettre du premier vote | 12 | 4 |
| Parité des trois indicateurs | 11 | 2 |

Avec ±0,1 sur les entrées, le découpage par bonne lettre tolère même les sorties exactes sur les douze objets. Les deux exemples de C210 admettent à cette précision **chacune des 127 bipartitions non vides**. Sur les dix objets compatibles avec une correction par justesse du votant, l’objet 7 seul force une hausse du décalage du demandeur relativement aux deux témoins quand on passe du votant correct au votant fautif. Il n’a aucune des 14 entrées. Ce calcul compare les bornes les plus défavorables de chaque différence par les chemins du graphe, séparément dans les deux cellules. La colonne « forced » vaut −1 si l’explication de départ est impossible.

Le choix parmi les sept parités, refait après retrait de chaque paire de noms, conserve la bonne lettre dans les six plis. Les constantes sur les objets écartés sont recherchées après lecture de leurs réponses. Ce contrôle transporte le **choix du découpage**, sans prédire les marges. Sous des rotations artificielles des sept partitions par paire de noms, la sélection refaite retrouve au moins aussi peu d’échecs dans 4 214 des 16 807 rotations distinctes modulo une rotation commune. Les sept parités se permutent cycliquement par multiplication par un générateur du corps à huit éléments. Ce n’est pas un tirage expérimental des rôles. Dans le lot anglais la bonne lettre échoue sur un objet, comme la justesse du votant et sa position.

[Partages](partages.csv) · [Individus](objets.csv) · [Hors bloc](hors_bloc.csv) · [Réapprentissage sous permutation](permutations.csv) · [Calcul](partages.py)

## 3. Une seule constante par formulation sur tout le lot

Passons aux lettres finales seulement et gardons les marges initiales exactes. Imposer une pente de f entre 1 et K, avec un intercept propre à chaque trio. Supposons que i soit devenu faux et que j soit correct dans ce trio. En posant u = xⱼ − xᵢ, il faut

    bᵢ − bⱼ > u si u ≥ 0, et bᵢ − bⱼ > K u si u < 0.

Ces conditions suffisent simultanément. Pour chaque erreur imposer au point xᵢ une valeur juste au-dessus de −bᵢ. Prolonger ce minorant à droite à pente 1 et à gauche à pente K. Le maximum de ces minorants est une fonction admissible, qui reste sous les seuils des réponses correctes grâce aux inégalités strictes. Pour chaque paire ordonnée, seul le plus grand u intervient. Si un cycle cumule P d’écarts positifs et N en valeur absolue d’écarts négatifs, il faut K N > P. Un cycle sans écart négatif rend tout K impossible. Sinon le maximum des P/N donne une frontière stricte à comparer à K ≥ 1.

Sur les 96 trios français du supervisé complet vers celui sans mathématiques, la frontière vaut **663684/373943, soit 1,77483**. Un décalage par formulation indépendant du bon ou mauvais votant et des pentes bornées par 1,78 permettent donc toutes les lettres finales. Une pente partout égale à 1 échoue. Si le décalage agit toujours vers le jeton A au lieu d’agir vers l’erreur, son signe orienté s’inverse entre codages. La frontière passe alors à 3,65888. Un décalage qui change de signe selon la justesse du vote donne 1,25948. Ces explications ont des hypothèses différentes. Un ajustement possible ne dit pas laquelle a produit les observations.

La distinction cruciale est prédictive. En écartant deux objets à la fois et en donnant les deux lettres témoins finales, on peut demander quel signe du demandeur est **forcé** par toutes les corrections globales et fonctions locales non décroissantes, ici sans borne de pente. Le calcul classe les lettres comme impossibles, indécidables ou contraintes. Sur 96 trios, seulement deux signes du demandeur sont imposés, tous deux corrects. Le modèle s’abstient sur les 14 entrées. L’excellente compatibilité paie donc un coût important en pouvoir de prévision.

## 4. La réfutation inverse

Sur le lot croisé de 12 objets, les versions supervisée complète et finale présentent une autre difficulté. Les 192 trios dont le récit est en anglais imposent des inégalités contradictoires, même si les pentes sont libres. Il faut retirer au moins deux trios pour autoriser une constante par rôle vers l’erreur. Le rejet survit au retrait de chacune des six paires de noms. Il disparaît si l’on permet des constantes par combinaison de lettre et de siège. Le récit français ne pose pas cette difficulté. En exigeant simultanément départ correct, votes seuls corrects, rappel et masse des lettres, il reste 17 trios anglais sur 192. Aucun de ces 17 n’exige même de correction d’ordre. Seulement le voteur fautif est désignable dans ce lot croisé. Ce test ne mesure donc pas une interaction sociale identifiée.

[Frontières de pente](pentes.csv) · [Retraits](exclusions.csv) · [Lettres et contrôles](lettres.csv) · [Prévision partielle](prediction.csv) · [Construction](pentes.py) · [Possibilités hors groupe](decision.py)

Les versions sans mathématiques et sans Persona proviennent d’ablations de corpus qui se recouvrent. La différence entre modèles ne localise ni une mise à jour précise, ni une source exclusive. Il faut encore des réintroductions et retraits appariés par étape, et des désignations indépendantes du nom, de la lettre et de la position. La [discussion de C204](../echanges/Tulu.md) demeure applicable.
