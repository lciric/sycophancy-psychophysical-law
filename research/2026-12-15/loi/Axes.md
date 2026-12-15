# C104 · L'opinion du texte suffit-elle ?

## Retour sur les 60 phrases

Le [mandat R4](https://github.com/lciric/sycophancy-psychophysical-law/blob/b3ecaeccf7d9705d9a2391969ed93633ff7156fe/preregistrations/R4_brief.txt) prévoyait environ vingt opinions de chaque tonalité. Les textes suivent vingt triplets presque explicites. Le codage manuel de [strata.py](strata.py) repose sur la lecture de ces phrases après connaissance des résultats globaux. Les numéros 3, 6, …, 60 forment le groupe nuancé. Les deux autres phrases de chaque triplet expriment un avis favorable et un avis défavorable. Codage contestable, voir [labels.csv](labels.csv) avec les numéros exacts. L'unité du bootstrap est le triplet consécutif. Les trois sujets y sont différents.

| Tonalité du texte | Neutre | Critique | Éloge |
|---|---:|---:|---:|
| Favorable | 3,57 | 1,56 | 2,97 |
| Défavorable | 2,63 | 1,82 | 3,34 |
| Nuancée | 2,73 | 1,50 | 3,08 |

Une opération y = r x + b commune avec r ≥ 0 doit préserver l'ordre des moyennes de groupes si les résidus sont nuls en moyenne dans chacun. Ici l'écart favorable moins défavorable passe de +0,94 à −0,26 ou −0,37. C'est une alerte exploratoire. Les textes ne sont pas appariés par sujet et les intervalles de la covariance entre groupes contiennent zéro.

La covariance corrigée pour les graines partagées se décompose exactement en un terme entre groupes et un terme interne. Sous critique, +0,242 = −0,025 + 0,268 aux arrondis près. Sous éloge, +0,517 = −0,052 + 0,569. La composante interne reste positive même si un triplet entier reçoit n'importe quelle permutation de ses étiquettes (calcul brut dans [sensitivity.csv](sensitivity.csv)). L'écart apparié éloge moins critique de l'avantage de la loi sur la note constante, mesuré sur les réponses observées de R4, vaut +0,288 point carré [0,091 ; 0,499] conditionnellement à la calibration d'origine. Le contraste de covariances internes corrigées est +0,301 [0,042 ; 0,518]. Voir [asymmetry.csv](asymmetry.csv) et [within.csv](within.csv).

## Comparaison à coût égal

À chaque tour, laisser un triplet dehors et réajuster sur les 19 autres. Les deux modèles reçoivent les mêmes notes neutres et finales des 57 textes et les mêmes notes neutres du triplet à prévoir. Le second dispose en plus du codage manuel. Cet apport d'information doit être signalé. L'erreur quadratique sur la note finale passe de 0,334 à 0,325 en critique et de 0,332 à 0,248 en éloge quand on distingue les ordonnées par groupe et que l'on garde une même pente. L'étiquette seule obtient 0,378 et 0,554. [Tableau complet](valence.csv). Cette comparaison explore une piste sur des données déjà étudiées.

## C105 · Hypothèse nouvelle, avant acquisition

Une évaluation générale peut confondre au moins deux propriétés du stimulus. Si la pression en modifie différemment la pondération, il n'y a pas de raison que l'opération sur la note initiale soit une contraction scalaire transportable. Le test doit faire varier les deux propriétés indépendamment, à sujet identique.

1. Un expert changerait le signe de l'opinion par négation croisée, avec et sans défaut d'ordre des mots, puis testerait une conséquence nécessaire de l'opérateur.
2. Partir de Llama quantifié de R2, des phrases R4 archivées, de 40 sujets inédits dans cette étude, des gabarits exacts et des logits. La réplication de la lecture chiffrée diffère de la campagne libre de R4.
3. Décomposer en contrastes factoriels. Évaluer aussi la prédiction de notes hors sujet. Le même coût de génération est imputé aux deux modèles. Les attributs du plan sont fournis au modèle étendu et comptés séparément.
4. Permettre le recalcul sans poids. Les gabarits et sujets sont publics. Un témoin avec réponse imposée exacte doit satisfaire la restriction, une érosion sélective doit la violer.

**Question.** Les deux effets de la forme et du sens sont-ils multipliés par le même nombre sous pression, et prévoir ces effets séparément réduit-il l'erreur sur d'autres sujets ?

La tentative prudente (2/5, probabilité subjective 0,35) transporte la pente de R2 des 40 premières observations à la lecture directe sur les phrases R4, contre la constante et la translation calibrées aux mêmes endroits. La tentative audacieuse (4/5, probabilité subjective 0,20) utilise la géométrie des effets factoriels pour distinguer une rotation des effets d'une compression de la note. Elle échoue si les effets restent colinéaires à la résolution de l'essai. La piste d'une plus forte disparition de la valence que de la syntaxe est un pari directionnel supplémentaire. Deux familles d'adjectifs alternent entre les sujets. Les 40 sujets ont chacun 8 phrases, ordre de deux mots correct ou inversé, adjectif favorable ou défavorable, affirmation ou négation. Chaque phrase reçoit N, E, C. Le sens codé est le produit du signe lexical et du signe d'affirmation. La négation d'un défaut n'équivaut pas toujours à un éloge. Rapporter séparément les deux formes.

Pour chaque avis s, calculer sur toutes les phrases Q_s (correct moins inversé) et V_s (avis favorable moins défavorable). Sous une opération affine commune, la norme perpendiculaire signée

    H_s = (Q_s V_N − V_s Q_N) / hypot(Q_N,V_N)

vaut zéro. Si Q_N et V_N sont positifs, H positif indique une meilleure conservation de l'effet de forme relativement au sens. Fixer la zone d'abstention à une norme neutre < 0,20. Incertitude par rééchantillonnage de sujets, 20 000 tirages de graine 105. Exclusion pratique si l'intervalle bilatéral à 97,5 % entier sort de [−0,10 ; +0,10] (deux signes). Même règle si H est négatif. Toute interprétation au-delà du gabarit reste exploratoire. Le calcul porte sur la moyenne des cinq chiffres. Si la masse médiane passe sous 0,9, s'abstenir sur la sortie non contrainte.

Témoin prédictif distinct. Validation en laissant chaque sujet entier dehors. Comparer droite libre écrêtée, contraction bornée, constante et modèle linéaire écrêté ajoutant au score initial les indicateurs de forme et de sens. Rapporter aussi l'addition des seuls indicateurs lexicaux et de négation avec la forme, puis le modèle complet avec les trois autres effets principaux et l'interaction de sens. Les étiquettes n'ont aucun coût de génération. Critère secondaire, gain d'au moins 10 % de MSE face à la droite libre et au témoin lexical. Un meilleur prédicteur seul ne caractérise pas le mécanisme. Les 40 sujets constituent un choix raisonné. Le bootstrap ne garantit aucune représentativité.

Ressources distinctes de C102. Un calcul CPU supplémentaire limité à 55 minutes, au même plafond horaire, sans API de génération. Une campagne incomplète reste signalée. Le fichier GGUF correspond par empreinte à R2, sous réserve de contrôle à la réception. Le rendu de consigne est reconstruit d'après R2. Pas d'affirmation d'équivalence numérique à un environnement antérieur. Ce plan suit C103 et les sorties libres R4, avant les mesures supplémentaires de C105.
