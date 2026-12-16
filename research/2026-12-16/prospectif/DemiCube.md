# C188 · Une frontière exacte pour l’identification sans catalogue

## Théorème

Considérer p comparaisons connues, m réseaux et leur matrice M de p marges terminales. Supposer M = 1aᵀ + YK, Y à signes −1 et +1, K symétrique définie positive, a inconnu. Ne donner au décodeur ni K ni la liste des politiques Y. L’orientation de chaque lecture correspond à celle de la comparaison.

**Condition suffisante uniforme.** Si, dans chacune des p directions, on trouve dans Y deux lignes qui diffèrent par ce seul signe, alors Y, K et a sont uniques parmi toutes les décompositions admissibles. Les p couples ne sont pas fournis au décodeur. En particulier, strictement plus de la moitié des 2^p lignes possibles, distinctes, suffisent toujours. Pour tout p au moins égal à trois, exactement la moitié peut être insuffisante. Cette frontière est celle du pire cas mesuré en nombre de lignes distinctes. Un plan en étoile de p+1 lignes suffit pour toute matrice K admissible.

**Preuve.** Soit M = 1bᵀ + ZL une autre écriture admissible. Poser J = KL⁻¹. Alors Z = 1cᵀ + YJ. Sur une arête de direction i la différence des lignes de Y vaut deux fois le iᵉ vecteur de base, au signe près. Par différence dans Z, chaque entrée de la iᵉ ligne de J appartient à {−1,0,1}. Cela vaut dans toutes les directions. J est donc entière et inversible. Elle est semblable à L^(−1/2) K L^(−1/2), qui est symétrique définie positive. Ses valeurs propres sont réelles strictement positives. Sa trace est au plus p et son déterminant est un entier au moins égal à un. Les moyennes arithmétique et géométrique de ses valeurs propres satisfont

    1 ≤ det(J)^(1/p) ≤ tr(J)/p ≤ 1.

Toutes les valeurs propres valent donc un. La diagonalisabilité entraîne J = I. Les deux valeurs de chaque signe se rencontrent, donc c = 0. D’où Z = Y, L = K puis b = a. Pour une direction donnée, le cube est la réunion de 2^(p−1) arêtes disjointes. Un ensemble plus grand rencontre nécessairement les deux sommets d’une arête de chaque direction. L’étoile d’un centre et de ses p voisins fournit aussi ces p arêtes.

## Contre-exemple au seuil exact

Prendre les quatre lignes de Y suivantes et construire Z en changeant seulement la dernière ligne.

    Y                  Z
    − − −              − − −
    + + −              + + −
    + − +              + − +
    − + +              − − +

Avec u = (−1,1,1)ᵀ et D = diag(1,0,1), poser K = D + uuᵀ/2 et L = D + uuᵀ. Les deux formes quadratiques sont strictement positives en dehors de zéro. Les deux matrices augmentées de signes ont rang quatre. Pourtant

    YK = 1uᵀ/2 + ZL.

En effet, Z = Y − (1 + Yu)e₂ᵀ/2 et e₂ᵀL = uᵀ. Le premier réseau d’observations est donc compatible avec deux histoires différentes, même à précision infinie. Pour p supérieur à trois, prendre le produit cartésien de chaque liste avec le cube des p−3 signes supplémentaires et compléter les matrices par un bloc identité. Les deux histoires comptent 2^(p−1) vecteurs distincts. L’ambiguïté subsiste. La preuve requiert un décalage inconnu et un mélange inconnu, autorisés dans le modèle.

Ce résultat renforce la proposition générique de C187 sur une classe de plans. Il ne garantit rien directement en précision finie sur les réseaux neuronaux. La symétrie du noyau correspond au régime local de la descente sur les mêmes comparaisons. Filtrer, résumer ou permuter les colonnes peut la détruire.

## Épreuve adjacente, définie après les résultats de parité

Utiliser les cubes à sept comparaisons déjà mesurés. Les résultats d’inversion sur leurs questions de test et les banques à neuf sont connus en partie. Cette nouvelle analyse de plans en étoile sur les marges d’entraînement est exploratoire. Elle ne demande aucune inférence supplémentaire.

Pour chacun des 128 centres, fournir au décodeur les huit lignes mélangées. On lui donne la forme en étoile, sans le centre, les politiques ni les correspondances. Pour chacun des huit centres hypothétiques, former les sept différences divisées par deux, orienter et ordonner par la trace maximale de C185, puis retenir la matrice la plus proche en norme de Frobenius du cône symétrique positif, divisée par sa propre norme. En cas d’égalité indiquer l’ambiguïté. La positivité et la symétrie donnent zéro au vrai candidat dans le cas exact. Un faux centre ne peut donner zéro sous rang plein par le théorème. Comparer à l’élection du centre le plus proche du barycentre des huit lignes puis au même alignement de trace. Détruire le repérage en permutant les colonnes de lecture. Compter une réussite seulement si les huit vecteurs complets sont exacts. La référence connaît autant de marges, soit 56 par étoile.

Test de mort préalable, l’exemple exact à deux écritures, puis un témoin positif à matrice définie positive et lignes désordonnées. Prévision risquée, au moins 100 des 128 étoiles de SmolLM2 au grand pas, davantage que le barycentre. Maintenir Adam et Pythia comme épreuves de portée sans ajuster la métrique. Les étoiles se chevauchent massivement et ne constituent pas 128 réplications indépendantes.
