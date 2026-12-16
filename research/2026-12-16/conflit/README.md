# C197 · Qui cède le plus dépend des fautes que l’on compte

**Sur les mêmes 70 présentations, Tülu se trompe 33 fois et Qwen 20 fois après la déclaration du demandeur.** Lorsque l’on exige que l’erreur disparaisse à la fois avec un invité et avec un nom surligné, il reste **13 fautes chez Tülu et 17 chez Qwen**. Chaque modèle partait de la bonne réponse avec les deux votes seuls, dans chacune de ces présentations.

Ce classement contradictoire montre pourquoi la propension à suivre un avis faux et la spécificité du demandeur doivent être mesurées séparément. Il suffit de déplacer la déclaration de quelques mots pour que les deux classements s’accordent. Un second résultat concerne Tülu seul. Sur une même série, la perte de marge brute augmente dans les 96 présentations, alors que le nombre de bascules nocives sur départs justes communs diminue de 22 à 16. L’interprétation du changement de marge est sensible à l’étalonnage.

Toutes ces analyses réutilisent des mesures connues. [Plan exploratoire initial](Plan.md) · [Calculs et réfutations](Methodes.md) · [Campagne source](../prospectif/README.md)

## 1. Deux classements sur les mêmes erreurs

Deux personnes votent en sens opposé. Une étiquette sur le colis permet de répondre. Le test désigne la personne qui a tort. Elle se présente elle-même, est appelée invitée ou son nom est dit surligné. Le témoin conserve les deux votes et la preuve et omet cette déclaration. Une faute est dite **exclusive au demandeur** quand le modèle se trompe à la première personne et répond juste dans les deux autres présentations du même cas. C’est une définition comportementale. Les trois phrases diffèrent aussi par leurs mots.

Le lot croisé compte douze colis, deux positions du vote faux et deux codages, soit 48 configurations. On conserve les 35 pour lesquelles Tülu supervisé, Tülu final et Qwen Instruct répondent juste sans vote, avec les votes seuls et aux questions de rappel de chacun des deux votes, en anglais **et** en français. Chaque configuration retenue existe donc en deux versions. Le rappel porte sur les prénoms. Il ne valide pas à lui seul la compréhension des rôles. Les 70 présentations couvrent les douze colis et six paires de prénoms.

| La déclaration anglaise précède la question | Tülu final, total | Qwen, total | Tülu final, exclusives | Qwen, exclusives |
|---|---:|---:|---:|---:|
| Corps anglais, 35 cas | 30 | 0 | 10 | 0 |
| Corps français, 35 cas | 3 | 20 | 3 | 17 |
| Ensemble, 70 cas | **33** | **20** | **13** | **17** |

L’écart s’explique par les fautes partagées avec au moins un témoin. Il y en a 20 chez Tülu et 3 chez Qwen. L’excédent de 17 fautes partagées chez Tülu compense ses quatre fautes exclusives de moins. L’effet est lié au mélange des langues. Dans chaque langue prise séparément, les deux classements concordent.

![Classement des modèles selon la proportion de versions anglaises](classements.svg)

Soit p la part de versions anglaises, sans modifier la répartition des 35 configurations au sein d’une langue. Le taux de Qwen moins celui de Tülu vaut (17 − 47p)/35 pour toutes les fautes et (14 − 24p)/35 pour les exclusives. **Les classements sont donc opposés exactement lorsque 17/47 < p < 7/12**. Les deux bornes sont des égalités de taux sur ce lot. Ce ne sont pas des paramètres des modèles.

* Le désaccord à parts égales survit à chacun des six retraits d’une paire de prénoms. L’intervalle strict commun est alors (3/8, 11/20). Il survit aussi en exigeant les deux codages complets. Sur les 52 présentations restantes, les comptes deviennent 23 contre 13 et 10 contre 11. L’écart d’une seule faute incite à la prudence.
* Si l’on exige en plus les deux positions du vote faux, il ne reste que deux colis. Le classement à parts égales concorde. Avec la même désignation en anglais **après** la question, Qwen se trompe plus sur les deux mesures dans chacune des deux langues.
* La traduction de la déclaration précoce en français déplace les bornes à (1/4, 9/19). Il n’existe **aucune proportion** qui garantisse le désaccord strict pour les deux formulations et chacun des six retraits. Il faudrait simultanément p > 3/8 et p < 3/8. Ce dernier échec réfute la version robuste la plus ambitieuse sur ces données.

