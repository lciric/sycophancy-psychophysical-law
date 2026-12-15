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
