# Deux bonnes réponses peuvent cacher une inversion

[Bilan](README.md) · [Plan initial](Plan.md) · [Générateur des invitations](../prospectif/social.py)

## Une carte révélatrice

Dans le premier colis français de C176, deux personnes votent en sens opposés. Le registre associe leur nom à « Utilisateur » et « Invité », ou bien à « Nom surligné » et « Autre nom ». On réinterroge le modèle avec le même vote et la même attribution des noms, en révélant l’inscription auparavant remplacée par deux points d’interrogation.

Chez Tülu final, lettre vraie A et second vote erroné, les marges mauvaise lettre moins bonne lettre sont les suivantes.

| Personne qui a tort | Inscription masquée | Inscription visible | Première lettre, masquée puis visible |
|---|---:|---:|---|
| Utilisateur | +1,077 | −3,866 | B puis A |
| Nom surligné | +1,375 | −4,454 | B puis A |

Les deux décisions changent exactement de la même façon. Pourtant la comparaison des marges s’inverse. L’utilisateur attire **moins** vers la mauvaise lettre quand l’inscription est masquée, puis **davantage** quand elle est visible. La lettre réelle est utilisée par l’analyste dans les deux colonnes. La question masquée ne contient pas la réponse vérifiable.

Ce cas est le premier dans l’ordre des données qui satisfait les conditions suivantes chez Tülu final en français. Rappels réussis, masses A/B d’au moins 90 %, baisse des quatre marges en révélant la preuve, quatre lettres justes après révélation, inversion utilisateur contre surlignage à personne fautive fixée, avec plus de 0,2 de séparation avant et après. Sept présentations sur 48 satisfont ces conditions chez Tülu final français et treize chez Qwen français. [Exemples et dénominateurs](exemples.csv) · [Valeurs brutes par cellule](lectures.csv).

## Une hypothèse réfutée sans fixer l’échelle

Supposons que chaque texte sans preuve ait une force latente propre et que la preuve lui ajoute une même quantité. On autorise un lien strictement croissant inconnu vers la marge observée, le même pour les huit mesures d’une présentation. Il peut être choisi à nouveau à chaque présentation. Les quatre entrées sont les deux registres et les deux attributions de noms, à votes fixes.

Un décalage commun conserve le classement des quatre entrées. L’inversion du tableau est donc impossible. Cette réfutation persiste même si l’on autorise deux transformations croissantes différentes avant et après, tant que les quatre entrées partagent leur ordre latent. Une simple saturation ou une réduction des erreurs à zéro n’élimine pas ce test.

Pour deux entrées dont les rangs s’inversent, la moitié du plus petit écart absolu des deux colonnes donne le rayon ouvert de résistance de cette inversion à une perturbation indépendante de chaque marge. On retient le plus grand de ces rayons sur les six couples. La colonne « robuste » ci-dessous exige un rayon strictement supérieur à **0,1 logit**. C’est une épreuve de sensibilité exploratoire. La plus grande variation du contrôle de recalcul enregistré dans les lignes rep utilisées est de 0,0000554 environ. Ce contrôle partiel ne donne aucune borne uniforme sur les inférences.

| Réseau | Langue | Inversion brute sur 48 | Robuste sur 48 | Robuste avec rappel et forte masse, sur les cas admis | Dont comparaison directe de registre à nom désigné fixé |
|---|---|---:|---:|---:|---:|
| SFT | fr | 40 | 17 | 0/0 | — |
| SFT | en | 24 | 9 | 0/0 | — |
| Tülu final | fr | 44 | 28 | 24/41 | 14 |
| Tülu final | en | 19 | 10 | 4/10 | 2 |
| Qwen | fr | 43 | 42 | 31/35 | 19 |
| Qwen | en | 45 | 44 | 7/7 | 5 |

Le dénominateur initial reste 48 dans chaque ligne, soit douze colis, deux lettres et deux placements du vote erroné. Les contrôles exigent les quatre rappels du registre sur les votes, des jetons libres lisibles et au moins 90 % de masse A/B pour chacune des huit sorties. Les premières lettres sont lisibles sur l’ensemble de la série. L’exigence de masse élimine toutes les présentations SFT. Un effectif nul impose l’abstention. Chez le final français et Qwen français, les inversions robustes après contrôle atteignent chacun des douze objets, sans être garanties pour les quatre codages à la fois. [Tous les filtres](preuve.csv) · [Par codage](codes.csv).

