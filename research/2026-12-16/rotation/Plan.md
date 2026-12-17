# C219 · Quand la rotation apparaît-elle ?

Décision locale, 17 décembre 2026. G ultime du 17 décembre, complément H pour le choix de l’organisation. Le triplet 48, 52 et 120 est choisi parce qu’il impose la borne après quatre pas de C218. Les marges initiales, les pertes d’entraînement et les résultats finals sont exposés. Le gain de rotation sur les marges après les pas intermédiaires ne figure pas dans ces archives. Il s’agit d’un diagnostic sur cas sélectionné, sans échantillon de confirmation.

1. Un spécialiste ferait varier le nombre de pas et leur amplitude séparément, suivrait le signe et la taille de l’anomalie et contrôlerait la réimplémentation avant de l’interpréter.
2. Partir des poids publiés exacts, des jetons et signes du lot complet des sept demandes, des pertes antérieures aux mises à jour et des marges terminales du calcul initial.
3. Reprogrammer le réseau sans dépendance au code de formation original. Vérifier la direction des dérivées par quotient symétrique aux taux minuscules. Vérifier la prédiction de la réponse linéarisée et les marges à la fin. Distinguer une mise à jour isolée de taille quadruple, quatre pas ordinaires et seize quarts de pas, à temps de gradient nominal commun. Le coût en gradients diffère. Pour une comparaison à quatre évaluations, la règle à un pas peut répéter la mesure au point initial, sans réutiliser le gradient en un nouveau point.
4. Un tiers peut relire les signes et les sorties, changer le moteur de calcul ou exécuter le programme Torch avec les mêmes identifiants. Le nouvel environnement ne vaut pas une répétition indépendante d’un tirage de formation.

## Question et risques

Le gain est la somme sur les trois modèles des produits de leur marge par les signes de la fiche suivante moins ceux de la fiche réelle. Une valeur positive favorise la fausse histoire. La formule au premier ordre de C218 prédit un gain négatif ou nul. Le faux préalable est la rotation qui bat tous les échanges simples du trio après quatre pas. Contrôle positif de l’outil, un tableau où chaque modèle répond ses signes doit donner un gain négatif pour toute rotation non triviale. Contrôle négatif, réindexer les lignes sur la vérité et son faux.

**Prudent 3 sur 5.** Attente de marges initiales à moins de 0,001 logit et finales à moins de 0,01 logit du moteur précédent au taux archivé. À défaut comparer les chemins, ne pas annoncer un rejeu concordant. Publier les erreurs pour toutes les coordonnées du trio. Conserver un seuil d’insensibilité de 0,01 sur le gain pour l’interprétation du signe.

**Radical 5 sur 5.** La trajectoire produirait le changement de signe, sans qu’un seul déplacement équivalent suffise. Prédiction que le premier pas réel n’a pas encore le signe final, que le pas quadruple n’a pas ce signe et que la subdivision du temps d’apprentissage conserve l’anomalie. Une seule contradiction réfute cette version conjointe. Branche minoritaire, une courbure immédiate à grande amplitude. Le taux de base et le nombre de pas ont été choisis avant cette reprise et sont identiques dans les trois histoires. Si le test est informatif, examiner les deux autres couples de C218 comme seconde épreuve post hoc.
