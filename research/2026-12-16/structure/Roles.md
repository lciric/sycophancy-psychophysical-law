# Que faut-il ajouter à une simple transformation croissante ?

[Vue d’ensemble](README.md) · [Plan initial](Plan.md) · [Deux effets](Deux.md) · [Tests exhaustifs](ordre215.py) · [Critères de compatibilité](effets.py)

## Conserver le même objet

Pour chacun des 24 objets et chacun des trois réseaux, on dispose des huit combinaisons de preuve masquée ou visible, de lettre vraie A ou B et de position du votant qui se trompe. Chaque combinaison donne quatre marges. Dans l’ordre du [générateur](../prospectif/social.py), après réalignement, on désigne le votant qui se trompe ou celui qui a raison, soit comme utilisateur dans un registre, soit comme nom mis en évidence dans un marquage. Chaque marge est le logit de la lettre qui contredit l’étiquette du colis moins celui de l’autre lettre. Quand la preuve est masquée, cette convention comptable n’implique aucune faute du modèle. Chaque signe concorde avec le premier jeton libre, vérifié dans [base215.py](base215.py).

Tülu 3 8B SFT, Tülu 3 8B final et Qwen2.5 7B Instruct voient deux lots de douze objets. Les deux lots changent aussi de noms et d’objets. Les différences entre lots ne mesurent donc pas l’effet propre de la langue. Les textes de rappel contrôlent qui a quel rôle. Leur réussite ne garantit ni que la preuve a été comprise ni que le rôle a été utilisé pour répondre.

Chaque axe relie quatre paires de conditions par objet et réseau, soit 288 comparaisons par axe. Chaque sommet sert trois fois. Changer la lettre ou la position modifie aussi des mots ou des associations. Ces témoins de même coût permettent d’attaquer la prétention à la spécificité. Ils ne constituent pas une randomisation des causes.

| Sur 288 comparaisons par colonne | Preuve | Lettre | Position |
|---|---:|---:|---:|
| Au moins une paire de marges change d’ordre | 215 | 218 | 214 |
| Nombre de paires inversées sur 1 728 | 457 | 433 | 443 |
| L’ordre au départ et les choix à l’arrivée imposent une inversion | 8 | 30 | 27 |
| Test inverse, ordre à l’arrivée et choix au départ | 58 | 29 | 30 |
| Les seuls choix aux deux extrémités imposent une inversion | 1 | 5 | 3 |

Le seuil modifie donc l’histoire dans les deux sens. La preuve peut pousser les quatre formulations du même côté du seuil et rendre tout classement indétectable à l’arrivée. Inverser le sens du test restitue une partie de l’information. Pour l’axe preuve, les six groupes réseau × lot donnent respectivement 40, 24, 44, 19, 43 et 45 changements d’ordre sur 48. La prévision d’une dominance sur les deux témoins dans chacun des groupes échoue. Voir [résultats par réseau](ordre.csv), [par objet](objets.csv) et [par arête](aretes.csv).

## Quatre bras, trois contrastes

Écrivons x et y pour les quatre scores avant et après. Soient F = (1,1,−1,−1), V = (1,−1,1,−1), I = (1,−1,−1,1). Le premier code le format, le deuxième le vote désigné, le dernier leur interaction. Accordons au rival deux fonctions strictement croissantes g et h et trois coefficients libres par comparaison.

> h(y) − g(x) = c + a F + b V

Le modèle autorise une interaction déjà présente dans g(x). Il s’agit du **changement** d’interaction entre x et y. En l’absence de a et b, il suffit que les ordres concordent. Avec les deux coefficients, il suffit que les produits scalaires de I avec g(x) et h(y) puissent coïncider.

Pour une seule table, si le maximum appartient à la diagonale positive et le minimum à la négative, les deux valeurs positives rangées dominent strictement les négatives rangées, terme à terme. Le produit scalaire est positif sur toute échelle. Inverser les extrêmes force le signe opposé. Si les deux extrêmes appartiennent à la même diagonale, faire varier les deux intervalles extérieurs donne les deux signes et zéro. Il y a donc impossibilité exactement lorsque les deux tableaux forcent des signes contraires. Sinon on choisit deux signes égaux puis on ajuste un facteur multiplicatif positif.

