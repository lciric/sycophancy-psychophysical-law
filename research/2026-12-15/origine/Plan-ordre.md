# C67 · Chercher l'ordre de novembre dans les amplitudes des lignes rares

**Après C61.** Les 122 031 lignes d'entrée modifiées appartiennent toutes aux 122 066 lignes de novembre sans BOS. Les alternatives de février présentent plus de mille contradictions chacune. Les deux premiers ordres, permutation Torch seule et permutation NumPy sur le mélange entier suivie de Torch, échouent sur les 3 773 lignes présentes dans une seule paire en novembre. Pour cet essai les données globales ont donc déjà été vues. L'extension suivante n'est pas une validation externe.

## Idée

Pour un jeton qui n'apparaît dans les entrées actives que d'une seule paire, l'enveloppe d'Adam de C61 change avec la position du lot dans l'époque. On observe un indicateur du déplacement initial par la distance minimale à la cellule BF16 finale, en retenant le maximum sur les coordonnées dont l'amplitude initiale ne dépasse pas 0,00025. Les coordonnées plus grandes sont davantage sensibles aux additions arrondies en FP32. Une enveloppe temporelle qui explique les grandeurs observées peut informer sur l'ordre des paires, même en l'absence de journal.

## Recherche et test

Utiliser le mélange de novembre sans BOS puis, si nécessaire, les variantes proposées dans un jalon distinct. Pour chaque paire contenant un ou plusieurs jetons ordinaires uniques à cette paire, prendre le maximum de l'indicateur sur ces jetons. Unité de comparaison, la paire. Répartir selon la parité du premier octet du hachage SHA256 de « ordre-C67/ » suivi du numéro global de la ligne à partir de zéro. Les pairs servent à sélectionner les ordres. Conserver les impairs hors du calcul de sélection.

Le code de 2024 mélange séparément chaque jeu source avec le paramètre 42 puis les concatène avant filtrage et échantillonnage. Opposer l'ordre publié et celui des sept noms des métadonnées. Considérer également toutes les positions de départ possibles de chaque source qui correspondent à un sous-ensemble des six autres. Comparer ordre conservé, permutations et inverses par source, avant et après filtrage, en exploitant les deux sources directement publiées et le mélange. Le même ordre d'échantillonnage doit être justifié sur les sept sources. Tester en priorité la permutation de Torch avec la graine 42, les autres hypothèses seront nommées.

Choisir sur les pairs la corrélation de Pearson la plus forte avec l'enveloppe, en respectant les décalages et l'ordre des jeux. Contrôler sur les impairs sans réajuster. Publier les contre-exemples et le nombre d'hypothèses. Pour considérer un ordre comme **candidat sérieux**, demander une corrélation supérieure à 0,80 sur les impairs et moins de 5 % de dépassements de plus de 10⁻⁷. Exiger aussi un constat par source, sans déclarer une source reconstruite sur un petit nombre d'observations. Examiner le contraste à des décalages et ordres concurrents. Un classement de plusieurs ordres indiscernables ne donne pas une chronologie unique.

Cette recherche est un test de cohérence. L'arrondi BF16, le gradient initial, la version de bibliothèque, les lots incomplets, les états d'Adam et les différences entre le dossier de publication et le calcul historique contraignent l'interprétation. Les numéros des lots ne déterminent pas le contenu d'un autre exemple qui ne laisse aucun jeton rare spécifique.
