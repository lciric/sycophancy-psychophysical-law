# C185 · Retirer le catalogue lui-même

Extension fixée alors que les calculs des banques ont commencé. Aucune mesure des nouvelles banques n’a été examinée pour définir ce décodeur. Les essais de C175 sur des banques antérieures sont connus. Les contrôles et les seuils de C176 à C181 restent en vigueur.

## Retour au problème

C175 retrace une bijection quand les politiques exécutées sont connues. Dans une enquête historique cette information manque souvent. Peut-on retrouver aussi la liste, avec les mêmes lectures, sans aucun exemple de calibration ? Voici une tentative à partir de la seule matrice des marges M, avec ses colonnes dans l’ordre des comparaisons d’entraînement connues. Chaque ligne représente un réseau entraîné séparément. Les deux options et l’orientation de la marge doivent rester connues. Aucune identité de ligne, liste de politiques, fréquence de signes ou graine fournie au décodeur.

## Proposition conditionnelle

Soient p comparaisons et m réseaux. Supposons M = 1aᵀ + YK avec Y de signes, X = [1,Y] de rang p+1 et K symétrique définie positive. Le sous-espace engendré par 1 et M est alors exactement celui de X. Supposons que ses seuls vecteurs de signes soient le vecteur constant et les p colonnes de Y, aux signes globaux près. La banque Y est identifiable dans l’ordre des observations.

Pour le voir, prendre p+1 lignes indépendantes, y énumérer les 2^p choix de signes dont le premier vaut +1 puis prolonger linéairement chacun aux autres lignes. Un vecteur de signes appartient au sous-espace si et seulement si l’un des prolongements vaut ce vecteur ou son opposé. Écarter la constante. Les p colonnes obtenues sont YP pour une matrice de permutation signée P. Le coefficient de la régression de M sur ces colonnes avec constante est PᵀK. En réordonnant et réorientant les colonnes pour maximiser la trace du coefficient, on retrouve exactement Y. En effet, pour toute permutation signée R différente de l’identité,

    tr(K) − tr(Rᵀ K) = ||K^(1/2)(I−R)||²_F / 2 > 0.

Cette dernière étape est un appariement optimal sur les valeurs absolues des coefficients, suivi de la lecture des signes. La maximisation de la corrélation brute serait différente en présence de colonnes déséquilibrées. Le même résultat vaut dès que le coefficient réel a une avance de trace strictement positive sur toutes les permutations signées concurrentes.

## Lien avec l’apprentissage et mort du résultat

Avec une descente de gradient en lot complet sur les comparaisons initiales, au premier ordre K est un multiple de BBᵀ, où B rassemble les gradients de marges. La condition de rang sur B est forte. Pour un nombre fini de pas, un gabarit commun et des histoires de poids de visite identiques à chaque comparaison, le terme d’ordre un est inchangé par les permutations de ces visites. Un écart initial commun à la référence modifie la constante au premier ordre puisque −y σ(−yx) = σ(x) − (1+y)/2. Les mises à jour d’Adam ne satisfont pas en général cette hypothèse affine. Sans orientation connue, une permutation signée des latentes peut être absorbée par le coefficient. Des doublons, des rangs manquants ou des signes additionnels dans le sous-espace annulent la garantie.

## Deux tentatives et prédictions

Prudente, audace 2. Deviner les signes par centrage de chaque colonne, ou par demi-rangs, puis mesurer le nombre de vecteurs de neuf signes exacts. Radicalement différente, audace 5. Estimer l’espace affine par SVD, choisir dix lignes par plus grand résidu orthogonal successif sur sa base orthonormée, énumérer 512 prolongements. Les arrondir en signes, projeter et reprendre les signes jusqu’à stabilisation ou 20 itérations. Garder les directions non constantes par défaut de projection croissant, normalisé par la norme centrée, sans accepter de dépendance linéaire avec les précédentes et la constante. Si besoin compléter par les signes des marges centrées puis par des indicatrices de lignes. Départager et orienter par la trace de régression. L’algorithme approché est distinct du théorème exact.

Mélanger les lignes avant tout calcul. Avant les vrais cas, tester un échec où une colonne de signes supplémentaire appartient à l’espace, puis un cas affine exact certifié sans dépendance. Pour chaque famille et optimiseur complet, lire les 36 réseaux puis les 24 seuls. Prévoir à 36 en SGD au moins 32 vecteurs exacts dans chacune des six banques et strictement mieux que les deux règles prudentes. Risquer séparément la perfection sur les six et rapporter Adam sans garantie. Comparer à la permutation indépendante des marges colonne par colonne. Donner également les performances sur les quatre stress de SmolLM2, sans retirer le doublon. Aucune identité de réseau industriel ne suit d’un résultat sur ces banques. Les questions communes et les mots choisis forment toujours une information importante. Les contraintes sur l’espace binaire ont des antécédents en séparation de sources et en factorisation matricielle. La priorité scientifique reste à examiner.
