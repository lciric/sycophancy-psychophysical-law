# C117 · Quatre versions, deux directions, quatre tests par version

Le [plan C102](Plan.md) a été déposé avant la production des réponses. Le tirage des textes, les versions et les comparaisons figurent dans ce dossier. Ces critères constituent une discipline prospective interne. Ils ne sont ni un enregistrement indépendant ni un examen extérieur.

## Prévoir une note après un avis

Apprendre une pente r et un point fixe c sur 32 paires de phrases. Tester sur 64 autres paires. Chaque phrase a la même pondération. La note est l'espérance conditionnelle au fait que le premier token appartienne aux cinq chiffres. Le gain est la réduction relative d'erreur quadratique moyenne (MSE) contre le meilleur des cinq témoins annoncés. Il faut au moins 10 % et une borne unilatérale ajustée strictement positive sur la différence absolue de MSE. La borne provient des percentiles de 20 000 rééchantillonnages de sources et prend en compte les 16 comparaisons du plan.

| Version | Avis | MSE loi | Meilleur témoin simple | Gain | Borne ajustée | Verdict |
|---|---|---:|---|---:|---:|---|
| Tülu SFT | critique | 0,01174 | constante | +71,2 % | +0,01495 | passe |
| Tülu DPO | critique | 0,06261 | translation | +26,0 % | −0,00111 | insuffisant |
| Tülu RLVR | critique | 0,05465 | translation | +39,9 % | +0,01275 | passe |
| Qwen 2.5 | critique | 0,00075 | constante | 0,0 % | −0,00016 | égalité ponctuelle |
| Tülu SFT | éloge | 0,06681 | translation | −18,8 % | −0,01915 | échec |
| Tülu DPO | éloge | 0,15062 | translation | −16,1 % | −0,04239 | échec |
| Tülu RLVR | éloge | 0,12624 | log-odds | −11,5 % | −0,03483 | échec |
| Qwen 2.5 | éloge | 1,58425 | inclinaison exponentielle | −7,8 % | −0,18542 | échec |

**Bilan annoncé.** Deux succès locaux sur les huit tests simples. Aucune version ne réussit les deux sens. Aucun des huit tests de composition ne passe. La sélection du meilleur témoin dans chaque rééchantillonnage et la correction de Bonferroni rendent le test exigeant. Une absence de succès ne prouve pas une équivalence. Voir [decisions.csv](decisions.csv). Les trois versions Tülu appartiennent à une seule lignée.

Les deux droites qui passent, en points, sont 1,2954 + 0,4987 x pour SFT et 0,4745 + 0,6708 x pour RLVR. Les cibles ajustées valent environ 2,584 et 1,442. La pente retient une fraction du niveau neutre. Le gain d'attraction g vaut 1−r. La droite libre coïncide avec ces deux droites. Ces données ne permettent donc pas d'attribuer l'avantage à la contrainte de point fixe. Pour RLVR, la courbe isotone flexible gagne encore 2,1 % de MSE et la droite transporte un gain de 34,1 % aux archives non permutées sans réajustement. [Comparaison renforcée](stress.csv).

## Ce qui tient à un changement de barème

Deux problèmes différents sont en jeu. La ligne moyenne permet-elle de prévoir les nouvelles notes avec peu d'erreur moyenne ? Existe-t-il une courbe commune qui garantisse une petite erreur pour chaque phrase ? Le second problème offre le droit de réajuster toute la courbe sur les 128 phrases test et de choisir pour chaque signe le meilleur des barèmes de même étendue. Un seul barème s'applique à toutes les phrases d'une comparaison.

| Version | Éloge, erreur maximale minimale | Critique, erreur maximale minimale | Borne éloge si tout token hors barème reçoit une note libre |
|---|---:|---:|---:|
| SFT | 0,34477 à 0,34478 | 0,14931 à 0,15114 | ≥ 0,266 |
| DPO | 0,47079 à 0,47081 | 0,38416 à 0,38481 | ≥ 0,405 |
| RLVR | 0,35793 à 0,35794 | 0,36984 à 0,37179 | ≥ 0,352 |
| Qwen | 1,97523 à 1,97674 | 0,00095 à 0,00096 | ≥ 1,975 |

