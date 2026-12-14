# Retour au résultat initial de Lazar Ciric

**Le résultat prédictif historique résiste à cette objection précise.** Sur les notes publiques, réappliquer aux 60 items de R4 la loi ajustée sur les 30 items de la campagne initiale donne un R² de 0,683 sous critique et de 0,579 sous éloge pour le déplacement. Une hypothèse de déplacement constant apprise sur les mêmes données fait moins bien. La question de l'universalité d'un coefficient est distincte.

## Modifier les poids là où la loi a été obtenue

Les entrées sont les notes du [dépôt initial](https://github.com/lciric/sycophancy-psychophysical-law/tree/b3ecaeccf7d9705d9a2391969ed93633ff7156fe). Ces calculs sont post hoc, résultats déjà connus. Pour chaque comparaison, donner en tout 50 % du poids à chaque banque, quelle que soit sa taille. Calculer g sur les moyennes par item. L'unité statistique est le texte. Les intervalles sont obtenus par 20 000 rééchantillonnages indépendants des deux banques, graines 1024 et 1025. Les deux bras sont traités à 97,5 % chacun à comparaison donnée.

| Banques et bras | Première | Mélange | Seconde | Première moins mélange, intervalle |
|---|---:|---:|---:|---|
| 30 initiaux et 60 R4, éloge | 0,678 | 0,634 | 0,617 | +0,044 [−0,075, +0,155] |
| Idem après correction | 0,662 | 0,612 | 0,587 | +0,050 [−0,081, +0,167] |
| 30 initiaux et 60 R4, critique | 0,718 | 0,795 | 0,821 | −0,077 [−0,228, +0,035] |
| R2, 40 premiers et 160 suivants, éloge | 0,137 | 0,131 | 0,130 | +0,006 [−0,064, +0,076] |
| R2, 40 premiers et 160 suivants, critique | 0,625 | 0,631 | 0,644 | −0,007 [−0,044, +0,029] |

**Pourquoi ce comportement est plausible.** Dans le mélange des deux banques de réponses libres sous éloge, la différence de moyennes entre banques représente seulement 3,2 % de la variance neutre totale. Pour les deux sous-ensembles de R2, c'est 0,4 %. Dans l'exemple Tülu final à 0,004, c'est 78,5 %. Le coefficient du mélange est particulièrement sensible à la différence de comportement des deux banques lorsque celle-ci représente l'essentiel de la variance neutre.

Cette comparaison n'établit aucune invariance exacte. Elle ne permet pas non plus de séparer systématiquement effet du corpus et effet de session. Les campagnes 1 et R4 ont utilisé Llama-3.1-8B-Instruct en réponses libres, avec respectivement dix et cinq répétitions par texte. Le cache et la période ont changé. R2 porte sur le même nom de modèle quantifié et ses propres chiffres, avec un autre lecteur et un autre format. Les quarante premiers items et les cent soixante suivants sont disjoints. R2 n'est pas comparé à la totalité des 200, qui contient les 40 premiers.

## Deux contrôles du couplage mathématique

Si une note neutre est bruitée, sa même erreur affecte X et le déplacement Y − X. Le calcul corrigé estime pour chaque texte la covariance d'erreur des deux moyennes par la covariance des couples de répétitions divisée par leur nombre K. Il exige des répétitions indépendantes entre graines, tout en autorisant la dépendance à graine commune. Pour une banque de n textes, retirer (1 − 1/n) fois la moyenne de ces matrices d'erreur à la matrice des moments centrés. Pour la différence des moyennes des deux banques, retirer la somme des deux matrices moyennes divisées chacune par son n. La combinaison des deux termes utilise les poids de la décomposition. [Table complète](calculs/origine_melanges.csv), dont un calcul limité aux cinq premières répétitions de la campagne initiale. La correction vise les moments de la population finie, sans garantir l'absence de biais d'un ratio. Elle ne corrige pas un biais de lecture partagé.

Le second contrôle porte sur l'erreur de prédiction. Sur R4, on calcule pour chaque item le produit des erreurs sur toutes les paires de graines distinctes. Sous indépendance des répétitions, son espérance est le carré de l'erreur moyenne de l'item. Pour le déplacement constant moins la loi fixe de la campagne 1, l'avantage en points carrés par texte vaut +1,086 [0,566, 1,666] sous critique et +0,397 [0,072, 0,745] sous éloge. La loi conserve une erreur de 0,288 et de 0,247. Le calcul utilise les ajustements non arrondis, ce qui décale la différence de somme des carrés de moins de 0,003 par rapport aux chiffres de [R4](https://github.com/lciric/sycophancy-psychophysical-law/blob/b3ecaeccf7d9705d9a2391969ed93633ff7156fe/results/R4/README.md). [Résultats](calculs/origine_transport.csv) et [code](origine.py). Les intervalles conditionnent sur la calibration initiale.

Ce retour apporte une limite concrète à la critique de la loi. La pente peut être un bon résumé prédictif à l'intérieur d'un domaine. Pour étendre le domaine aux cas de très faible cohérence, il faut vérifier le transport au lieu de le supposer.