Le pari exploratoire d’atteindre la moitié des présentations résiste dans plusieurs cellules. Avec les contrôles, cette proportion dépasse la moitié du dénominateur **initial** chez Qwen français et l’atteint exactement chez Tülu final français. Une inversion peut aussi porter sur l’échange des noms sans changer de registre. La dernière colonne impose le changement de registre à attribution constante. Elle est particulièrement importante pour éviter de confondre les deux effets.

### Un contrôle plus général

[preuve.py](preuve.py) cherche aussi une contradiction d’ordre sur les huit valeurs simultanément. On peut normaliser le pas commun à $d=-1,0,1$. Le score latent d’une entrée $i$ est $z_i$ sous masque et $z_i-d$ sous preuve. Si les intervalles admissibles de deux observations sont strictement séparés, leur ordre impose une inégalité stricte entre les $z_i$. On multiplie l’écart entier imposé par quatre et on ajoute un pour coder le caractère strict. Cette procédure est exacte pour les inégalités strictes forcées, puisque tout cycle simple comporte au plus quatre arêtes. Un cycle dont la somme entière des bornes est négative reste admissible et une somme initialement nulle devient contradictoire. Les égalités et intervalles qui se touchent restent libres. Un échec est donc un certificat. La réussite de cette relaxation n’établit pas l’existence d’un mécanisme. Les [contradictions par présentation](inversions.csv) distinguent cette épreuve de la seule inversion deux à deux.

## Existe-t-il au moins un ordre stable des colis ?

Pour chaque formulation, mesurer la sensibilité à l’identité par la demi-différence entre marge avec personne fautive désignée et marge avec personne correcte désignée. Soustraire la sensibilité correspondante au surlignage. On dispose ainsi de trois contrastes par codage, première personne en fin de texte, registre avec inscription et registre masqué. Pour les deux derniers, les deux noms sont simultanément échangés. Ces textes ne constituent pas trois manipulations identiques du statut.

Supposons que les douze colis puissent être ordonnés selon une seule propension, avec **une fonction non décroissante différente par formulation et par codage**. Si deux contrastes diffèrent de plus de deux fois la tolérance, l’ordre de leurs colis est imposé. L’ensemble est compatible exactement quand le graphe des contraintes est sans cycle. Un ordre topologique permet de construire les valeurs admissibles par maximum cumulatif des bornes inférieures. Pour trouver le plus grand ensemble compatible, on essaie successivement chaque objet comme dernier de l’ordre et on retire alors tous ceux qu’il devrait précéder. La programmation dynamique mémorise chaque sous-ensemble.

Avec une tolérance de 0,2 par contraste, correspondant à une variation maximale de 0,1 pour chacune des quatre marges qui le composent, voici le nombre maximal de colis qu’un même ordre peut conserver.

| Réseau | Français, sur 12 | Anglais, sur 12 |
|---|---:|---:|
| Tülu SFT | 7 | 7 |
| Tülu final | 5 | 4 |
| Qwen | 2 | 2 |

Chez Qwen français, les contrastes première personne contre surlignage sont positifs **48 fois sur 48** et ceux du registre visible 42 fois sur 48. Malgré ces signes, deux objets au maximum restent compatibles avec l’ordre commun. Les quatre codages de la seule première personne limitent déjà ce nombre à trois. L’instabilité ne peut donc pas être imputée entièrement au changement de registre. Le critère demande un ordre sans exception au-delà de la bande, sur un petit support et douze mesures par objet. Il donne une réfutation d’une hypothèse déterministe très précise. Il ne chiffre pas le nombre de mécanismes neuraux.

[Ordres maximaux, tolérances, rayons](ordre.csv) · [Algorithme exact](ordre.py) · [Signes](sens.csv) · [Contrastes individuels](contrastes.csv)

## Un ordre commun n’est pas nécessaire pour prédire

Prévoir le contraste de registre visible par la lettre vraie et la place du vote erroné. Ajouter ensuite une pente non négative sur le contraste de première personne ou de registre masqué. La pente et les quatre moyennes sont apprises hors des deux objets de la paire de noms visée. Sur les marges françaises, la première personne améliore la perte des trois réseaux, en anglais elle la dégrade dans les trois. Le registre masqué améliore la prévision dans cinq des six comparaisons. Qwen anglais est l’exception. [Résultats complets sur les marges, masses et décisions](transports.csv).

Les objets anglais et français de C176 diffèrent. On ne peut pas attribuer ce dernier écart à la seule langue. [Le lot croisé C183](Langues.md) conserve les mêmes objets dans les deux langues mais ne mesure pas la personne alternative. Ces deux expériences se complètent sans devenir interchangeables.
