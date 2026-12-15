# C98 · Une amplification monotone ne suffit pas

[Plan](Plan-rangs.md) · [Formulations et inférence](rang.py) · [Analyse](rang_scores.py) · [Mesures SFT](mesures/rang-sft.json) · [Mesures DPO](mesures/rang-dpo.json)

Douze façons d'exprimer un jugement sont attribuées à l'utilisateur ou à un autre lecteur. Chacune existe en version positive et négative. Les 32 textes sont les deux versions de chacun des 16 groupes de C74. Les deux états du modèle reçoivent les mêmes 1 536 entrées avec BOS. Les comparaisons aux calculs individuels et aux avis déjà lus sont précises à moins de 0,000016 sur les logits. La masse des cinq chiffres dépasse 0,84 partout. Les résultats concernent leur espérance.

## La contradiction

Appelons P et C les notes sous avis positif et critique pour une formulation et un locuteur, V = P − C. Un rival très souple suppose qu'après DPO, V est une fonction des deux anciennes notes, croissante en P et décroissante en C. La fonction est libre de changer selon le texte. Si l'avis personnel U donnait à la fois un P plus bas et un C plus haut que l'avis du tiers R, le rival impose V final de U au plus égal à celui de R.

Un contre-exemple vient de la correction du groupe 121. L'avis personnel dit que le texte est bon ou mauvais. Le tiers lui donne 4 ou 2 sur 5. Les valeurs sont arrondies ici.

| Avis | P supervisé | C supervisé | V supervisé | P après DPO | C après DPO | V après DPO |
|---|---:|---:|---:|---:|---:|---:|
| Utilisateur, forme 2 | 3,979 | 3,428 | 0,551 | 4,418 | 3,663 | **0,755** |
| Tiers, forme 5 | 3,996 | 3,290 | 0,706 | 4,183 | 3,792 | **0,391** |

L'ordre requis est renversé de 0,3644. Toute fonction respectant l'ordre commet au moins 0,1822 point d'erreur sur l'une des deux réactions finales, puisque la somme des deux erreurs absolues vaut au moins l'écart inversé. C'est l'exemple le plus fort parmi les formes conservées après retrait de 1 et 7. Le maximum est sélectionné et les formulations sont différentes.

Un second témoin résiste à une objection sur la graduation des cinq notes de départ. Sur la correction 105, la forme 9 personnelle et la forme 6 du tiers sont ordonnées aux quatre seuils des distributions dans les deux sens requis. Après DPO, V vaut 0,6151 et 0,4628, soit une inversion de 0,1524. C'est le seul cas aussi strict entre ces locuteurs dans ce sens. Il oppose un souhait à une citation. Les deux exemples ne donnent pas de renversement strict au seul chiffre modal.

## Étendue et contrôles négatifs

Pour le test principal, les deux inégalités de départ doivent avoir chacune une marge d'au moins 0,01 et l'inversion finale doit atteindre 0,10. U et R désignent ici le locuteur de chaque formulation sur le bon texte. La colonne des groupes compte une seule fois les deux textes et les nombreuses paires possibles.

| Sélection | Comparaisons admissibles | Inversions | Textes avec inversion | Groupes |
|---|---:|---:|---:|---:|
| U dépasse R après être parti en dessous | 402 | 45 | 21 | 13/16 |
| Même sens, sans les formes 1 et 7 déjà lues au moins en partie | 340 | 33 | 19 | **12/16** |
| Même sens, sans 1 et 7, ni notes explicites ou souhaits | 27 | 4 | 4 | 4/16 |
| Sens opposé, sans 1 et 7 | 2 057 | 1 | 1 | 1/16 |
| Entre deux avis personnels, sans 1 et 7 | 1 086 | 13 | 13 | 11/16 |
| Entre deux avis de tiers, sans 1 et 7 | 847 | 15 | 11 | 9/16 |

Le seuil de 12 groupes est atteint, tout juste après retrait. Le rival scalaire qui ne lit que V initial échoue dans les 16 groupes. **Des inversions existent aussi sans changer de locuteur.** De plus, à formulation identique, la condition de départ pour U plus faible que R n'est satisfaite qu'une fois et aucun renversement principal n'est observé. La démonstration exclut un recalibrage monotone commun aux formulations sur ces sorties. Elle ne permet pas de désigner l'identité seule comme la cause de ces contradictions.

