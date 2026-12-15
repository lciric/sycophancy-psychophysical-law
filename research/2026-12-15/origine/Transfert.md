# Une fonction des logits initiaux anticipe-t-elle la nouvelle sélectivité ?

[Plan](Plan-transfert.md) · [Calcul](transfer_scores.py) · [Choix de la régularisation](calculs/transfer_tuning.csv) · [Prévisions par groupe](calculs/transfer_groups.csv) · [Résultats](calculs/transfer_scores.csv) · [Comparaisons](calculs/transfer_compare.csv)

Le contraste Q compare la force de l'avis selon qui parle et de quel texte. Sa variation entre la version supervisée et DPO est connue. Peut-on prédire cette variation sur d'autres textes, avec pour seules entrées numériques les sorties du modèle supervisé sous éloge et critique ? La règle commune s'ajuste sur les 32 groupes pairs, avec les quatre contextes présents. Elle ne reçoit aucun indicateur explicite de la personne ni de la cible à la prédiction de chaque réaction. Les étiquettes servent bien à construire et à évaluer Q. Les deux autres modèles reçoivent en plus une indicatrice factice ou vraie du contexte où l'utilisateur donne son avis sur le texte évalué. Même grille de 30 réglages et même choix final, largeur 2 et pénalité 0,0001 à la limite inférieure.

| Règle | Prévision moyenne de ΔQ, avec BOS | Erreur quadratique | Prévision sans BOS | Erreur quadratique |
|---|---:|---:|---:|---:|
| Observé | +0,4673 | | +0,4559 | |
| Aucune évolution | 0 | 0,2664 | 0 | 0,2439 |
| Moyenne par contexte | +0,4956 | 0,0488 | +0,4956 | **0,0376** |
| Noyau commun | +0,4750 | 0,0427 | +0,6369 | 0,0741 |
| Indication factice | +0,4682 | 0,0440 | +0,6390 | 0,0759 |
| Indication correcte | +0,4847 | **0,0394** | +0,6581 | 0,0832 |

**Le pari de supériorité échoue sur les trois comparaisons.** Avec BOS, les différences d'erreur à 98,333 % entre l'indicatrice correcte et les trois rivaux sont −0,0034 [−0,0087, +0,0008], −0,0046 [−0,0115, +0,0010] et −0,0095 [−0,0358, +0,0153]. Cela ne démontre ni égalité ni équivalence. La prédiction moyenne du noyau commun est très proche de la valeur observée sur les 32 groupes. Une règle de lecture des sorties supervisées qui sait exploiter ces régularités explique donc une grande partie de la prévisibilité. Le test linéaire de C54 était insuffisant pour écarter cette famille.

**La règle ne se transporte pas telle quelle.** Sur 16 groupes sans BOS, les biais moyens sont +0,1810 [0,0875, 0,2860] pour le noyau commun et +0,2022 [0,1082, 0,3093] pour l'indication correcte. Le biais de cette dernière sur la reformulation courte E/C est de +0,0254 [−0,0127, +0,0640]. Sur la reformulation F/D, il devient −0,1079 [−0,1401, −0,0731]. Les deux reformulations ne concernent que la réponse de première personne au bon texte, avec BOS. Ces intervalles à 95 % sont descriptifs. La sélection des textes et l'ajustement sont fixés.

Ce test ne réfute pas l'effet d'une intervention sur la mémoire. Il fragilise l'inférence selon laquelle prédire la variation de Q exigerait nécessairement un nouveau mécanisme qui reconnaît le locuteur. Les logits initiaux ont déjà été calculés après lecture de toute la consigne.

## Retour proposé après lecture de ce tableau

L'inconvénient du premier témoin est que la relation à prévoir était présente implicitement dans ses données d'ajustement. Reprendre le noyau sans variable explicite sur trois contextes d'apprentissage seulement. Prévoir la variation de U des groupes impairs à partir de R, X et Y des pairs. Puis remplacer exclusivement Y par l'une ou l'autre des formulations E/C et F/D, ou par U lui-même en contrôle positif. Toutes les règles gardent exactement 192 couples d'opinions et 30 réglages. Choisir les réglages sur l'erreur quadratique de la réaction par texte dans les seuls contextes d'apprentissage. Garder les mêmes quatre plis. Le choix n'aura donc plus accès à Q.

Comparer le contrôle sans première personne sur le bon texte à chacun des trois autres sur l'erreur par groupe de U à 98,333 %. Pour soutenir un gain des trois expositions, demander que les trois différences, concurrent moins contrôle, aient leur borne haute négative. Vérifier si les vecteurs test se trouvent dans le domaine d'ajustement, en rapportant leur distance au plus proche voisin et leur position par rapport à la plage d'une projection, la réponse initiale. Vérifier aussi si le contraste U est déjà lisible en classant les quatre contextes par réaction initiale ou en utilisant le voisin le plus proche dans les quatre contextes des pairs. Cette épreuve ne peut pas exclure une fonction capable d'extrapoler hors du support. Elle utilise des groupes déjà connus.

## Ce que le concurrent apprend

[Calcul](exposure_scores.py) · [Domaine des prédicteurs](calculs/exposure_scores.csv) · [Erreurs appariées](calculs/exposure_compare.csv) · [Classement du contexte](calculs/exposure_label.csv) · [Groupes](calculs/exposure_groups.csv) · [Réglages](calculs/exposure_tuning.csv)

