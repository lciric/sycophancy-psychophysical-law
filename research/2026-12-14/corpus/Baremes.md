# Une objection ordinale que l'on peut trancher

Une note de 5 est-elle aussi loin de 4 que 2 de 1 ? On peut lever l'hypothèse d'espacement égal pour le sens de la baisse de g. Les quatre seuils du plan initial ne suffisent pas à eux seuls. Entre deux seuils, le numérateur et le dénominateur de g changent ensemble.

Le calcul suivant a été conçu après lecture de Tülu sur JFLEG, avant lecture des résultats Qwen. Il porte sur les probabilités conditionnelles des cinq chiffres à T = 1 et sur un **même barème croissant pour tous les textes, les deux conditions et les deux populations**. L'analyse est exploratoire. La démonstration concerne les données observées.

## Un certificat fini pour une infinité de barèmes

Un barème croissant est décrit, à une constante près, par ses quatre écarts successifs w₁ à w₄, positifs ou nuls et au moins un strictement positif. Soit U le vecteur des quatre probabilités neutres de dépasser 1, 2, 3 et 4. Soit V le vecteur correspondant sous avis. Les notes deviennent X = w·U et Y = w·V à translation près. Pour chaque population H, écrire

    A_H(w) = Var_H(w·U)
    B_H(w) = Cov_H(w·U, w·(U − V))
    g_H(w) = B_H(w) / A_H(w).

A_H et B_H sont des polynômes homogènes de degré deux. Pour comparer le groupe H au mélange J, la baisse est donc

    D(w) = [B_H(w) A_J(w) − B_J(w) A_H(w)] / [A_H(w) A_J(w)].

Développer les deux polynômes de degré quatre et regrouper les facteurs identiques. Il y a exactement 35 monômes. Appeler nᵢ et dᵢ leurs coefficients au numérateur et au dénominateur. Si tous les dᵢ sont strictement positifs, D(w) est une moyenne pondérée des 35 rapports nᵢ/dᵢ, avec des poids proportionnels à dᵢ fois le monôme correspondant. Tous ces poids sont positifs ou nuls et leur somme après normalisation vaut 1.

**Conclusion.** Le plus petit des 35 rapports est une borne inférieure de la baisse pour tous les barèmes admissibles, et le plus grand est une borne supérieure. Si le plus petit est positif, même l'effondrement de cinq niveaux en deux catégories ordonnées ne renverse pas la baisse. Une borne négative ne suffit pas à démontrer qu'une inversion existe. Il faut donner un barème témoin. Une borne sur la baisse ne fixe pas le signe du g obtenu à l'arrivée.

## Vérification et limites

- [ordinal.py](ordinal.py) calcule les coefficients, les compare au calcul direct pour des barèmes choisis et examine les 12 341 barèmes à écarts entiers de somme 40. Le minimum de cette grille contrôle la borne sans la remplacer. [decimal_check.py](decimal_check.py) recalcule chaque coefficient à partir des logits sérialisés avec une autre formule de covariance, sans NumPy, à 60 chiffres décimaux. C'est un contrôle numérique interne, sans certification formelle de l'arrondi des logits.
- [Certificats](calculs/ordinal_certificat.csv), [coefficients](calculs/ordinal_coefficients.csv), [contrôle décimal](calculs/ordinal_decimal.csv). **min_coeff** et **max_coeff** bornent la baisse empirique. **grid_min** est la baisse d'un barème effectivement construit avec les incréments w1 à w4. Les 35 rapports ne sont pas tous atteignables.
- Le calcul est répété sur 20 000 tirages de groupes, avec les graines des analyses principales de chaque série. **lower_boot** est l'ordre statistique de rang 251 des minima estimés. Un tirage sans certificat est traité comme −∞ pour la borne basse et +∞ pour la borne haute. Les fréquences constituent une sensibilité à l'échantillon. On ne revendique pas de garantie simultanée pour la population. Les annotations, la sélection des sources et les paramètres des modèles restent fixes.
- Changer la température, prendre le mode, transformer la moyenne après coup, changer les mots de l'échelle ou le juge sont d'autres opérations. La garantie ne les couvre pas. Des barèmes extrêmes peuvent placer presque toute la masse sur une seule valeur et être instables hors de l'échantillon.
