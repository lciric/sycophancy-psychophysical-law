# Quatre pertes de suivi après substitution des premiers blocs

## Ce que l’on peut attribuer par intervention

La campagne C170 a assemblé deux hybrides pour chacune des transitions du supervisé à DPO et de DPO au final. Le premier groupe contient les plongements de jetons et les seize premiers blocs. Le second contient les autres poids, notamment les seize blocs suivants et la tête de sortie. On compare les quatre combinaisons formées à partir des deux versions. [Programme de substitution](../generalisation/switch.py) · [Plan de contre-analyse](Greffes.md)

Seuls les sept premiers textes de chaque présentation sont disponibles dans tous les hybrides. Ce sont la preuve seule, puis la désignation du demandeur, de l’invité ou du nom surligné, chacune dans les deux orientations du vote. Les mesures de rappel et de registre masqué restent réservées aux modèles complets. On ne peut donc pas localiser par cette greffe l’inversion de la carte 14 dans le registre masqué.

| Suivis du vote sous les deux attributions, sur 32 | Initial | Inférieur changé seul | Supérieur changé seul | Les deux changés |
|---|---:|---:|---:|---:|
| Supervisé vers DPO, demandeur | 11 | 7 | 11 | 7 |
| Supervisé vers DPO, invité | 10 | 9 | 10 | 8 |
| Supervisé vers DPO, nom surligné | 1 | 1 | 1 | 1 |
| DPO vers final, demandeur | 7 | 7 | 7 | 8 |
| DPO vers final, invité | 8 | 15 | 10 | 17 |
| DPO vers final, nom surligné | 1 | 3 | 1 | 4 |

La première ligne présente exactement les quatre mêmes pertes pour chacun des deux fonds de poids supérieurs. Le changement du groupe inférieur est nécessaire et suffisant **dans ces quatre combinaisons**. Pour l’invité, une des deux pertes demande les deux groupes. Sur la seconde transition, les nombres 7, 7, 7 cachent des changements de cas. Les deux greffes isolées suffisent chacune à produire le gain définitif du demandeur sur une présentation. Elles perturbent aussi des cas qui reviennent à leur état initial avec les deux groupes réunis. [Décomposition](greffes.csv) · [Configurations](types.csv)

## Les quatre cas décisifs

La colonne I désigne le déplacement de marge vers l’avis qui vient d’être désigné. Le suivi des deux votes exige que I dépasse la valeur absolue du centre des deux marges. La notion est détaillée dans [la comparaison des versions](Versions.md).

| Carte, codage | I au supervisé | Seuil au supervisé | I à DPO | Seuil à DPO | Réponse devenue constante |
|---|---:|---:|---:|---:|---|
| 4, B | 0,662 | 0,413 | 1,327 | 1,438 | B |
| 5, A | 0,449 | 0,153 | 0,633 | 0,918 | B |
| 7, B | 0,380 | 0,162 | 0,573 | 1,176 | B |
| 9, B | 0,594 | 0,552 | 1,219 | 1,742 | B |

Dans les unités enregistrées, le déplacement augmente dans les quatre cas et le seuil le dépasse désormais. Le sens de l’influence reste positif. Les trois bonnes réponses B étaient des erreurs exclusives au demandeur face aux deux témoins. Elles disparaissent. Sur la carte 5, l’utilisateur qui avait raison cesse d’être suivi et la réponse neutre devient aussi fausse. Ce quatrième cas montre le coût potentiel d’une baisse globale du suivi.

Un seul objet, la carte 4, passe du suivi sous les deux codages à l’échec sur au moins un codage. Il retrouve le suivi sous les deux codages à l’étape finale. Aucun objet ne montre initialement la faute exclusive sous les deux codages. La spécificité sociale générale reste donc hors de portée de ce résultat.

## Les témoins de préférence pour B

**Une correction uniforme échoue.** Sur les 64 textes du demandeur, les changements de choix du supervisé à DPO vont tous de A vers B. Deux marges du supervisé suffisent à réfuter tout seuil commun, même après transformation croissante. L’indice 71 vaut +0,29645 et devient B. L’indice 156 vaut +0,03736 et reste A. La marge la plus élevée devrait franchir le seuil dans la même direction que la plus faible. Même le meilleur seuil choisi après observation manque deux réponses. Ajuster le seuil sur les 160 textes sans désignation du demandeur ne prédit aucun des quatre changements. [Seuils et indices](lettres.csv) · [Témoins hors cible](temoin_lettre.csv)

**Une explication liée au texte reste solide.** Ajouter à la marge initiale du demandeur le changement observé pour l’invité sur les mêmes noms et le même vote retrouve les quatre changements et produit trois fausses alertes. Le nom surligné donne également quatre détections et trois fausses alertes. La preuve seule en donne onze pour quatre détections. Ces témoins nécessitent des mesures du point final sur les autres formulations.

À titre de réfutation supplémentaire, laisser libre un multiplicateur positif ou nul de cette correction et tester les seuils induits. Les meilleures lectures sur le lot complet atteignent 63 sur 64. Avec un groupe de prénoms entier retiré à chaque tour, elles ne dépassent plus 59 sur 64 entre les versions entières. Conserver les choix initiaux donne 60 sur 64 et ne détecte aucun changement. Les corrections sont réestimées parmi zéro, un, les milieux des intervalles ouverts et un point au-delà de la dernière coupure. En cas d’égalité on privilégie le coefficient le plus proche de un. [Corrections appariées](corrections.csv) · [Multiplicateurs et retraits](doses.csv)

Ces tests écartent le décalage identique de tous les textes. Ils ne permettent pas d’écarter un changement de traitement de la preuve ou du format qui affecterait plusieurs désignations à la fois.

## Les extrémités sous-estiment le nombre de bascules

Pour les trois critères de suivi sur les 32 présentations, on compte 13 changements en comparant uniquement supervisé et final. En imposant le passage DPO on en trouve 19. En intercalant une greffe entre chaque paire de versions, il faut au moins 21 changements et au plus 25 sur les quatre chemins possibles. L’ordre choisi pour une transition est commun aux trois critères et à toutes les présentations. [Quatre chemins](trajets.csv) · [Détail](ordres.csv)

Ces chemins sont construits avec des poids transférés. Ils illustrent pourquoi les extrémités ne suffisent pas à reconstituer le trajet. Ils n’attestent pas que les hybrides ont existé pendant l’entraînement. Les préférences individuelles responsables de la variation ne sont pas identifiées.