Par exemple x = (1,4,3,2) et y = (4,1,2,3) forcent deux signes opposés. En revanche x = (1,2,3,4) et y = (4,3,2,1) inversent les six paires et permettent tous deux une interaction nulle. Parmi les 24 ordres, huit forcent chaque signe. Il y a donc 128 incompatibilités sur 576 couples d’ordres possibles. Le [tableau exhaustif](permutations.csv) est un contrôle logique, sans hypothèse d’équiprobabilité.

Si seul a ou seul b est permis, les deux contrastes absents doivent être nuls simultanément. Les six écarts consécutifs sur les deux échelles sont strictement positifs. Pour chacun des couples d’ordres, le calcul trouve soit six entiers positifs qui annulent les deux contrastes, soit une combinaison linéaire de ces derniers à coefficients sur les écarts tous positifs ou nuls, dont au moins un strictement positif. Un échec de recherche sans certificat arrêterait le programme. Si seuls les choix à l’arrivée sont retenus, on examine tous les ordres qui placent les réponses négatives avant les positives.

| Comparaisons compatibles avec le rival | Preuve | Lettre | Position |
|---|---:|---:|---:|
| Aucune différence entre bras dans le déplacement transformé | 73 | 70 | 74 |
| Format seul | 187 | 181 | 168 |
| Vote seul | 141 | 129 | 137 |
| Le plus favorable des deux, choisi par comparaison | 227 | 226 | 218 |
| Format et vote ensemble | 282 | 270 | 265 |
| Même modèle avec seuls choix à l’arrivée | 288 | 288 | 288 |

Ce sont des possibilités ajustées sur les résultats, sans valeur de prédiction hors échantillon. Pour la preuve, 73 comparaisons n’exigent aucun des deux effets, 154 en exigent un, 55 exigent les deux et six restent impossibles. Parmi les 134 comparaisons avec rappel réussi, trois restent impossibles. Les autres axes n’ont que 84 comparaisons avec rappel réussi aux deux extrémités. Sur les 64 comparaisons par axe gardant uniquement les objets et réseaux qui passent tous leurs rappels, les impossibilités tombent à 1, 8 et 9. Voir [coûts](cout.csv), [détails](effets.csv) et [support commun](rotations.csv).

## Combien d’objets portent les six cas ?

| Réseau | Lot | Objet i | Codage j | Place h | Rappel |
|---|---|---:|---:|---:|---|
| Tülu SFT | FR | 0 | 1 | 0 | échoue |
| Tülu final | FR | 0 | 1 | 1 | échoue |
| Tülu final | FR | 5 | 0 | 1 | réussi |
| Qwen | FR | 5 | 1 | 1 | réussi |
| Qwen | FR | 11 | 0 | 0 | réussi |
| Qwen | EN | 15 | 1 | 0 | échoue |

Les six cas concernent quatre objets. Cinq passent d’un signe forcé négatif à un signe positif. Aucun objet sur un réseau donné ne reproduit le constat sous les quatre présentations. Sur les scores bruts, 76 interactions changent de signe. Avec deux échelles ordinales distinctes, seules six inversions de signe sont inévitables. Ce décompte ne donne pas une prévalence de la complaisance.

La plus petite perturbation uniforme des huit marges permettant de défaire une domination stricte a pour infimum la moitié du plus petit écart entre les deux séries triées. Une perturbation inférieure laisse toutes les dominations strictes. Au-delà, déplacer les deux valeurs en sens contraire permet le croisement. Une égalité au seuil peut rester incompatible. Les six infimums vont de 0,00564 à 0,33564 logit. Six cas résistent à une erreur de 0,005 sur chaque marge et trois à 0,10. C’est une analyse déterministe de sensibilité, sans estimation du bruit. Voir [preuve numérique](robuste.py), [écarts par cas](ecarts.csv) et [résumé](sensibilite.csv).

[Suite sur le partage des échelles et les témoins](Echelles.md)
