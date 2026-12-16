# C181 · Peut-on réparer un catalogue faux sans calibration ?

Extension décidée pendant le calcul, avant lecture des nouvelles banques. C177 et C178 restent évalués selon leurs critères. Une faille de leur seuil est prévisible sans aucune observation. Si deux scores propres diffèrent et que chacun sert de seuil à l’autre, exactement un des deux déclenche l’alarme. Les faux positifs atteignent alors 50 % sur la paire. Conserver cet échec, et tester séparément la règle sans aucune banque d’étalonnage ci-dessous.

## Deux tentatives

La projection C178 peut se tromper si une substitution a provoqué une chaîne de déplacements dans l’affectation. Voie prudente, audace 2. Retirer tour à tour une observation i et une préférence annoncée j. Sur les 23 lignes restantes, refaire l’affectation optimale de C176, estimer une fonction affine des neuf signes et choisir la paire retirée de plus faible erreur résiduelle quadratique totale. Prédire le vecteur de signes manquant dans la liste des 488 possibilités externes par distance à la prédiction de cette fonction.

Voie radicale, audace 5. Pour chaque couple i, j, réinsérer virtuellement chacune des 488 possibilités dans la régression et choisir le triplet de plus faible erreur totale. Exiger une réduction d’au moins un facteur quatre de l’erreur quadratique par rapport à la banque annoncée pour déclarer une intrusion. La recherche porte sur 281 088 hypothèses avec les mêmes 216 marges que les témoins. Le calcul du décodeur est supplémentaire. Aucune trajectoire appariée fournie. Il ne voit ni graine ni liste des intrus produits.

Si B est le coefficient ajusté sur les 23 autres lignes et X leur matrice de signes avec constante, réinsérer le couple (x,m) ajoute à la somme des carrés

    ||m − xB||² / (1 + x (XᵀX)⁻¹ xᵀ).

L’identité suit de la minimisation, en la correction H de B, de ||XH||² + ||m − xB − xH||². Vérifier les rangs et confronter la formule au réajustement direct. L’optimisation conserve la restriction de l’affectation sur les 23 autres par produit scalaire. Elle ne recherche pas toutes les permutations de la régression.

## Mort du résultat

Avant les mesures, injecter un cas sans signal puis un code affine exact avec une ligne altérée. Sur chaque banque de C178, conserver les douze substitutions originales. Réserver en plus les positions 12 à 23 avec les douze mêmes intrus en ordre inverse. Ce sont de nouvelles combinaisons de trajectoires déjà communes. Ni les banques ni les substitutions ne constituent des réplications indépendantes de chaque position.

Prédiction pour le lot complet SGD, retrouver ensemble la ligne, le vecteur absent et le vecteur ajouté dans au moins 9 des 12 substitutions supplémentaires par banque, dépasser ou égaler la projection pour la récupération ligne et intrus, et conserver zéro alarme sur les banques propres. Appliquer le même seuil à AdamW. Y risquer explicitement la prédiction plus faible d’une récupération avec alerte sur au moins la moitié des substitutions par banque. Une localisation sans alerte est un échec opérationnel. Rapporter aussi l’exactitude conditionnelle au fait certain qu’il y a un intrus. Réfuter toute prétention à l’identité historique unique par un cas de doublon observable ou de catalogue incompatible.
