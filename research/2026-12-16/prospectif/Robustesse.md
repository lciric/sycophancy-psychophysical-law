# C191 · Ce qui résiste à la perte d’information

## Catalogue annoncé et exact

Sur trois familles, deux supports et deux optimiseurs, les douze affectations de 24 modèles correspondent entièrement aux historiques exécutés. Pour ces 288 lignes, le tri indépendant de chaque colonne, même informé de la fréquence exacte de chaque signe, donne quatre vecteurs entièrement justes. Les colonnes permutées indépendamment en donnent 16 et l’inversion de leur ordre 61. La réussite est donc nettement liée à l’organisation jointe des marges. La comparaison porte sur les mêmes lectures, 216 marges par banque. L’affectation utilise la connaissance de la liste complète. Les supports ont les mêmes signes d’une famille à l’autre, et une seule permutation témoin par banque a été tirée. Ces nombres ne donnent pas un taux industriel de succès.

Les douze attributions admettent un certificat de stricte unicité à la précision des mesures. Le plus petit rayon est légèrement supérieur à 0,000164 logit. Les témoins à comparaison dupliquée perdent le certificat. Les variations flottantes infimes entre réseaux ne suffisent pas à distinguer les deux attributions quand on interroge deux fois le même texte. Le compte naïf de 24 bonnes réponses peut encore s’afficher par départage. L’unicité vaut pour l’objectif maximisé et le catalogue donné.

## Catalogue mensonger

Les deux supports propres s’alarment à tour de rôle sous la règle de seuil C177. Six fausses alertes sur douze. Les douze aires de classement du premier échange sont pourtant comprises entre 0,75 et 1. Une bonne discrimination au sein d’une banque ne donne pas un seuil transportable.

Avec C181, aucune des douze banques propres ne déclenche l’alarme du facteur quatre. Sur les douze substitutions supplémentaires par banque, en descente simple, 56 localisations sur 72, 40 récupérations de la ligne et du nouvel historique, 39 triplets complets émis sur 72. Sous AdamW, 62 localisations sur 72 quand on suppose qu’il y a un intrus, 20 triplets corrects avant seuil et un seul effectivement émis. Ces cas partagent les mêmes réseaux, sans indépendance entre substitutions. Les critères par banque sont manqués. Les 576 tests de retrait sont contrôlés par réaffectation directe sur un témoin exact et la mise à jour des résidus par 576 régressions explicites. Le zéro signal doit donner une abstention.

## Catalogue totalement absent

Sur 36 réseaux en descente simple, les six comptes de lignes entièrement justes sont 36, 36, 0, 3, 36 et 8 dans l’ordre SmolLM2, Pythia puis DistilGPT2. Sous AdamW, 14, 18, 1, 1, 1 et 19. Il faut connaître les comparaisons d’entraînement et lire les marges. Le décodeur à information moindre est parfois performant, mais réfuté dans sa généralité.

## Pourquoi le plan en étoile aide

Voici une garantie de stabilité locale du décodeur de [C188](DemiCube.md). Dans le modèle exact, pour une hypothèse de centre, les différences divisées par deux forment une matrice D de rang plein. La distance minimale de RD au cône symétrique positif, parmi les permutations signées R, est strictement positive pour chaque faux centre. Sinon le rang plein donnerait une matrice définie positive et donc une seconde explication en étoile, contraire à l’unicité. Appeler δ la plus petite distance non normalisée sur ces faux centres et U la plus grande norme de Frobenius des matrices de différences exactes. Appeler k la norme du vrai noyau K.

Une erreur de norme deux au plus ε par ligne observée perturbe les matrices de différences d’au plus √p ε en norme de Frobenius. Noter cette dernière quantité e. Pour le vrai centre, l’orientation par la trace reste correcte si ε est inférieur à la moitié de la plus petite valeur propre de K. En effet, sur toute colonne modifiée par une permutation signée la perte de trace est au moins cette valeur propre en moyenne, par l’identité de C185. Le gain dû au bruit est au plus 2ε par colonne modifiée. La distance au cône est 1-lipschitzienne et les permutations signées sont des isométries. Une condition suffisante de sélection du vrai centre est donc

    e < k    et    e / (k − e) < (δ − e) / (U + e).

À noyau fixé, il existe ainsi un voisinage non nul de récupération garantie. La borne dépend de paramètres exacts inconnus dans la plupart des applications. Elle ne constitue aucune certification de l’histoire réelle de Tülu. Si les marges viennent d’un nombre fini de pas de descente commune, avec noyau de premier ordre défini positif et terme de reste négligeable devant le pas, le critère tient pour tout pas positif assez petit en arithmétique réelle après recentrage et remise à l’échelle. Une quantification fixe peut annuler ce bénéfice.
