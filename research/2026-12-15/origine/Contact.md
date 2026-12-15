# C92 · Que retrouvent les toutes premières mises à jour ?

[Plan C76](Plan-contact.md) · [Calcul des gradients](contact.py) · [Mesures](mesures/contact.json) · [Données numériques](mesures/early.f32.gz) · [Analyse](contact_scores.py)

## Une trace du premier lot malgré un taux nul

Chaque ligne d'entrée étudiée n'est sollicitée que par une paire du mélange de novembre sous l'hypothèse C69. Le numéro de lot est candidat. Les deux premières lignes concernent une seule branche de réponse. Pour les deux suivantes le jeton est commun, ce qui impose de soustraire les deux gradients. Les indices d'archive commencent à zéro.

| Lot | Ligne du mélange | Jeton | Emplacements modifiés | Prévus | Valeurs finales modifiées exactes |
|---|---:|---:|---:|---:|---:|
| 1 | 190 426 | 35 801 | 10 | 10 | 6 |
| 2 | 53 555 | 57 734 | 13 | 15 | 11 |
| 3 | 233 087 | 94 398 | 13 | 14 | 12 |
| 4 | 196 365 | 47 968 | 23 | 23 | 22 |
| Ensemble | | | 59 | 62 | **51** |

La règle nominale atteint **F = 0,8430**. Inverser le signe donne 0,0328 et tourner les coordonnées donne 0,5082. Les trois seuils de C76 passent. Ne prédire aucun mouvement donnerait 99,64 % d'accord global, ce qui rend cette métrique peu informative. Les effectifs restent faibles, surtout au premier lot.

Le premier taux de la reconstruction vaut zéro. Dans Adam, le gradient du premier lot entre tout de même dans les deux moments qui déterminent les mises à jour suivantes. Éliminer la première impulsion donnerait zéro mouvement sur ce jeton et ramène F à 0,8108. Les dix déplacements observés contredisent la suppression complète de ce gradient **si cette ligne est unique, si sa place est correcte et si les autres hypothèses de l'optimiseur tiennent**. Ils ne prouvent ni le taux précis ni la date exacte du premier passage.

[Par règle](calculs/early_rule.csv) · [Par ligne](calculs/early_items.csv)

## Les amplitudes peuvent masquer une erreur de date

Le [test de résolution](Plan-resolution.md) donne 561 réglages à chaque calendrier, en croisant 33 échelles de gradient et 17 taux maximaux. Les erreurs comptent toutes les coordonnées différentes à la fin. Un premier calcul a manqué un import à l'écriture des empreintes. Le calcul complet a été repris après correction. Les cinq réglages de gradient communs à C76 donnent exactement les mêmes prévisions dans les deux implémentations.

| Horloge | Erreurs nominales | Minimum après réglage | Somme sur les lignes retirées | Réglages ex æquo | Vecteurs distincts parmi eux |
|---|---:|---:|---:|---:|---:|
| C69 | 11 | 11 | **14** | 33 | 5 |
| Avance d'un lot | 16 | 16 | 25 | 33 | 5 |
| Retard d'un lot | 23 | **10** | 15 | 33 | 6 |
| Échauffement à 1 683/8 | 11 | 11 | **14** | 33 | 7 |
| Première impulsion supprimée | 17 | 17 | 20 | 33 | 2 |

**La date ne passe pas le test.** Retarder d'un lot et abaisser le taux maximal à 2⁻¹ᐟ⁸ fois sa valeur nominale fait mieux en ajustement, mais une erreur de plus après retraits. Le générateur exact est retrouvé sur les deux mondes synthétiques. Sur les données créées par C69, le retard ajusté laisse seulement deux erreurs. Une distinction de quelques coordonnées n'est pas robuste aux imprécisions des gradients aux états intermédiaires.

Il existe un contre-exemple explicite à l'injectivité de la règle. Avec la même horloge C69 et le même taux, multiplier le gradient par 1 ou par 2^(−0,75), environ 0,595, donne **les mêmes 16 384 valeurs BF16**. Ce sont deux prédictions identiques avec onze erreurs sur les observations, et deux reconstructions exactes du monde synthétique nominal. Huit des réglages de la grille donnent ce même vecteur. Cela diffère d'une égalité du nombre d'erreurs. Rien ici ne fournit deux entraînements complets reproduisant exactement le dépôt réel.

[Algorithme](resolution.py) · [Horloges](calculs/resolution_clock.csv) · [Paires de paramètres et empreintes](calculs/resolution_witness.csv) · [Réglages](calculs/resolution_grid.csv) · [Retraits](calculs/resolution_hold.csv)

## Quand les deux archives inversent les préférences à réponses strictement identiques

Sur 152 retournements stricts, 149 sont admissibles et les 32 premières paires selon le coût représentent 10 385 jetons. Pour chaque branche on mesure le changement SFT vers DPO de la log-probabilité moyenne par jeton. L'avantage relatif de la réponse préférée en novembre augmente pour 21 paires sur 32. Sa variation moyenne vaut **+0,1174 [0,0029, 0,2327]** à 95 %, médiane +0,1023. La réponse choisie change de −0,0152 en moyenne, la rejetée de −0,1326. La différence vient surtout d'une baisse sur la réponse rejetée. En somme sur les jetons, l'écart vaut +6,64 [2,26, 11,26]. Inverser les réponses inverse mécaniquement ces écarts.

**Le critère fixé passe de justesse.** Dans une analyse de sensibilité post hoc, la probabilité unilatérale d'au moins 21 signes favorables sous 32 signes indépendants et équiprobables vaut 0,0551. Le test de signe ne porte pas sur la même quantité que l'intervalle de moyenne. Au retrait de chaque paire, les moyennes restent positives de +0,0934 à +0,1383, mais 17 des 32 intervalles incluent zéro. Les deux sources prises séparément ont des intervalles qui incluent zéro. Les exemples sont sélectionnés pour leur brièveté. Cette indication est fragile et ne sépare toujours pas l'emploi d'une paire de la généralisation à une paire semblable.

[Résultats](calculs/inverse_result.csv) · [Paires](calculs/inverse_items.csv) · [Robustesse](calculs/inverse_sensitivity.csv) · [Recalcul](sensitivity.py)
