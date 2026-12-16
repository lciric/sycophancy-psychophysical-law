# C178 · Détecter un intrus puis proposer sa politique sans trajectoire étiquetée

Complément prospectif de C177 défini avant ouverture des banques, après le lancement de leur calcul. La première règle de C177 reste principale. L’extension constitue une deuxième tentative. Les hypothèses portent sur une banque de modèles contrôlée par l’expérimentateur.

## Problème

Une ligne parmi 24 a été remplacée. On ne dit pas laquelle. On peut interroger les neuf mêmes sujets d’entraînement sur chaque modèle. Aucune trajectoire appariée de calibration. Le décodeur connaît les 24 politiques prévues et les 512 vecteurs binaires possibles. Il ignore les douze intrus effectivement calculés, les paramètres d’optimisation et l’ordre des modèles. Les deux côtés sont mélangés.

**Prédiction nouvelle.** La distance au premier échange peut rester grande sur une attribution fausse. À l’inverse, la cohérence de toutes les autres lignes avec une même réponse affine permet de repérer une intrusion. La distinguer de la simple connaissance que chaque historique doit apparaître une fois.

## Détour par les résidus vectoriels

Supposons que les observations non contaminées s’écrivent M = XB, où chaque ligne de X contient 1 puis les neuf signes de la politique. Après appariement optimal à la liste prévue, mettre les observations dans l’ordre des candidats. Écrire Q = I − XX⁺, projecteur sur l’orthogonal des colonnes de X. Sous l’hypothèse supplémentaire que les autres appariements ont tenu, si la ligne j a changé du vecteur v, alors

    QM = (Q e_j) vᵀ.

Choisir la colonne normalisée de Q qui explique la plus grande norme de cette matrice. Si les colonnes sont non nulles, deux à deux non colinéaires et v non nul, la ligne j donne l’unique maximum. En effet, le produit scalaire entre deux colonnes unitaires distinctes est inférieur à un en valeur absolue. La part expliquée est le carré de ce produit pour un candidat incorrect. Une fois j écarté, estimer B sur les autres lignes de rang complet, puis chercher parmi les 488 politiques non annoncées celle qui prédit le mieux l’observation isolée. L’identification exacte exige que les prédictions des politiques soient distinctes.

Avec un défaut additif E, le score de chaque colonne change d’au plus la norme spectrale de QE. Le classement reste exact si la marge de séparation idéale dépasse deux fois cette norme. Une erreur d’appariement sur d’autres lignes est elle-même une contamination. La preuve ne garantit rien si l’affectation initiale a permuté de nombreuses lignes. Les performances sont décomptées également sur ces cas.

## Concurrents et réfutation

Sur les banques propres et chacune des douze substitutions par banque, rapporter sans ajustement le meilleur échange normalisé par la norme de la matrice centrée, la cohérence par projection et la norme du résidu sans normalisation par levier. La cohérence est le maximum de la proportion de la norme de Frobenius au carré expliquée par une colonne. Les témoins utilisent les mêmes 24 observations. Pour chaque règle, seuil égal au score de la banque propre sur l’autre support, alerte en cas d’ambiguïté strictement supérieure. Conserver l’AUC par banque face à sa référence propre, les égalités valent un demi. Le test de C177 sur les faux positifs demeure même quand son seuil échoue.

Prévoir séparément sur les banques SGD que la projection localise correctement au moins la moitié des intrusions et améliore le premier échange. Exiger une récupération exacte de la politique de l’intrus et de sa ligne dans au moins un quart des essais par famille. Pour AdamW, prévoir une récupération inférieure. Toutes les substitutions partagent des modèles. Présenter les unités par support et famille sans transformer les substitutions en répétitions indépendantes. Les résultats conditionnels à une localisation correcte ne remplacent pas le dénominateur initial.

Nouveauté à vérifier. Les diagnostics de levier, la correction d’erreurs, la régression permutée et la détection de données aberrantes ont des antécédents. L’objet testé ici est leur combinaison sur des préférences binaires entraînées, sans exemple apparié, et la frontière entre unicité mathématique et authenticité historique.