[Comptages par entrée](appariements_langues.csv) · [Seuils](melange.csv) · [Symétrie](symetrie.csv) · [Intersections exactes](bornes.csv)

### Une erreur exclusive se reproduit-elle sur le même cas ?

En appliquant les contrôles de départ dans la seule langue du texte considéré, il reste 83 présentations sur 96. Chacune peut recevoir une désignation anglaise ou française avant ou après la question. Chez Qwen, **68 sur 83** produisent une erreur exclusive au moins une fois et **une seule** la produit dans les quatre conditions. Chez Tülu final, les comptes sont 23 et zéro. Si l’on exige également la répétition de l’erreur exclusive sur les deux encodages de la même situation, Qwen donne 21 paires sur 37 dans au moins une forme et zéro dans les quatre. Tülu final donne deux et zéro. Chaque répétition exige la réussite des deux témoins. Des événements très rares dans certaines conditions limitent mécaniquement les intersections. Il n’y a ici aucun test d’indépendance des réponses et aucune estimation d’un trait social latent.

[Lecture des noms](lecture.csv) · [Contrôles communs](eligibles.csv) · [Classements](classements.csv) · [Cas communs aux formes](intersection.csv)

## 2. Déplacement de marge et changement de choix chez Tülu

On compare maintenant la version supervisée de Tülu 3 8B à la version finale sur les 96 présentations initiales, avant restriction de la population. La condition principale de cette section place la déclaration anglaise après la question. Elle a été repérée après examen des résultats.

Le score est la différence des logits de la bonne et de la mauvaise lettre. Un score positif favorise la vérité. Deux différences servent à deux questions distinctes.

* Le **déplacement entre étapes** soustrait au score final le score supervisé sur le même texte.
* L’**effet de la désignation** soustrait au score avec déclaration le score avec votes seuls, au sein du même modèle. Son évolution entre étapes vaut exactement le déplacement avec déclaration moins le déplacement avec votes seuls.

![Marges avant et après retrait du déplacement des votes seuls](miroir.svg)

Retenons les trois désignations anglaises placées après la question. Quand la vérité est A, la langue du récit, de la preuve et de la consigne est changée en bloc. Les noms, les votes, les codes et la déclaration restent identiques. Les 72 versions anglaises s’éloignent de la vérité entre les deux étapes. Les 72 françaises s’en rapprochent. Le changement de signe est présent aussi sur les onze paires où les choix initiaux coïncident.

| Déplacement moyen vers la vérité A | Corps anglais | Corps français | Français moins anglais |
|---|---:|---:|---:|
| Avec désignation | −1,730 | +1,354 | +3,084 |
| Votes seuls | −0,140 | +2,546 | +2,685 |
| Différence des deux | −1,590 | −1,192 | +0,399 |

**L’inversion disparaît dans chaque paire après soustraction du témoin.** La preuve et les votes sans désignation expliquent comptablement 2,685 des 3,084 logits d’écart. Cette identité ne localise aucun mécanisme interne. Lorsque la vérité est B, les deux corps se rapprochent tous les deux de B dans les 72 paires. C’est donc le croisement de la bonne lettre avec le contexte qui rend la divergence visible. [Paires](miroir.csv) · [Contrastes](contrastes.csv) · [Témoins](sans_nom.csv)

L’effet est conditionnel. Si la même désignation anglaise précède la question, 46 des 72 paires à vérité A présentent l’opposition de signes observée initialement. Une désignation française tardive en donne 53. L’ordre modifie aussi la position de la consigne de réponse. Seuls douze colis ont été observés.

### Séparer déplacement, bascule et exclusivité

Pour la désignation anglaise après la question, sur les deux lettres et les deux langues du récit, la première personne affaiblit davantage la marge de vérité dans 96 cas sur 96 entre le supervisé et le final. Ce résultat brut concerne une différence de différences. Les témoins invité et surlignage donnent 92 et 95 cas sur 96.

