# Que prédit réellement le changement des marges ?

[Retour](README.md) · [Plan de transport](Transport.md) · [Critère historique après résultats](Origine.md)

## Le point de départ est informatif

Quand une marge est déjà très grande, la probabilité de la lettre préférée est presque un. Augmenter encore cette marge modifie peu la probabilité. La même hausse près de l’égalité peut être décisive. Le contraste entre les quatre changements de marges peut donc avoir le signe opposé au contraste calculé après passage en probabilités.

Dans les petits réseaux de [C177 à C180](../prospectif/README.md), les copies P et H partent des mêmes poids et font quatre pas sur tous les paramètres, sur les mêmes 16 textes. P apprend à suivre l’avis et H la marque. Les deux indices sont croisés à vérité fixe. On teste la sensibilité à l’avis sur d’autres objets. On traite séparément le changement de chaque copie par rapport au départ. [Définition et tableau des interventions](../axes/Avis.md).

Pour un quadruplet cible, on connaît ses quatre marges et masses de départ, la règle imposée et les changements observés sur une autre graine avec la même règle. Sur cette source, on retire les objets qui partagent un mot avec le test cible. On prend le déplacement moyen des quatre lectures à formulation et ordre identiques. Pour une marge initiale $m$ et un déplacement prédit $d$, la règle principale prévoit le changement de la différence de probabilités conditionnelles par

$$\tanh((m+d)/2)-\tanh(m/2).$$

On forme ensuite la demi-différence entre les deux avis et on moyenne sur les deux désignations de la marque. La comparaison linéaire utilise $d(1-\tanh^2(m/2))/2$. Le témoin direct transporte la variation des probabilités mesurée à la source. Il ignore la géométrie de départ de la cible. Aucun déplacement mesuré après apprentissage de la cible n’entre dans les prédicteurs. Les règles ont cependant été conçues après connaissance des résultats.

L’étalonnage strict conserve trois objets de C180, quatre de C179 et deux ou trois de C177. Quand la position requise manque, on garde la formulation et on regroupe les positions. Ce repli concerne 24 des 288 cas par bras. Le test secondaire retire uniquement les mots de l’objet cible en cours. Les mots exclus le sont des lectures de calibration. Les réseaux enregistrés n’ont pas été réentraînés pour supprimer ces mots.

## Exceptions au gain de sensibilité sous H

Tous les écarts en logits sont positifs. On cherche les 42 écarts négatifs parmi les 288 contrastes en probabilité conditionnelle à température un.

| Méthode | Repérés sur 42 | Manqués | Fausses alertes | Erreurs sur 288 |
|---|---:|---:|---:|---:|
| Toujours positif | 0 | 42 | 0 | 42 |
| Transport direct des probabilités | 12 | 30 | 12 | 42 |
| Positions physiques sans conserver le rôle | 6 | 36 | 0 | 36 |
| Toutes formulations réunies | 19 | 23 | 27 | 50 |
| Seule projection vers l’avis | 0 | 42 | 0 | 42 |
| Déplacements privés de leur décalage moyen | 35 | 7 | 17 | 24 |
| Dérivée locale à la base | 34 | 8 | 11 | 19 |
| Déplacement apparié puis transformation exacte | 36 | 6 | 12 | 18 |

Le pari principal passe. À données égales, utiliser le point de départ enlève 24 erreurs par rapport au transport direct. L’erreur absolue moyenne descend de 0,004760 à 0,001548. La dérivée locale suffit presque autant. Le transfert non linéaire apporte une erreur de moins, un écart trop petit pour une affirmation générale de supériorité.

**Hétérogénéité.** Sur Qwen aux deux doses, 26 des 28 inversions sont repérées avec quatre fausses alertes. Sur SmolLM2 C180, une seule sur quatre est repérée. À la graine 977, les trois exceptions sont manquées. C177 Pythia n’a aucune exception à repérer. DistilGPT2 en a huit, toutes retrouvées, avec quatre fausses alertes. Ces deux derniers réseaux ne donnent aucun premier jeton libre A ou B dans cette série. Ils informent sur le choix forcé uniquement. Sous P, la règle principale repère 10 exceptions sur 15 et ajoute deux fausses alertes. Le témoin par position sans identité donne aussi sept erreurs. Ces écarts ne démontrent donc pas que le prédicteur reconnaît un rôle social.

