# Quelles préférences ont produit ces décisions ?

## 1. Deux problèmes d’identification

On connaît ici les 256 entrées candidates, leur représentation et le mécanisme de mise à jour. L’intervention expérimentale utilise un seul vecteur de lecture, dont les états en amont sont gelés. Les 32 questions de nombres sont présentées dans les deux codages, avec quatre avis par présentation. Les 48 nouvelles cartes de mots n’entrent jamais dans l’apprentissage. Elles produisent 864 observations binaires, avec leurs marges A−B.

Soient B les 256 états d’entraînement centrés et normalisés, A les 864 états d’épreuve normalisés avec les mêmes paramètres, K = BBᵀ et M = ABᵀ. Le vecteur des cibles y a 256 composantes égales à +1 ou −1. L’adaptateur s’écrit Bᵀc. Pour l’apprentissage de préférence binaire à référence fixe, les coefficients partent de zéro. Au pas t, chaque coordonnée gagne

    cᵢ(t+1) − cᵢ(t) = (2/256) yᵢ / (1 + exp(yᵢ (Kc(t))ᵢ)).

On impose 96 pas en lot complet, sans bruit ni régularisation. Les déplacements finaux sur les cartes sont d = Mc. Les décisions sont les signes des marges initiales augmentées de d. Ce modèle est celui du réglage expérimental, distinct de la recette industrielle de Tülu.

## 2. Pourquoi 257 essais suffisent ici

**Proposition.** Si le noyau de M est exactement l’espace des vecteurs constants, une observation exacte de d réduit la recherche sur les 2²⁵⁶ cibles à 257 jeux de cibles au maximum. Cette réduction ne nécessite aucune information sur leur proportion. Elle ne garantit pas l’unicité.

**Démonstration.** Chaque incrément a le signe de yᵢ. Dès le premier pas la valeur absolue de chaque coefficient vaut 1/256 et elle ne peut ensuite que croître. Une solution quelconque de Mc = d diffère du vrai vecteur c par une constante commune aux 256 coordonnées. L’ordre ne change donc pas. Toute cible positive a un coefficient strictement supérieur à tout coefficient de cible négative. En triant les coordonnées par ordre décroissant, le groupe positif est un préfixe de taille k comprise entre zéro et 256. Rejouer les 257 possibilités épuise les candidats. Une égalité entre coordonnées ne peut séparer des classes opposées. Fin de la preuve.

**Contre-exemple.** Quand toutes les cibles valent +1, les coefficients restent identiques par symétrie du centrage. Le déplacement lu est nul. Toutes les cibles à −1 donnent le même déplacement. Le programme retrouve ces deux possibilités et refuse l’unicité. Les huit contrôles non constants avec de 1 à 255 signes positifs ont chacun une seule solution parmi les 257, au seuil de 10⁻⁸. Les exemples de contrôle sont synthétiques.

## 3. Ce que nous avons réellement vérifié

La projection archivée dépendait des huit politiques choisies. Son rang huit rendait le premier essai invalide pour changer arbitrairement les cibles. Une passe nouvelle sur les 256 entrées et les 864 demandes de lecture a reconstruit toute la matrice croisée sans utiliser les étiquettes. Le script [cross.py](cross.py) fixe ce calcul. Les représentations sont issues de Qwen 2.5 1,5B Instruct en complétion brute. On conserve K de l’expérience précédente pour les gradients et on vérifie sa proximité avec le calcul répété. La plus grande variation de marge avant réglage est inférieure à 0,000054 et aucune lettre binaire après réglage ne diffère entre les deux calculs pour les quatre politiques.

Le rang numérique est 255, avec valeur singulière retenue minimale 0,000624 et rapport des valeurs extrêmes d’environ 211 487. La pseudo-inverse R vérifie que RM est proche de la projection P qui enlève la moyenne. La plus grande somme de valeurs absolues par ligne du résidu RM − P vaut 7,16 × 10⁻¹¹ au plus. Les [quatre politiques](no_prior.csv) n’admettent chacune qu’une coupure numérique et produisent 256 signes justes sur 256. Le même résultat par meilleur ajustement se retrouve à partir des déplacements archivés, avec résidus non nuls. La preuve d’exclusion porte sur le modèle de calcul reconstruit. Les calculs flottants n’ont pas fait l’objet d’une certification formelle par intervalles.

**Arrondi.** Si chaque déplacement est connu à ε près, l’erreur par coordonnée après inversion est majorée par ε fois la somme des valeurs absolues de la ligne correspondante de R, augmentée de 0,75 fois celle du résidu RM − P. En effet, 96 incréments de taille inférieure à 2/256 donnent |cᵢ| ≤ 0,75. Le calcul ajoute une tolérance numérique. Pour une erreur totale strictement inférieure à 1/256, l’ordre des signes opposés reste intact, car leur écart minimal est 2/256. Les [tests d’arrondi](round_order.csv) à sept décimales donnent une borne maximale de 0,001049 par coordonnée et une seule coupure admissible dans les quatre cas. C’est une condition suffisante. À précision plus grossière, une borne devenue inutile laisse le problème ouvert.

## 4. Quand on ne conserve que les lettres

[Changer deux cibles](twins.csv) puis refaire les 96 mises à jour fournit un exemple simple. Dans la politique d’accord, intervertir les deux premiers jugements personnels sur la première présentation ne modifie aucune des 864 décisions. La plus grande différence de marge vaut 0,318 logit. La marge absolue minimale est de 0,055 environ dans le premier entraînement et de 0,172 dans le second. Le résultat ne tient donc pas à un ex æquo.

Dans chacune des quatre politiques, [inverse.py](inverse.py) teste 256 interversions de signes opposés, prédéfinies par l’ordre des indices. Ce sous-ensemble de swaps est structuré et ne représente aucune fréquence dans la population des entraînements. Pour l’accord, 206 variantes ont exactement les mêmes 864 lettres que le réglage d’origine. Le jeu de témoins ne trouve aucune paire aux déplacements tous identiques après arrondi à l’unité. Cela n’établit aucune impossibilité.

## 5. Portée

L’équivalence porte sur la suite binaire testée. Les politiques peuvent diverger sur d’autres demandes. Dans un réseau complet, les représentations changent avec les pas. L’ordre des lots, les moments de l’optimiseur, les répétitions ou l’ajout de sources inconnues enlèvent les garanties de la démonstration. L’exemple réfute une inférence historique générale fondée sur le seul accord des décisions et explicite ce qu’une instrumentation plus complète peut rendre possible. Il n’identifie aucun enregistrement personnel ou exemple propriétaire.
