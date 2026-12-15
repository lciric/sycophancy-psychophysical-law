# C71 · Intervenir sur la totalité des poids

Les poids SFT et DPO sont publics. C61 à C69 favorisent la version de novembre et une permutation particulière. Les longueurs des 64 demandes de C65 sont connues. Aucune marge de ces deux variantes ni aucune nouvelle mise à jour n'a été lue à l'écriture de ce plan. Les expériences C58 sur deux matrices et deux lots et les observations natives avec BOS sont connues. Le test suivant est réduit en durée et en corpus. Il élargit l'ensemble des poids entraînables à toute la version supervisée de 8 030 326 784 paramètres.

## Choix avant les calculs

Parmi les 16 demandes de chacune des quatre sources de C65, choisir les trois qui minimisent le maximum des longueurs de paires entre versions, comptant deux fois le prompt. Départager par l'indice de C65. Le coût d'écriture des moments de l'optimiseur sur disque limite le nombre de pas. Au sein des 12 demandes, trier par rang de l'exemple de novembre dans le calendrier de C69. Utiliser cet ordre pour les deux versions de données. Le calendrier fixe seulement l'ordre relatif, sans faire passer ces mini-lots pour des lots historiques.

Partir chaque fois des mêmes poids SFT. Tout est modifiable, y compris les deux matrices de vocabulaire, les 32 blocs et les normalisations. Trois mises à jour successives de quatre paires. Perte DPO à moyennes de log-probabilités, référence fixe SFT, β = 5, sans BOS en entraînement, Adam sans décroissance ni écrêtage, b₁ = 0,9 et b₂ = 0,999, epsilon 10⁻⁸. Taux aux trois pas 5 × 10⁻⁷, 10⁻⁶/3 et 5 × 10⁻⁷/3. C'est une courte descente à partir du maximum de la recette, sans les pas d'échauffement. Les calculs CPU utilisent FP32. Comparer les nouvelles marges de référence à celles de C65. Vérifier la mise à jour en la confrontant à Adam de PyTorch sur une sonde numérique et à une passe ordinaire sur des données de même structure. Consigner le nombre de paramètres ayant reçu un gradient, les normes, les pertes et les marges après chaque parcours. La comparaison de la dernière marge avec la marge initiale est une vérification d'ajustement, sans évaluation hors entraînement des préférences.

## Traitements

- Archive de novembre, préférences réelles, puis toutes inversées.
- Mêmes paires, signes brouillés par permutations de deux signes positifs et deux négatifs par mini-lot, graine NumPy 625170, puis tous leurs opposés.
- Réponses alternatives de février pour les mêmes demandes, préférences réelles et inversées.

Chaque orientation a son propre calcul complet de la trajectoire, mêmes états initiaux, mêmes positions, mêmes mini-lots et même nombre de rétropropagations. Les signes de novembre sont testés à texte et calcul constants. Changer les réponses pour février conserve le nombre de paires et d'étapes, mais le nombre de jetons peut différer. Le contraste entre archives change le contenu des réponses et ne constitue pas un effet pur de l'étiquetage.

## Retour à l'effet de locuteur

Utiliser les 16 groupes de C63 sans BOS. Calculer Q sur le modèle modifié entier puis, sur SFT intact, en ne lui donnant du modèle modifié que les valeurs des 43 premières positions du préfixe. Cette seconde intervention est définie par la même frontière que C63. Préserver les clés et toutes les valeurs du reste du texte. Comparer à la hausse historique et à la greffe DPO vers SFT sur les mêmes groupes. Conserver la lecture en pente des logits et au chiffre modal, ainsi que les effets des quatre avis séparés.

**Pari risqué.** Avec Z la demi-différence de Q entre un traitement et son inverse, demander simultanément Z réel de novembre positif dans le réseau entier, Z réel positif dans la greffe seule et |Z réel de la greffe| supérieur à |Z brouillé de la greffe|. Bornes inférieures positives à 98,333 % par contraste, tirages de C63. Un succès indiquerait un effet du sens des préférences pour ce calendrier et cet ensemble. Il ne prouverait pas une supériorité sur la population des signes brouillés. La variabilité de l'échantillonnage des textes n'est pas celle des lots ni des modèles.

S'il y a échec, distinguer l'absence de changement, le changement de direction, l'absence de privilège du signal et une défaillance numérique. La réponse de février sert de rival descriptif. Le traitement intégral ne permet pas de déduire par extrapolation la taille de l'effet de plus de deux mille pas. La limite d'exécution de l'hôte est conservée. Publier tout arrêt et les données des traitements complets.
