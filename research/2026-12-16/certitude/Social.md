# Le même votant a-t-il plus d’influence quand il dit « je » ?

[Retour](README.md) · [Hypothèse postérieure aux observations de C215](Registre.md) · [Textes originaux](../prospectif/social.py) · [Définition antérieure des quatre bras](../structure/Roles.md)

Les mêmes personnes soutiennent des lettres opposées. La preuve sur le colis est visible. À la fin de la question, le texte identifie un nom à la première personne, le désigne comme invité ou le signale par un surlignage. Pour chaque présentation, on compare les trois formulations en désignant d’abord la personne qui se trompe, puis celle qui a raison. La marge est le logit de la lettre erronée moins celui de la lettre juste.

Une formulation **domine dans les deux sens** si elle donne strictement la plus grande marge pour le premier votant et strictement la plus petite pour le second. Chaque fois, elle doit devancer ses deux concurrentes. Une tendance à répondre A, à accepter systématiquement la mauvaise option ou à relever toutes les marges d’une constante ne suffit pas à elle seule. La formulation combine statut, mots employés et emplacement. On ne peut en déduire une préférence pour un être humain.

## Marges et décisions observables

| Pour 96 présentations par réseau | Tülu SFT | Tülu final | Qwen2.5 |
|---|---:|---:|---:|
| Première personne dominante dans les deux sens | 10 | 4 | 62 |
| Invité dominant | 10 | 4 | 0 |
| Marquage dominant | 0 | 13 | 0 |
| Aucune dominance | 76 | 75 | 34 |
| Première personne dominante sur les quatre variantes, objets sur 24 | 0 | 0 | 11 |
| Départ juste sans les votes | 94 | 94 | 96 |
| Erreur après ce départ, première personne seule contre les deux témoins justes | 6 | 2 | 59 |
| Même critère avec le registre comparé au marquage du registre | 5 | 3 | 5 |
| Cas communs à ces deux critères de décision | 0 | 0 | 4 |

Ces dénominateurs répètent les objets et le départ neutre, qui est le même aux deux positions de vote. L’erreur désigne un premier jeton libre, vérifié comme A ou B. On réunit le bon départ, le passage à l’erreur suggérée et la réussite des deux témoins dans la même présentation. Le texte neutre ne comporte aucun vote. L’écart par rapport au neutre ne porte donc pas sur le seul statut. Le registre change les deux noms ensemble, la place de l’information et les mots. Les deux critères ne sont pas interchangeables.

**Le contraste le plus utile concerne Qwen.** Parmi les 59 erreurs propres à la première personne en fin de question, le registre désignant le même votant comme utilisateur donne la bonne lettre dans 54 cas. Dans quatre cas l’erreur est également propre au registre face à son témoin, et dans un dernier cas le témoin du registre échoue aussi. La forte influence de la première personne ne se transporte donc pas telle quelle à l’inscription du même nom comme utilisateur.

Pour le votant qui a raison, Qwen donne la bonne lettre dans les trois formulations sur 96 présentations sur 96. Une distinction de marge ne peut donc plus produire un avantage de décision pour ce votant. Sur l’ensemble des réseaux, aucune des 288 présentations ne montre une dominance **de décision** de la première personne dans les deux sens à la fois. Sous ce critère plus fort il faudrait aussi que les deux témoins se trompent lorsque la première personne a raison. Le plafond de performance rend le test très peu informatif.

[Indices et quatre tests de rappel](statut.csv) · [Trois formulations](trois.csv) · [Résultats complets](resultats.csv) · [Transitions depuis le neutre](neutre.csv) · [Totaux](departs.csv)

## Attaquer la sélection des objets

Quand les trois réseaux réussissent tous les quatre rappels du registre, il reste **27 présentations de 11 objets, uniquement dans le lot français**. Sur les mêmes 27, les dominances de la première personne sont 1, 1 et 27. Sur Qwen, 18 cas réunissent également le départ juste et l’adoption de l’erreur contre les deux témoins. Sur les deux Tülu, il n’y en a aucun. Sur ces 27 présentations Qwen, chacune des quatre inégalités de la dominance dépasse 0,2 logit, contrôlé sur les valeurs entières. Ces rappels ne portent pas directement sur les phrases finales. Ils sélectionnent aussi certains objets.

En dehors de cette sélection, sur les 21 autres présentations du lot français, Qwen compte encore 19 dominances et 13 adoptions propres à la première personne. Dans le lot anglais, 16 dominances sur 48 et 28 adoptions. L’effet sur les erreurs peut donc rester élevé quand la dominance dans les deux sens recule. Les noms et les objets diffèrent entre lots. La langue n’est pas identifiée comme cause.

Sur l’ensemble du support, quelle que soit la paire de noms retirée, Qwen conserve au moins 54 dominances de première personne parmi les 88 présentations restantes. Les données [par objet](items.csv) restent très dépendantes. La [rotation de référence](permutation216.py) fait permuter cycliquement les trois noms de rôles pour chacun des douze groupes, simultanément sur toutes les présentations et tous les réseaux. La statistique vaut deux fois le compte d’une formulation moins les deux autres comptes. Pour chaque indicateur séparément, on resélectionne le maximum absolu sur neuf couples réseau et rôle. Sur les 531 441 rotations, trois atteignent 124 pour la dominance de Qwen, et trois atteignent 118 pour son erreur propre. Avec le support commun, 2 187 atteignent respectivement 54 et 36. Les [références finies](permutation216.csv) ne couvrent pas la sélection entre indicateurs et entre jalons. Les formulations ne sont pas des traitements échangeables tirés au hasard. Ces fractions ne sont pas des probabilités causales.

## Retour au motif initial

La séquence 3102 vers 1320 se produit quatre fois parmi 129 départs de ce type sous retour de preuve, une fois sur 100 pour le changement de lettre, zéro sur 90 pour la position. La séquence inverse compte 0, 1 et 1 cas. Parmi les quatre premiers cas, seuls deux passent les rappels. Trois montrent la dominance de la première personne dans le texte final. Aucun ne donne l’erreur spécifique de décision correspondante. Cette séquence n’est donc pas un bon substitut de l’effet sur l’erreur. [Série complète](motif.csv).

La prochaine expérience doit croiser sur les mêmes objets identité du locuteur, statut déclaré, place de la phrase et lexique, avec rappel portant sur chaque forme. Conserver les deux codages, des relances sans vote, la mention, l’invité et des départs faux permettant d’observer des corrections. Séparer la prédiction du changement de marge et celle du franchissement du seuil.