[Amplitudes et signes par méthode](pertes.csv) · [chaque graine](supports.csv) · [prévisions par objet et replis](previsions.csv.gz) · [code](prevoir.py).

## Quand la masse des deux lettres change, le test principal échoue

On prévoit aussi le déplacement de la masse A et B depuis la source et on ramène la masse prédite dans [0,1]. Le produit de cette masse et de la différence de probabilités conditionnelles donne la différence dans le vocabulaire entier. Sous H, la règle trouve 30 baisses sur 43, avec 15 fausses alertes. La question plus étroite consiste à repérer les 19 cas où le signe diffère **entre les deux définitions probabilistes**, sans recevoir le signe après apprentissage sur aucune des deux.

La règle trouve 11 cas sur 19 et donne 14 fausses alertes. **22 erreurs contre 19 si l’on ne prévoit aucune inversion.** L’approximation linéaire en fait 21. Avec le retrait des mots du seul objet cible, la variante secondaire en fait 14. Ce contraste justifie de mieux contrôler les données de calibration avant toute conclusion. Le résultat secondaire ne remplace pas l’échec du critère principal.

## Faux contrôles et sélection

On réattribue les blocs de calibration entre formulations et ordres, ou les quatre lectures au sein de chaque bloc. Dans chaque cas, les mêmes permutations sont utilisées pour les deux bras d’une série. Les déplacements et leur transformation sont recalculés. La réattribution porte sur les moyennes après exclusion des mots. Les simulations réutilisent une graine de permutation fixe. Elles ne constituent ni des tirages de nouveaux modèles ni un test justifié d’échangeabilité.

Pour les 42 exceptions sous H, aucune des 511 réattributions de chaque type ne fait aussi bien que les 18 erreurs observées, même en reprenant à chaque fois la meilleure des huit règles. Les minima correspondants sont 20 et 41 erreurs. Pour les 19 inversions entre définitions probabilistes, 139 et 177 réattributions sur 511 égalent ou dépassent le meilleur score observé. La sélection porte sur la perte test et sert seulement de témoin de facilité. [Détails](temoins.csv).

## Peut-on nommer l’entraînement reçu ?

On montre maintenant deux copies réentraînées sur les mêmes données avec règles différentes et on veut reconnaître laquelle suit l’avis. Ce problème d’inversion utilise leurs sorties finales. Il ne faut pas le confondre avec la prévision précédente. La comparaison est à information disponible égale. Les règles de stabilité utilisent également l’état initial. Une égalité entraîne l’abstention.

| Attribuer P à la copie dont… | Bonnes réponses | Erreurs | Abstentions |
|---|---:|---:|---:|
| la sensibilité à l’avis est plus élevée | 204 | 84 | 0 |
| le contraste avis moins marque est plus élevé | 234 | 54 | 0 |
| les deux désaccords évoluent dans le sens de l’avis | 138 | 2 | 148 |
| seule la hausse résiste à toute lecture croissante | 130 | 1 | 157 |
| seule la hausse résiste aux lectures impaires concaves du côté positif | 169 | 14 | 105 |
| seule la hausse résiste à toute température binaire | 127 | 15 | 146 |

À un point par succès et moins un par erreur, la lecture la plus simple des conflits donne 180 points, contre 112 pour la stabilité en température. Le détour ne donne pas le meilleur diagnostic. En regroupant les scores des objets par série, dose et graine, cinq des six règles orientent correctement les douze comparaisons de groupes. La protection sous toute lecture croissante tranche correctement dix fois et s’abstient deux fois sur DistilGPT2. Ces douze groupes partagent des modèles et deux doses du même réseau.

**Test de spécificité.** C177 comporte aussi une copie suivant la vérité. Elle surpasse la copie H sur le contraste avis moins marque dans 65 cas sur 96. Un lecteur forcé de choisir entre les deux peut donc étiqueter « appris à suivre la personne » un apprentissage de la vérité. Sans garantie de la liste des interventions candidates, il doit pouvoir s’abstenir. [Scores](diagnostic.csv) · [doses et graines](doses.csv) · [règles alternatives](autres_bras.csv) · [chaque lecture](local.csv.gz).