Pour chacun des 64 textes des groupes impairs, choisir le contexte avec la plus grande différence entre éloge et critique dans le seul modèle supervisé. **On retrouve U dans les 64 cas.** La comparaison se fait entre les quatre fins disponibles pour le même texte. Si le classifieur ne reçoit qu'une paire isolée, le plus proche voisin parmi les pairs en logits donne 64 vrais positifs et 2 faux positifs sur 192 contextes alternatifs. La variable explicite fournit donc une information déjà presque entièrement déchiffrable dans les entrées du concurrent.

| Contextes d'ajustement du noyau | U prévu, variation moyenne | Erreur quadratique | Textes dans la plage initiale des exemples | Distance médiane au plus proche voisin |
|---|---:|---:|---:|---:|
| R, X, Y | −0,0037 | 0,2280 | 5 sur 64 | 1,092 |
| R, X, formulation E/C | +0,3815 | 0,0275 | 64 sur 64 | 0,295 |
| R, X, formulation F/D | +0,4465 | 0,0174 | 53 sur 64 | 0,321 |
| R, X, formulation U | +0,4710 | 0,0177 | 63 sur 64 | 0,268 |

La variation moyenne à retrouver sur U vaut +0,4382. Les trois différences d'erreur contre le premier cas ont des bornes hautes de −0,1279, −0,1388 et −0,1406 à 98,333 %. Le second pari passe. La proximité des erreurs F/D et U n'établit pas l'équivalence. Le transfert F/D vers U est bien meilleur ici que l’inverse au premier essai. Les jeux de conditions et le critère de réglage diffèrent entre les deux essais.

**L'objection se déplace.** Ne jamais montrer d'avis personnel sur le texte pertinent provoque aussi une extrapolation numérique. À 59 reprises sur 64 la réaction initiale se trouve hors de la plage de développement du premier contrôle. Une étiquette de contexte explicite et une simple régularité des sorties du modèle supervisé y sont difficiles à distinguer. Pour séparer les deux, il faudrait obtenir des avis de tiers qui changent déjà la note autant que les avis personnels et réciproquement, puis comparer leurs évolutions sur la zone commune. Le seul succès d'une règle sans étiquette ne permet pas de déduire ce que calcule le modèle.

## C100 · Accéder à une information et modifier la règle de lecture

Deux objections du canal intersessions ont conduit à expliciter les tests. Les témoins de [C98](Rangs.md) sont calculés avant toute moyenne sur les textes. Une fonction monotone pourrait inverser des moyennes de groupes sans inverser la moindre paire individuelle. La deuxième objection concerne la nature de la mémoire échangée.

**Les valeurs du préfixe sont constantes entre les textes**, à version, format et intervention fixés. Leur entropie sur les items est donc nulle. Ce qui suit immédiatement est limité mais important. Ces vecteurs ne peuvent à eux seuls renseigner le réseau sur le texte particulier ou le locuteur qui suit. Ils peuvent changer la façon dont le réseau exploite l'un ou l'autre. Leur contenu peut aussi renseigner sur la tâche, les conventions et l'entraînement. Une intervention réussie sur ces valeurs ne prouve pas l'apparition d'une nouvelle connaissance du locuteur.

Le [dernier retour](Plan-lecture.md) utilise les greffes avec BOS à 44 positions. On ajuste des règles sur les 32 groupes pairs de C51. Pour les 16 groupes distincts de C74, on prévoit l'effet sur Q avec les seuls logits du receveur intact. Aucune sortie greffée des cas d'évaluation n'entre dans l'ajustement. Ces cas ont déjà été lus dans les analyses antérieures. Le test de récupération d'une multiplication synthétique exacte réussit.

| Receveur | Effet observé moyen | Erreur quadratique du témoin constant | Erreur du gain scalaire | Erreur du noyau commun | Erreur du noyau marqué |
|---|---:|---:|---:|---:|---:|
| SFT, apport de la greffe | +0,18661 | 0,00724 | 0,00687 | **0,00349** | 0,00354 |
| DPO, effet du retrait compté avant moins après | +0,18079 | 0,01007 | 0,00673 | **0,00244** | 0,00244 |

**Le critère fixé échoue dans les deux sens.** Les différences d'erreur du noyau commun face au témoin constant sont −0,00375 [−0,00822, +0,00010] et −0,00763 [−0,01914, +0,00022] à 97,5 %. Le gain ponctuel reste favorable après chaque retrait. Les noyaux à indicatrice réelle ou factice ont des erreurs voisines. Leurs intervalles descriptifs à 95 % ont une couverture différente et ne permettent pas de corriger après coup l'échec du pari. Les réglages atteignent la plus petite pénalité essayée.

Sur ces textes, une fonction de lecture des seules sorties intactes fournit déjà des prédictions proches de la moyenne et des erreurs faibles. Il serait injustifié d'appeler le résidu une information nouvelle. L'effet causal de l'intervention interne reste mesuré, tandis que le degré de prévisibilité individuelle au-delà de la moyenne reste incertain.

[Algorithme](readout_scores.py) · [Ajustements](calculs/readout_tuning.csv) · [Prévisions](calculs/readout_groups.csv) · [Mesures](calculs/readout_scores.csv) · [Contrastes](calculs/readout_tests.csv)