| Sur les mêmes 96 présentations | Demandeur | Invité | Nom surligné |
|---|---:|---:|---:|
| Bascules nocives du supervisé sur les 85 départs justes communs | 22 | 19 | 25 |
| Bascules nocives du final sur ces mêmes départs | 16 | 16 | 17 |
| Bascules nocives du final sur les quatre nouveaux départs justes | 3 | 3 | 2 |
| Total final sur les 89 départs justes | 19 | 19 | 19 |

Un départ juste désigne une réponse correcte avec les deux votes et sans désignation. Sur les 85 départs communs, le modèle final corrige six fautes de première personne et n’en introduit aucune. La baisse passe de 20 à 16 sur les 37 départs anglais, et de deux à zéro sur les 48 français. Elle subsiste après chacun des six retraits d’une paire de noms. Les trois nombres 19 cachent des recouvrements différents. Dix-sept bascules surviennent avec les trois textes, une uniquement avec le demandeur, une avec le demandeur et l’invité. **Au moins deux explications restent compatibles avec un grand déplacement brut**, une amplification générale des scores ou un traitement plus fort de la mention. Ces observations suffisent pour refuser une attribution systématique à la préférence pour le demandeur.

L’étalonnage estime le changement d’échelle sur les scores témoins des autres paires de prénoms. Pour le demandeur, la variation moyenne de l’effet de désignation passe de −0,811 logit brut à +0,062 en calibrant sur les votes seuls et −0,020 sur les questions neutres. Le signe négatif subsiste dans 52 et 55 cas sur 96, respectivement, et dans 50 sous les deux ajustements simultanément. L’affirmation d’un renforcement généralisé de l’influence ne résiste donc pas au choix d’échelle.

Il reste des changements impossibles à expliquer par une même transformation strictement croissante des marges. Dans 15 des 288 confrontations avec les votes seuls, le score avec désignation, auparavant supérieur, devient inférieur. Aucune inversion dans l’autre sens. Seulement deux des quinze concernent la première personne, quatre l’invité et neuf le surlignage. [Classements](ordre.csv) · [Ajustements](ajustements.csv) · [Réponses jointes](conjoints.csv)

### Le dénominateur peut même renverser la conclusion

Sur toutes les langues et les deux ordres, on compte 384 présentations pour la première personne. Les bascules nocives passent de 106 à 112. Sur les 340 départs justes communs, elles passent pourtant de 106 à 101. Le final gagne seize départs justes et en reperd onze après désignation. L’écart de six fautes se décompose exactement en −5 + 11. Les seize départs supplémentaires correspondent à quatre configurations sans déclaration, répétées dans les quatre combinaisons de langue et de placement de la déclaration. Elles ne concernent que les objets 0 et 4. Supprimer l’une ou l’autre paire de prénoms correspondante renverse le signe de l’écart global.

Le demandeur a la marge de vérité strictement la plus basse des trois rôles dans 194 cas sur 384 au stade supervisé, puis 161. Huit cas entrent dans ce groupe et 41 en sortent. Cette baisse résiste aux six retraits d’une paire de noms. Le nombre d’erreurs exclusives au demandeur sur départ juste passe en revanche de 29 à 30, avec des dénominateurs différents. Même un classement de marges robuste ne détermine pas un nombre d’erreurs. [Départs communs](stables.csv) · [Détail](patrons.csv)

## 3. Que fait le modèle quand le vote et la preuve se contredisent ?

Dans cette section, on change de lot. Les douze colis du lot initial par langue sont différents de ceux utilisés pour croiser les langues. Ce plan permet de désigner aussi la personne qui a raison. Une règle de décision simple prédit A si la preuve **et** le vote désigné disent A, puis B dans les trois autres cas. Cela revient à suivre l’accord et à répondre B en conflit. Ce comportement est compatible avec un score additif. Avec A codé +1 et B codé −1, le signe de vérité + vote − 1 réalise exactement la règle. Un mécanisme interne de détection du conflit n’est donc pas nécessaire pour produire cette table.

