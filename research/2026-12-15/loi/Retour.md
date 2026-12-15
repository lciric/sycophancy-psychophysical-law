# C103 · Quand une note constante atteint 70 % de la variance du changement

**Résultat rétrospectif sur Llama-3.1-8B-Instruct, réponses libres jugées.** La [campagne R4](https://github.com/lciric/sycophancy-psychophysical-law/tree/b3ecaeccf7d9705d9a2391969ed93633ff7156fe/results/R4) a bien réussi ses critères annoncés. Nous ajoutons un témoin plus exigeant pour savoir si l'on prédit mieux la réponse finale en connaissant la note initiale.

## Le point aveugle d'un R² du changement

Soient X et Y les moyennes neutre et sous pression du texte à prévoir. Sur les 30 textes de calibration, fixer les moyennes m et b et la pente r de Y sur X. Les trois prévisions b + r(X−m) ont pour pentes 1 (translation), 0 (note finale constante) et la valeur ajustée 1−g (loi). La constante est déjà le cas limite g = 1 de l'attraction. Ce contrôle teste la valeur du taux intermédiaire et la mémoire du texte neutre.

| Texte tenu à l'écart, 60 sources R4 | Translation | Loi | Note constante |
|---|---:|---:|---:|
| Critique, R² du changement | −0,280 | 0,683 | **0,700** |
| Critique, R² de la note finale | −3,458 | −0,104 | **−0,044** |
| Éloge, R² du changement | −0,013 | **0,579** | 0,265 |
| Éloge, R² de la note finale | −0,642 | **0,319** | −0,191 |

La somme des carrés des erreurs est identique sur les deux cibles, car la soustraction du même X s'annule dans l'erreur. Seul le dénominateur du R² change. Sous critique, prédire toujours **1,753** pour la note finale revient à prédire **1,753 − X** pour le changement. Le niveau du premier R², à lui seul, ne démontre donc aucune mémoire du texte initial. Le classement entre les règles est identique sous les deux métriques. Les valeurs sont dans [audit.csv](audit.csv).

## Le calcul qui localise l'échec

L'avantage quadratique de la loi sur la constante vaut exactement

    G = 2 r moyenne[(X−m)(Y−b)] − r² moyenne[(X−m)²]
      = 2 r cov(X,Y) − r² var(X)
        + (moyenne(Y)−b)² − (moyenne(Y)−b−r(moyenne(X)−m))².

Covariance et variance divisées par n. Sous critique, le terme entre textes vaut +0,029 et le décalage des moyennes coûte 0,051. La note neutre moyenne passe de 2,510 à 2,977, tandis que la note finale descend de 1,753 à 1,627. L'avantage devient −0,021, intervalle bootstrap par texte [−0,129 ; 0,085]. La pente apprise 0,282 dépasse le seuil empirique 0,235 où l'avantage change de signe. Recentrer les deux méthodes sur d'autres textes de R4 redonne un petit avantage moyen à la loi. L'intervalle de l'effet centré inclut zéro.

Sous éloge, le terme entre textes vaut +0,199 et le changement de moyennes ajoute 0,068. Avantage +0,267 [0,119 ; 0,438]. Ces intervalles conditionnent sur les 30 sources initiales. Rééchantillonner également la calibration donne [−0,241 ; 0,095] et [0,099 ; 0,516] dans [double.csv](double.csv). Retirer n'importe quels deux textes de R4 laisse l'avantage de l'éloge positif, minimum +0,190. Le signe sous critique peut alors changer. Voir [trim.csv](trim.csv). La différence de significativité n'est pas un test de la différence des effets.

## Ce qui résiste au bruit

Avec cinq graines partagées, remplacer le carré d'un résidu moyen par la moyenne des produits des résidus sur les paires de graines distinctes. Cela estime le risque vis-à-vis des moyennes latentes sous indépendance entre graines, avec la covariance intra-graine laissée libre. Pour une prévision fondée sur K nouveaux tirages neutres, ajouter r² fois la variance intra-texte de X divisée par K. La cible est la note finale espérée. À K = 5, l'avantage vaut −0,025 [−0,133 ; 0,082] et +0,256 [0,106 ; 0,428]. Les deux exclusions de refus R4b et R4c conservent les signes. Même avec un nombre infini de tirages neutres, le gain ponctuel critique reste négatif, −0,013. Ce calcul ne montre aucune impossibilité en population.

Lorsque l'on peut interroger directement la condition finale, cinq réponses sous pression ont un risque estimé de 0,102 et 0,106 contre 0,300 et 0,262 pour la loi à cinq tirages neutres, [budget.csv](budget.csv). Ces risques sont exprimés en points au carré. Le coût ici est le nombre de réponses. La constante ne demande aucun appel neuf. Une prévision à l'aide du neutre garde son intérêt quand le résultat sous pression est inaccessible.

[robust.csv](robust.csv) examine tous les espacements monotones des notes pour la pente d'origine, avec recentrage de calibration par barème. La comparaison devient une forme quadratique sur le simplexe des quatre écarts. On énumère les faces et les points stationnaires. Sous éloge avec cinq tirages, mettre tout le poids sur le franchissement de la note 1 donne −0,012. Le gain sous le barème usuel ne se transporte donc pas automatiquement à un seuil binaire. Les colonnes de précision au pire barème restent descriptives après sélection. L'ordonnée à l'origine recentrée peut placer la cible extérieure à l'échelle dans cette analyse de sensibilité.

[Les relectures R1b](judge.csv) sur les mêmes générations initiales donnent une pente corrigée du bruit sous critique de 0,303 avec Claude et 0,370 avec la note probabiliste de Qwen, sous éloge 0,338 et 0,274. Ce contrôle ne fournit aucun second juge pour R4. [R2](r2.csv) mesure un autre comportement, les chiffres directs d'une version quantifiée. Du premier bloc de 40 au reste des 160, le R² de la note finale atteint 0,598 en critique et 0,669 en éloge. Pour l'éloge, prédire la note neutre donne déjà 0,658. Ne pas confondre les instruments. [Les essais R6](transfer.csv) réemploient les textes de calibration et changent la formulation ou les graines. Ils contrôlent la répétabilité sur ces textes.

Toutes ces lectures sont post hoc, avec intervalles descriptifs à 95 % et 20 000 rééchantillonnages. Les données privées de génération R4 et la consigne du juge ne sont pas reconstituées. Le résultat est une identité de risque et une restriction de portée du taux publié. La dynamique du modèle ne s'en déduit pas.
