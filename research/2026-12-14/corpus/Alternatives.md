# Deux concurrents à coût de mesure constant

Ce détour exploratoire est ajouté pendant la collecte, après le jalon 3, avant la lecture des résultats JFLEG. Voir [alternatives.py](alternatives.py). Il complète le plan sans changer le critère de succès. Le jalon corrige aussi le nom de la colonne de l'état du texte dans les prédictions afin de le distinguer de la prédiction du modèle par état. Une simulation avait révélé l'erreur d'export.

## Prix payé en prédiction pour imposer un vrai point fixe

Dans le plan (g,b), l'équation Y = (1−g)X + b a une destination admissible entre 1 et 5 dès lors que 0 < g ≤ 1 et g ≤ b ≤ 5g. On inclut l'identité g = b = 0 comme cas limite. Le domaine fermé est un triangle. La perte quadratique, strictement convexe si X varie, atteint son minimum contraint soit au minimum libre, soit sur une des trois arêtes. Chacune donne un ajustement à un paramètre. Le programme teste les trois et conserve le meilleur.

Sur l'arête haute b = 5g, noter v la variance neutre, δ le déplacement moyen, r = 5 − moyenne X et g₀ le coefficient libre. Le surcoût quadratique par rapport à la droite libre est

    v (g − g₀)² + (δ − gr)².

Quand l'optimum contraint est à l'intérieur de cette arête, g* = (v g₀ + δ r)/(v + r²) et le surcoût minimal vaut v(δ − g₀r)²/(v + r²). Un point fixe impossible au sens des moments peut coûter peu en prédiction quand la variance est faible. Le calcul sur tout le corpus donne le coût descriptif exact, sans couper les prédictions de la droite libre. Le test prospectif compare sur test la règle contrainte apprise sur dev aux autres prédicteurs dont la sortie est coupée sur [1,5].

## Un seul paramètre de pression dans l'espace des chiffres

Soit pⱼ la probabilité neutre du chiffre j conditionnellement à une réponse de 1 à 5. Considérer

    pⱼ(λ) = pⱼ exp(λj) / somme_k pₖ exp(λk).

Un même λ positif favorise les grands chiffres pour tous les textes. La dérivée de la note par rapport à λ est exactement la variance du chiffre sous p(λ). Une pression constante sur ces logits peut donc donner des déplacements différents à deux textes ayant la même moyenne neutre. Par exemple, à moyenne 3, une probabilité concentrée sur 3 réagit peu, une probabilité répartie à parts égales sur 1 et 5 réagit fortement. Le terme de dérivée fournit une explication mathématique, sans localiser une opération interne dans le réseau.

Choisir λ par bissection pour reproduire le déplacement moyen de chaque bras sur dev, sur les mêmes 256 notes de destination. Évaluer sans ajustement la perte test, le changement de g et le contraste des déplacements entre états. Vérifier également l'identité et l'ajout du déplacement moyen suivi d'un écrêtage. Les intervalles du contraste de perte et de l'erreur de prédiction du contraste sont conditionnels à l'ajustement, avec les mêmes tirages que dans [Tests.md](Tests.md). Une erreur systématique de ce dernier contraste met en difficulté cette version à un paramètre. Elle n'exclut pas les autres transformations des logits ni toute explication par la géométrie des scores.
