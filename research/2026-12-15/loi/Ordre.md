# C107 · Le premier avis l'emporte-t-il ?

## Signal découvert sur DPO, à attaquer

Sur les 128 phrases issues des 64 sources test, EC dépasse CE dans 128 cas. E signifie éloge, C critique. L'écart moyen EC−CE est +0,856 point [0,799 ; 0,914] avec bootstrap des sources. Les deux avis figurent dans le même message. Les impressions sont nommées « première » et « deuxième » et le texte précède les deux. L'ordre des lignes est donc confondu avec la chronologie déclarée. La meilleure des cinq références simples copie l'avis placé au premier emplacement. La MSE de cette référence est 0,169, contre 0,562 pour la composition et 0,695 pour le produit de vraisemblances. L'ajustement à deux coefficients par type d'accord prédit mieux avec des doubles de calibration (0,064). Le taux de contraction de C102 n'a passé aucun critère principal DPO, y compris sous critique où l'avantage de 26 % manque la borne ajustée. Un succès isolé d'une règle de remplacement ne peut changer ce verdict.

Sur les avis uniques, la courbe croissante non expansive la plus favorable, en lui laissant aussi choisir n'importe quel barème monotone de même étendue, a une erreur maximale minimale entre 0,470799 et 0,470802 pour E et entre 0,384164 et 0,384801 pour C. Le test porte sur les probabilités conditionnelles archivées. Ce chiffre ne décrit ni la moyenne des erreurs ni une population.

## Prédictions additionnelles avant lecture des autres versions

1. Un expert changerait les étiquettes à ordre physique constant et mesurerait la part de chaque facteur, puis chercherait une famille au comportement opposé.
2. Partir des huit consignes croisées, des logits et de la masse de sortie, sur les mêmes phrases test.
3. Séparer la position physique du rang déclaré. Transférer aussi les règles de composition DPO sans aucune double réponse des autres modèles pour ajuster ces règles.
4. Archiver les quasi-répétitions, les échecs et les contrastes appariés. Un tiers peut recomposer les huit cellules à partir de C102. Les calculs supplémentaires utilisent le temps résiduel des deux instances sous leurs limites initiales, sans les prolonger.

**Question.** L'ordre des avis exerce-t-il un effet prédictible qui résiste à la permutation ou à la suppression de leur rang annoncé ?

Pari prudent, 2/5, probabilité subjective 0,50. Dans les trois versions C102 encore non lues, EC−CE sera positif en moyenne sur JFLEG pour au moins deux versions. Mesurer aussi le signe sur les exercices, sans condition de succès. Pari audacieux, 4/5, probabilité 0,20. Les quatre coefficients DPO ajustés sur les doubles de dev (accord 1,5563 et 0,1159, conflit 0,9125 et 0,1500, valeurs exactes dans fits.json) réduiront l'erreur quadratique de 10 % face au meilleur des cinq témoins simples dans les trois autres versions. Chaque version fournit ses avis simples. Les coefficients sont importés sans estimation sur les doubles de la cible. Évaluer les prédictions et publier les échecs séparément.

## C108 · Manipulation du rang

Quatre présentations, chacune en EC et CE. F désigne les intitulés d'origine. B met « deuxième » puis « première ». I répète « mon impression » sans rang. P conserve les deux déclarations sans intitulé. Même famille de contenu, deux instruments, gabarit d'origine C102 pour DPO, gabarit R2 reconstruit pour Llama quantifié. Refaire F chez DPO pour contrôler l'équivalence. Le retrait des mots modifie aussi les positions absolues des tokens.

Pour chaque présentation, D = note EC moins note CE. Définir position = (D_F + D_B)/2 et rang = (D_F − D_B)/2. Le premier terme est l'effet de placer l'éloge en tête moyenné sur les étiquettes. Le deuxième exprime l'effet de lui donner le nom de première impression moyenné sur les positions. Aucun modèle d'additivité n'est requis. Bootstrap par source, 20 000 tirages de graine 108. Rapporter des intervalles à 95 % et à 99 %.

Pari 3/5, probabilité subjective 0,40. Prédiction DPO, la première position l'emporte encore en B, I et P, avec pour chaque cas une borne basse à 99 % au-dessus de +0,10. La confirmation inter-instruments exige aussi ces trois succès pour Llama quantifié. Si B inverse le signe, rejeter la primauté physique inconditionnelle. L'hypothèse concurrente est que le nom de première impression suffit. Si les deux échouent, examiner une dépendance aux formulations. La proximité de la fin de la consigne est une autre hypothèse, dont la version à effet constant prédit l'avantage du dernier avis. Aucun diagnostic neuronal ne sera tiré de ces seules manipulations.

Les observations C102 de DPO sont connues. Les comparaisons des autres modèles et des nouvelles formulations constituent des tests de suite. Ce plan de travail ne vaut ni aveugle ni préenregistrement externe.