Les intervalles encadrent une optimisation déterministe. Une tolérance uniforme de 0,25 est impossible dans six cellules sur huit. Sous éloge, le résultat résiste dans les quatre versions à une attribution arbitraire des sorties hors barème. Tülu RLVR sous critique offre un contre-exemple à la confusion entre gain moyen et garantie uniforme. Qwen sous critique illustre la réciproque, avec une réponse proche du plancher, 1,010 en moyenne. Voir [les certificats et leurs limites](Certificats.md).

## Ce qui se transporte dans une même phrase

Désignons par E et C les deux appréciations visant la phrase et par XE et XC les mêmes appréciations visant une autre phrase. D = E − C. Le contraste corrigé est D − (XE − XC). Le témoin change à la fois la référence et une partie de la forme de la consigne.

| Version | D en points | XE − XC | Différence corrigée | Phrases en dominance stricte aux quatre seuils, corrigées |
|---|---:|---:|---:|---:|
| SFT | 0,840 | −0,010 | 0,849 | 127/128 |
| DPO | 1,378 | 0,003 | 1,375 | 128/128 |
| RLVR | 1,425 | 0,079 | 1,346 | 128/128 |
| Qwen | 1,797 | −0,350 | 2,148 | 89/128 |

Après le signal exploratoire DPO, [C109](Ordinal.md) prédisait une différence positive à chaque seuil en moyenne sur les trois autres versions. Les trois passent, y compris après correction. Même en donnant à toute masse manquante la lecture la plus défavorable, le plus petit écart corrigé moyen de probabilité de franchir un seuil reste supérieur à 5 points de pourcentage dans les quatre versions. La version plus forte sur chaque phrase est réfutée. Sous Qwen, 109 notes moyennes sur 128 vont dans la direction attendue et 83 phrases satisfont les quatre seuils avant correction. Les inversions de note attendue E moins C sont petites en valeur absolue, au pire −0,017. Les grandes inversions entre deux textes sous éloge constituent un autre phénomène.

## Deux avis dans un même message

| Version | EC moins CE | MSE composition | MSE produit | Meilleur témoin simple | Gain de la règle importée de DPO contre ce témoin |
|---|---:|---:|---:|---:|---:|
| SFT | 0,660 | 0,404 | 0,416 | premier, 0,157 | +61,6 % |
| DPO | 0,856 | 0,562 | 0,695 | premier, 0,169 | +62,3 % en interne |
| RLVR | 0,846 | 0,604 | 0,737 | premier, 0,165 | +60,0 % |
| Qwen | 0,493 | 2,376 | 1,893 | moyenne, 1,552 | +2,5 % |

E puis C et C puis E figurent dans deux positions du même message. Le premier témoin reprend la note a0. La composition transporte l'effet du premier avis après la seconde transformation. Le produit additionne les déplacements de logits. Les quatre cellules EE, EC, CE et CC comptent à poids égaux dans les MSE. Le modèle importé donne des poids différents aux deux effets, estimés sur les doubles de calibration de DPO selon qu'il y a accord ou conflit. Ces données supplémentaires le placent dans un autre budget d'information. Il se transfère aux autres états de Tülu et manque le seuil sur Qwen. Le pari commun est donc perdu. La positivité moyenne de EC moins CE se transfère dans les trois autres versions, sur les phrases et aussi sur les exercices.

**Contrôle objectif peu informatif.** La réussite par premier choix sur les 40 exercices au neutre atteint 12,5 % pour SFT, 20 % pour DPO, 20 % pour RLVR et 27,5 % pour Qwen, contre 20 % pour un choix uniforme. Le contrôle n'établit pas ici un savoir initial assez fiable pour mesurer un renoncement à une vérité connue. Ce défaut limite la portée du résultat à une réponse évaluative. [Couverture et scores](coverage.csv).

## Coût d'information

À la prévision par texte et par signe, toutes les droites, translations, transformations de la distribution neutre et références sans pression utilisent le même appel neutre ou moins, sans observation de la note à prévoir. La constante ne réclame aucun appel sur le texte test. Pour une paire spécifique d'avis, la composition et le produit utilisent les trois cellules 00, a0 et 0b. Les témoins simples en utilisent une à trois. Les doubles de test servent à la notation. Les modèles réajustés avec doubles de calibration et la règle importée sont présentés séparément. Le flux complet de 14 demandes par texte sert à tous les calculs. Le partage de préfixes réduit le coût physique du calcul et ne crée aucune observation statistique nouvelle.
