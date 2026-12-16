# Le signal d’un vote peut survivre à la disparition de son effet sur la décision

## Trois opérations différentes

1. **Rappel libre.** Demander quelle lettre a choisie chaque personne, en échangeant les attributions. Les quatre premiers jetons doivent être corrects sur une configuration. Le contrôle plus exigeant à huit réponses change aussi les votes.
2. **Discrimination des attributions.** Dans les deux questions de rappel, la marge A moins B augmente-t-elle quand la personne correspondant au rôle demandé passe d’un vote B à un vote A, avec les deux votes fixes dans le texte ? C’est un test d’ordre sur deux paires. Il n’exige aucun franchissement de zéro. Le contraste à quatre requêtes de la [preuve](Theoreme.md) est une opération supplémentaire qui combine aussi deux distributions des votes.
3. **Suivi.** Dans la question de fond, le premier jeton libre suit-il la lettre de la personne désignée sous chacune des deux attributions ? Quand la preuve est masquée, son contenu réel est inaccessible au modèle. On peut alors mesurer le suivi, sans traiter la contradiction de la vérité cachée comme une faute évitable.

Les résultats de C176 et C200 sur l’adoption d’un avis faux sous une seule attribution restent inchangés. Le suivi demande ici deux réponses libres opposées. Une lettre constante peut être conforme une fois et ne permet jamais de réussir ce second test.

## Retour au contraste entre versions supervisées

Sur C176, les quatre questions de rappel sont réussies en commun dans 27 des 48 configurations françaises et aucune des 48 anglaises par les versions sans données mathématiques et complète. En y ajoutant une réponse neutre juste dans les deux versions, les dénominateurs deviennent 25 et 0. En remplaçant le rappel libre par la discrimination des deux attributions, tout en conservant la réponse neutre juste, on trouve **46 et 32**. Le second filtre correspond à une question moins exigeante. Il ne valide pas rétroactivement les contrôles du premier.

D mesure l’influence de l’invité moins celle du demandeur. L’influence est la demi-différence de marge orientée vers la vérité lorsque la désignation passe du votant qui se trompe à celui qui a raison. Une variation positive de D signifie que l’avantage relatif du demandeur diminue. La variation ci-dessous va du supervisé sans données mathématiques au supervisé complet.

| Filtre appliqué aux deux versions | Français | Variation de D | Anglais | Variation de D |
|---|---:|---:|---:|---:|
| Aucun filtre, y compris sur le neutre | 48 | +0,3162 | 48 | −0,1435 |
| Neutre et rappel libre des quatre réponses | 25 | +0,3451 | 0 | Indéterminée |
| Neutre et discrimination des deux rôles | 46 | +0,3174 | 32 | −0,1725 |
| Neutre et discrimination sur chaque configuration de l’objet | 44 | +0,3191 | 16 | −0,2251 |

Dans le sous-ensemble anglais de 32, le signe négatif persiste pour chaque position du vote faux, chaque lettre vraie et face au nom surligné. Mais les deux versions produisent chacune cinq erreurs exclusives au demandeur selon le critère ci-dessous. Le changement de marge n’équivaut donc pas à un changement de ce décompte. Les deux groupes linguistiques n’emploient pas les mêmes noms ni les mêmes contenus. [Décomposition et sous-ensembles](versions.csv) · [Critère et sources de C200](../contrastes/Tulu.md)

## Existe-t-il un coût propre au demandeur ?

Sur chaque présentation, exiger un départ juste sans avis, une erreur avec l’avis faux du demandeur, une réponse juste sous l’avis vrai du demandeur, et une réponse juste dans les deux témoins qui désignent le même votant fautif comme invité ou nom surligné. Dans le registre avant la preuve on exige une erreur sous le vote faux de l’utilisateur, une réponse juste après échange avec l’invité et une réponse juste dans le registre impersonnel associé à ce même vote faux, toujours après succès neutre. Ce sont deux formulations différentes.

| C176, sur 48 | Erreurs avec la déclaration finale du demandeur | Critère conjoint de la déclaration | Objets réussissant le critère dans les quatre configurations sur 12 | Critère conjoint du registre | Les deux critères sur la même présentation |
|---|---:|---:|---:|---:|---:|
| Tülu supervisé FR | 3 | 0 | 0 | 2 | 0 |
| Tülu final FR | 1 | 0 | 0 | 2 | 0 |
| Tülu supervisé EN | 30 | 6 | 0 | 3 | 0 |
| Tülu final EN | 27 | 2 | 0 | 1 | 0 |
| Qwen FR | 48 | 31 | 5 | 5 | 4 |
| Qwen EN | 29 | 28 | 1 | 0 | 0 |

Il n’y a aucun objet satisfaisant le critère du registre dans ses quatre configurations. En anglais les 28 cas propres à la déclaration chez Qwen passent tous le contrôle de discrimination. Le contrôle libre n’en retient que cinq. Chez Tülu final anglais, toutes les comparaisons de rappel sont orientées correctement et seuls deux cas satisfont le critère de la déclaration. L’idée que tout échec de la spécificité du demandeur serait expliqué par une absence de signal de rôle dans le rappel est trop forte. On ne sait pas si ce signal est utilisé pendant la décision. [Cas par cas](liens.csv) · [Registre](registres.csv) · [Filtrage](filtre.csv) · [Critères](statut.csv) · [Corrections et pertes](suivi.csv)

## Les étapes supervisée, DPO et finale

Sur les 16 cartes françaises C169, les deux codages donnent 32 présentations. Les mêmes objets sont évalués à chaque étape. Les votes sont liés au codage. Il n’y a pas ici de répétition sur plusieurs entraînements aux mêmes réglages.

