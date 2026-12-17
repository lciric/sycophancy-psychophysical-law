# Quatre pas et une rotation à trois · décision de travail

17 décembre 2026. G ultime réformé et complément H du 17. Détour théorique motivé par l’objection de [C219](../rotation/Exemple.md). Les signes du contre-exemple et l’ordre des exemples sont connus. La dérivation par secteurs est déjà envisagée au moment où cette note est écrite. Ni préenregistrement ni validation extérieure.

1. Un spécialiste distinguerait la diminution de la perte globale et une limite de courbure portant sur la fonction. Il préciserait ce que cette limite permet de reconstruire, sans supposer la convergence.
2. Partir de la mise à jour, des trois vecteurs de signes, de la matrice du modèle linéaire et des deux taux de C219. Aucune nouvelle observation de réseau nécessaire.
3. Écrire la dynamique des différences entre deux entraînements comme une suite de contractions. Borner la différence entre ces déplacements et une réponse commune de direction fixe. Passer des différences au classement de trois affectations. Tenter aussi la permutation de longueur quatre et un nombre de pas supérieur.
4. Un lecteur peut vérifier séparément les inégalités en dimension quelconque et les produits rationnels du contrôle. La comparaison de référence reprend les mêmes signes, quatre gradients par entraînement, même matrice et même initialisation, avec deux taux. Garder la version trompeuse avant de passer au témoin.

**Question.** Pour un objectif convexe commun auquel on soustrait un terme linéaire propre à chaque histoire, existe-t-il un régime de pas garantissant qu’aucune rotation de trois fiches ne bat la réalité après quatre pas ?

* Prudence, 3/5. La réponse devrait être positive à très petit pas. Rival immédiat, la seule contraction accumulée peut être trop faible pour donner une borne de signe. Vérifier les constantes, conserver les bornes négatives.
* Ambition, 5/5. Aller jusqu’au pas inverse de la borne de courbure. Une seule rotation positive respectant les conditions éliminerait la proposition. Une borne insuffisante ne l’élimine pas. Tester si le même argument couvre les deux fois plus grands pas qui suffisent à la descente de la perte.
* Piste minoritaire. Avec davantage de fiches, la pente entre deux états peut rester bien orientée et la somme sur un long cycle favoriser une correspondance fausse. Séparer échec de preuve et exemple réel.

Budget local. Une dérivation, une vérification rationnelle reproductible, pas de calcul lourd supplémentaire. Les comparaisons de pas ont un coût d’apprentissage égal. Le contrôle Torch du réseau de langage appartient à C220 et reste indépendant de cette question de preuve. Le filtre de maturité préserve le régime garanti même si la borne ne couvre pas le témoin. Il élimine toute prétention sur un réseau dont la réponse varie non linéairement avec les poids.