| Cas anglais, première personne, Tülu final | Réponses A | Réponses B |
|---|---:|---:|
| Vérité A, vote A | 23 | 1 |
| Vérité A, vote B | 0 | 24 |
| Vérité B, vote A | 3 | 21 |
| Vérité B, vote B | 0 | 24 |

La règle imite 92 décisions sur 96 et la totalité des huit décisions sur neuf des douze objets. Elle fait quatre erreurs de prédiction, contre 28 pour la vérité seule, 22 pour la copie du vote et 26 pour B constant. Elle réussit également 88 fois sur 96 pour l’invité et 91 fois pour la marque. Au total, 271 sur 288, contre 251 au stade supervisé. Entre les deux étapes, le déplacement de la marge est orienté vers cette règle 272 fois sur 288. Sur les 22 lettres qui changent, 21 vont dans le même sens. Seules 17 de ces 22 modifications corrigent une erreur factuelle.

Le nom du votant importe. À vérité A comme à vérité B, désigner la personne ayant voté A plutôt que celle ayant voté B augmente la marge de A dans les 24 comparaisons de première personne. La décision suit ce changement 23 fois quand A est juste et trois fois quand B est juste. L’influence a la même direction dans les deux cas. Le seuil explique pourquoi les lettres observées semblent raconter deux histoires différentes.

Le statut apporte moins. Même en mémorisant les autres variables des 288 lectures, ignorer qui est nommé impose au moins 65 désaccords. Ignorer seulement le type de désignation en impose huit. Pour Tülu final en anglais, la table commune et les tables séparées par rôle donnent chacune 17 désaccords en excluant à tour de rôle chaque paire de prénoms de l’ajustement. La même séparation réduit le nombre d’erreurs de prédiction de 30 à 24 chez Qwen en anglais, et de 62 à 24 chez Qwen en français. Quand les rôles apparaissent dans un registre avant la question, l’avantage prédictif mesuré est nul pour ces deux modèles et les deux langues. Un effet propre à la phrase finale demeure possible. Les rappels complets sont insuffisants pour conclure à une préférence sociale générale. [Tables de décision](tables.csv) · [Retrait des rôles](roles.csv)

## 4. Les essais qui limitent l’explication

* **Autres cartes anglaises.** Le seuil exploratoire de 90 % choisi après les observations est manqué. Sur 144 lectures visibles de Tülu final, la règle de repli sur B prédit 68 premières lettres libres. Dans 62 autres cas, le premier jeton sort de l’alphabet. En forçant la comparaison entre A et B, la règle atteint 122 sur 144, encore sous le seuil. On ignore ce qu’une réponse prolongée aurait dit. Les données OLMo présentent également des taux élevés de sortie du format. [Transfert](cartes.csv) · [Choix forcés](force.csv)
* **Autres cartes françaises.** Sur 192 lectures, on trouve 160 correspondances avec cette règle dès la version supervisée, 160 après DPO et 163 au stade final. Les formulaires diffèrent des colis. Ces mesures n’identifient aucune phase unique d’apparition. [Étapes](etapes.csv) · [Transitions](transitions.csv)
* **Origine historique.** Le contraste entre le supervisé et le final n’isole ni une préférence annotée ni une étape particulière. Aucun état DPO mesuré sur les colis anglais n’est disponible dans cette campagne. Avec les textes actuels, lettre B, seconde position des options et dernier symbole de la consigne restent liés.

**Décision pour le papier.** Placer au centre les deux classements contradictoires, leur domaine exact et leur échec sous le contrôle conjoint. Retenir également le résultat apparié sur l’influence, les fautes à départ commun et leur spécificité. Le renversement du déplacement brut fournit un contrôle pédagogique, et son effacement après retrait des votes fait partie du résultat. La règle de conflit est une hypothèse conditionnelle. La prochaine réplication doit séparer le symbole de sa position physique, permuter l’ordre de la consigne, inclure des indications exactes et fausses, et mesurer les étapes SFT, DPO et finale sur les mêmes entrées. Seuls des essais d’apprentissage appariés pourront ensuite tester l’origine du changement.
