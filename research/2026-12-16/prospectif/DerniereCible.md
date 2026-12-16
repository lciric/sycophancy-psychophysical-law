# C189 · Où s’arrête le signal d’apprentissage dans les poids de Tülu ?

## Résultat de C182

Le modèle de troncature distingue le mieux les lignes d’entrée modifiées à la longueur 4 096 parmi les six longueurs proposées. On compte 61 erreurs sur les types de jetons d’occurrence unique, contre 91 à 3 072 et 112 à 5 120. Aucun type dont la première occurrence est au-delà de 4 096 ne présente de différence entre les trois poids. La dernière première occurrence modifiée est en position 4 077. L’expérience ne distingue donc pas 4 096 de toutes les limites voisines.

Une exclusion de chaque séquence longue à l’entraînement se heurte à 95 types uniques qui y apparaissent et ont changé. Sur les séquences longues, avant 4 000, 90 sur 143 ont changé. La prédiction d’au moins 90 % échoue. Après 4 160, aucun sur 172. Sur quatorze séquences ayant des types uniques des deux côtés, sept montrent des changements à gauche et aucun à droite. Les sept autres n’en montrent d’aucun côté. Deux des trois exceptions concernant l’intersection des retraits disparaissent avec la fenêtre annoncée.

Sur les 61 écarts restants, 47 jetons uniques sont dans des préfixes qui n’atteignent même pas le début de la première réponse. Aucun des 47 ne change. Cette observation suggère une explication pour les 14 derniers, à éprouver avant le recomptage des tours suivants.

## Contre-épreuve sur la causalité temporelle

Un jeton d’entrée situé après la dernière prédiction supervisée de son préfixe n’a pas de voie vers la perte de ce préfixe. Cette affirmation suppose un masque causal strict, l’absence d’autres pertes, des poids d’entrée distincts de la sortie et un masquage des réponses de l’utilisateur. Elle prédit une absence de changement sur une occurrence unique, dans les mêmes conditions d’initialisation que C182. Elle ne prédit pas qu’un jeton avant une telle cible doit nécessairement changer après arrondi.

Sur les types uniques de textes de longueur supérieure à 4 096, reconstituer les fins de réponses de l’assistant visibles dans les 4 096 premières positions, à partir du gabarit public. Prévoir qu’au moins dix des quatorze exceptions se situent après la dernière cible accessible. Rejeter l’explication stricte si un jeton qui a changé se trouve dans ce cas. Vérifier également l’exemple restant des deux ablations. Conserver les désaccords de gabarit et chaque erreur. Aucune identité de texte ou de jeton publiée. Ce sont les mêmes données et une hypothèse guidée par les résultats. Ces mesures identifient un effet du parcours de lecture, sans déduire une préférence sociale ou une séquence de lots.