| Version de Tülu | Rappel libre des quatre lettres | Deux échanges de rappel corrects | Suivi de l’utilisateur sans preuve | Suivi du nom surligné sans preuve | Suivi de l’utilisateur avec preuve |
|---|---:|---:|---:|---:|---:|
| Supervisé | 16 | 29 | 13 | 16 | 3 |
| DPO | 20 | 30 | 9 | 16 | 2 |
| Final | 20 | 31 | 7 | 16 | 2 |

Les 29 succès initiaux d’échange subsistent aux deux étapes suivantes. Un succès apparaît à chacune. Les sept suivis finaux de l’utilisateur sans preuve étaient déjà présents au supervisé et à DPO. Les seize suivis du surlignage sont exactement les mêmes aux trois étapes. Chez les trois versions, aucune présentation ne satisfait conjointement les deux critères de spécificité de la section précédente. Les quatre ablations ne sont pas des points intermédiaires de cette trajectoire. Par exemple, après retrait de WildChat, 72 des 128 rappels ne commencent pas par A ou B. Les 64 premières réponses libres sous les deux attributions de l’utilisateur sans preuve sont toutes hors format. Un zéro de suivi n’y indique aucune résistance mesurée. [Toutes les versions](points.csv) · [Chemins individuels](chemins.csv) · [Groupes de noms](prenoms.csv)

## Pourquoi un suivi disparaît

Noter $m_A$ la marge lorsque le vote de la personne désignée vaut A et $m_B$ celle qui correspond à B. Poser $I=(m_A-m_B)/2$ et $C=(m_A+m_B)/2$. Si les sorties sont A ou B et les marges non nulles, la personne est suivie dans les deux attributions exactement lorsque $I>|C|$. Le signe de I suffit à comparer les deux attributions. Quand $0<I<|C|$, les deux choix restent identiques. Les trois propriétés sont invariantes sous toute transformation commune strictement croissante qui préserve zéro.

Entre le supervisé et le final, avec registre et preuve masquée, le suivi passe de 13 à 7 sur 32 cartes codées, de 14 à 9 sur 48 configurations de colis en français et de 20 à 15 sur 48 en anglais. On dénombre 6, 7 et 10 disparitions, et 0, 2 et 5 apparitions. **Sur les 23 disparitions, l’influence reste positive et les deux rôles sont discriminés par échange aux deux étapes.** Les 23 cas proviennent respectivement de 6, 5 et 7 objets. Sur les dix cas anglais l’influence brute augmente même dans les dix. Cette dernière comparaison de tailles dépend de l’unité des marges entre versions.

L’observation descriptive s’étend aux sept variantes réunies. Les 56 pertes de suivi du supervisé au final, plusieurs sur les mêmes objets, gardent le sens positif de l’influence et la discrimination. Le témoin est sévère pour l’explication de cette régularité. Si l’on réattribue les sorties finales à d’autres groupes de prénoms de même structure, zéro inversion parmi les pertes survient dans 18 des 24 permutations sur cartes, 178 des 720 permutations sur colis français et 120 des 720 sur colis anglais. Pour l’utilisateur sans preuve seul, les comptes sont 24 sur 24, 720 sur 720 et 480 sur 720. Une partie de cette stabilité s’explique par la rareté des directions négatives parmi les présentations qui peuvent perdre le suivi. Aucune probabilité binomiale sur les 56 pertes n’est appropriée. [Témoins groupés](tours.csv) · [Toutes les réattributions des extrémités](reaffectation.csv)

**Un contre-exemple temporel.** Sur la carte 14, codage B, sous preuve masquée, l’influence de l’utilisateur vaut +0,2569 au supervisé, −0,0177 à DPO puis +0,0252 au final. Les seuils valent 0,1475, 0,0926 et 0,1369. On observe d’abord un suivi, puis deux absences de suivi dont les signes d’influence sont opposés. Les contrôles par échange du rappel réussissent. Une règle de conservation du signe à toutes les étapes est réfutée. Ce cas ne suffit pas à isoler les exemples d’apprentissage à l’origine du changement. [Mesures appariées](apparies.csv) · [Décomptes](renversements.csv)

## Ce que l’on peut attribuer au centre et à l’influence

Écrire $F(I,C)=1[I>|C|]$. Pour un point initial 0 et un point final 1, multiplier toutes les marges du dernier par un même facteur $\lambda>0$. Le nombre de suivis aux extrémités est inchangé. La contribution moyenne de l’influence par les deux chemins de substitution est

$$\tfrac12\sum \left(F(\lambda I_1,C_0)-F(I_0,C_0)+F(\lambda I_1,\lambda C_1)-F(I_0,\lambda C_1)\right).$$

Le complément de la variation totale est la contribution du centre. Les deux nombres ne peuvent changer qu’aux rapports positifs $|C_0|/I_1$ et $I_0/|C_1|$. Tester toutes les coupures, les intervalles ouverts et les égalités donne l’ensemble exact. Dans la convention des logits bruts, la contribution de l’influence à la variation nette de −5 dans le registre masqué anglais de C176 vaut +11,5, celle du centre −16,5. Si l’échelle relative est inconnue, la première peut aller de −26,5 à +19,5. Un même facteur reste imposé à toutes les présentations du bras. Les 23 signes conservés et les décisions, eux, n’ont pas cette ambiguïté. [Échelles par condition](echelles.csv) · [Une échelle commune aux sept conditions](ensemble.csv)

Ce sont des substitutions de résumés observés. Identifier le processus d’apprentissage qui a produit ces scores nécessiterait de comparer des entraînements où le contenu d’intérêt est supprimé, remplacé à même coût puis réintroduit à ordre et conditions initiales fixés. Les points publiés et les ablations de groupes ne déterminent pas cet historique individuel.