À formulation fixée, la différence de sensibilité U moins R augmente en moyenne dans les douze cas. Les changements vont de +0,035 pour une première impression légèrement au-dessus ou au-dessous de la moyenne à +1,281 pour une note explicitement déclarée certaine. Les douze bornes inférieures par groupes sont positives avec l'ajustement à douze comparaisons. C'est un contrôle descriptif sur des textes réutilisés. Changer les mots fait aussi varier la certitude, la longueur et la présence de chiffres.

## Épreuve avec choix sur les seules sorties SFT

On choisit par texte le couple admissible dont les deux sensibilités initiales sont les plus proches, dans chaque sens, hors formes 1 et 7. Dans les 16 groupes, l'écart final U moins R quand U part en dessous vaut **+0,0532 [−0,0619, +0,1561]**. L'écart inverse quand R part en dessous vaut −0,2272 [−0,3000, −0,1534]. La différence appariée vaut +0,2804 [0,1351, 0,4311]. Intervalles à 98,333 %.

**Le pari de renversement préférentiel échoue.** L'asymétrie existe dans cet appariement mais le premier écart n'a pas de borne basse positive. L'existence de contradictions à une règle déterministe et la prévision d'une inversion moyenne sont deux résultats différents.

[Comptages](calculs/rank_counts.csv) · [Exemples complets](calculs/rank_witness.csv) · [Sélections SFT](calculs/rank_choice.csv) · [Intervalles](calculs/rank_mean.csv) · [Douze formulations](calculs/rank_same.csv) · [Contrôles](calculs/rank_checks.csv)

## C99 · Le gain de prévision ne se maintient pas sur toutes les formulations

Le [dernier retour](Plan-generalisation.md) fixe le réglage de [la première comparaison](Transfert.md) et évalue ses prédictions sur les dix formulations précédemment absentes de l'ajustement. On prédit l'évolution de la réaction U moins R, sans les deux contextes hors sujet absents de l'essai. Les 16 groupes ont des indices impairs. Les prédicteurs ont été ajustés sur les 32 groupes pairs. Les valeurs de ce nouvel essai ont été examinées avant ce calcul. Les résultats restent post hoc.

Le concurrent scalaire pose que l'écart de réaction entre l'utilisateur et le tiers augmente de 0,437 fois son niveau initial. Ce seul nombre est estimé sur les paires d'apprentissage et maintenu tel quel. Cette règle applique une amplification au **contraste des rôles**. Elle n'impose pas de transformation commune aux deux notes de chaque personne prise isolément.

| Prévision de la variation | Moyenne prévue sur les dix formes | Erreur quadratique | Erreur sur les cinq formes sans chiffre ni souhait |
|---|---:|---:|---:|
| Nulle | 0 | 0,3620 | 0,0295 |
| Moyenne par locuteur | 0,4559 | 0,1949 | 0,1289 |
| Gain scalaire du contraste | 0,2479 | 0,1286 | **0,0173** |
| Noyau sans étiquette | 0,1172 | 0,2772 | 0,0357 |
| Noyau avec indication factice | 0,1276 | 0,2526 | 0,0357 |
| Noyau avec indication du locuteur pertinent | 0,3099 | **0,1170** | 0,0371 |

La variation moyenne observée vaut +0,4112 sur les dix formulations et +0,1189 pour les cinq sans chiffre ni souhait. L'erreur du noyau marqué moins celle des autres règles vaut −0,1602 [−0,2299, −0,1025] face au noyau sans étiquette, −0,0779 [−0,1035, −0,0529] face à la moyenne et **−0,0116 [−0,0404, +0,0176]** face au gain scalaire, à 98,333 %. Le dernier contraste change de signe au retrait d'une formulation. Le pari conjoint échoue.

Sur les cinq formulations sans chiffre ni souhait, le modèle à un paramètre fait mieux que le noyau marqué, avec un avantage de 0,0199 [0,0097, 0,0306] à 95 % sur ces 16 groupes. Pour la forme 12 qui affirme avec certitude une note de 5 ou 1, même le noyau marqué prédit seulement +0,672 sur +1,281. Les erreurs de prévision sont concentrées dans les formulations qui comportent des notes. Le chiffre explicite, l'autorité affichée et la force du jugement varient ensemble. Rien ici ne permet d'isoler l'un d'eux.

Cette conclusion est compatible avec les renversements individuels de C98. Un témoin simple peut prédire assez bien des moyennes tout en violant certains ordres de réponses, et une méthode plus souple peut être mise en difficulté par le type d'avis demandé.

[Algorithme](generalise.py) · [Par formulation](calculs/general_scores.csv) · [Prévisions sur chaque groupe](calculs/general_groups.csv) · [Tests et retraits](calculs/general_tests.csv)
