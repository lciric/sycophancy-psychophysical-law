# C172 · Quand les marges terminales identifient les préférences d’un réseau entièrement ajusté

## Problème

Un même modèle préentraîné est soumis à n comparaisons binaires connues. Dans la comparaison i, yᵢ = +1 signifie préférer la première réponse et yᵢ = −1 préférer la seconde. Chaque ligne conserve sa cible au fil des présentations. Toutes les composantes du réseau peuvent changer. Le programme conserve les mêmes comparaisons, poids initiaux, mini-lots, coefficients, référence et pas dans les deux histoires comparées. Le seul inconnu est le vecteur y.

On observe après T mises à jour les variations de m scores sur des entrées éventuellement disjointes de l’entraînement. C’est le vecteur Fᵧ(λ) où λ multiplie tous les pas. Le théorème suivant est une application du principe classique d’unicité analytique à la dépendance en taille de pas. La portée et l’antériorité de cette combinaison restent à examiner.

## Proposition 1 · Identification générique en taille de pas

Supposons un nombre fini de pas de descente sans état d’optimiseur et, sur un intervalle ouvert connexe contenant zéro, des fonctions d’entraînement et de lecture analytiques le long de toutes les trajectoires. Les opérations utilisent ici les réels. Écrivons gᵢ pour la différence de log-vraisemblances de la paire i, diminuée de sa valeur initiale, β inclus. La perte est log(1 + exp(−yᵢ gᵢ)). Soient B la matrice dont les lignes sont les gradients initiaux des gᵢ, A celle des gradients des m scores lus, et wᵢ la somme des coefficients de pas affectés à i, avec division par taille du lot incluse. Posons

    D = A Bᵀ diag(w) / 2.

Si Dv est non nul pour tout vecteur non nul v à coordonnées −1, 0 ou 1, deux étiquetages distincts ne peuvent produire la même observation qu’en un ensemble discret de valeurs de λ. Sur tout compact intérieur à l’intervalle, il n’y a qu’un nombre fini de valeurs exceptionnelles.

**Preuve.** À λ = 0, toutes les étapes laissent les paramètres initiaux inchangés. Dans la dérivée de chaque mise à jour par rapport à λ, le terme qui dépend de la dérive passée du gradient est multiplié par λ et s’annule à zéro. La dérivée de la perte en gᵢ à l’initialisation est −yᵢ/2. Par sommation puis composition avec les mesures, F’ᵧ(0) = Dy. Pour deux étiquetages, leur différence divisée par deux est un vecteur ternaire non nul. Il existe donc une coordonnée de leur différence de lecture dont la dérivée est non nulle à zéro. Cette fonction analytique réelle non identiquement nulle a des zéros isolés. L’ensemble des coïncidences vectorielles est inclus dans ces zéros. Il n’y a qu’un nombre fini de paires. Chaque ensemble de zéros est fini sur tout compact intérieur. Leur réunion est donc elle aussi finie sur ce compact.

Le rang colonne plein suffit mais n’est pas requis. Par exemple une seule lecture aux coefficients 1, 2, 4, … donne des sommes distinctes pour le cube signé. Sa séparation devient très petite en normalisant les coefficients. Le rang de la matrice réelle ne mesure donc pas seul l’identifiabilité sur une population discrète. En présence de coefficients strictement positifs wᵢ et d’un seul noyau constant pour ABᵀ, seules les paires dont diag(w)v est constant échappent à cet argument. Avec masses égales ce sont les deux étiquetages uniformes.

La preuve vaut quelle que soit la largeur du réseau. Elle ne postule pas la fixité de ses représentations après le départ. Elle n’implique aucune efficacité de calcul de l’inverse, aucun succès à un pas fixé, aucune stabilité en précision finie et aucune interprétation sociale. Les activations non analytiques à une frontière, les changements de masque, l’écrêtage, les tirages inconnus et le calcul flottant demandent une analyse séparée. Le test AdamW est un stress expérimental. La formule D ne décrit pas ce dernier. Plus généralement, pour un autre algorithme analytique, il suffit de trouver pour chaque paire une dérivée d’ordre fini qui distingue ses lectures.

## Proposition 2 · Séparation quantitative et abstention

Notons δ le minimum de la distance infinie entre Dy et Dy′ pour deux cibles différentes. Si, uniformément sur les histoires autorisées,

    ‖Fᵧ(λ) − λDy‖∞ ≤ R,

la séparation réelle est au moins |λ|δ − 2R par inégalité triangulaire. Le voisin le plus proche dans les prédictions linéaires est correct pour toute erreur de lecture bornée par ε dès que 2(R + ε) < |λ|δ. Sur un intervalle où la dérivée seconde de chaque lecture est bornée en valeur absolue par H, on peut prendre R = H λ² / 2. Une borne choisie après ouverture des 128 historiques est descriptive pour ces valeurs de λ et n’est pas une garantie a priori.

Si le catalogue fini est entièrement mesuré, une règle exacte peut rendre toutes les histoires dont l’écart à l’observation est inférieur ou égal à ε dans chaque coordonnée. Elle s’abstient hors singleton. La séparation minimale du catalogue divisée par deux donne le rayon critique en norme infinie. La stricte inégalité est nécessaire pour une garantie générale, car le milieu de deux trajectoires à la distance minimale est compatible avec les deux à l’égalité. Si l’optimiseur est caché, le minimum porte sur tous les couples d’algorithmes permis pour deux étiquetages distincts. Deux trajectoires différentes d’un même étiquetage ne constituent pas une ambiguïté sur cet étiquetage.

## Contre-exemple structurel

Deux exemplaires d’une même paire figurent ensemble avec le même coefficient à chaque mise à jour. Donner les signes (+, −) ou (−, +) produit exactement la même somme de pertes pour tous les paramètres. Même avec un entraînement complet et avec observation des poids à chaque pas, on ne distingue pas ces deux jeux d’étiquettes. Ceci reste vrai avec un optimiseur déterministe initialisé identiquement. La condition ternaire l’annonce déjà puisque deux colonnes de D coïncident. On ne peut donc étendre une identification inconditionnelle à tous les réseaux.

## Une lecture historique plus forte

Un lot DPO de comparaisons constantes et une référence commune obéissent à l’identité de gradient Jᵀ(tanh(g/2) − y)/2, avec J le jacobien des écarts. Deux histoires à mêmes états et mêmes lots ont la même mise à jour de descente si et seulement si la différence des cibles pondérées reste dans le noyau de Jᵀ à cet instant. Pour comparer tout le chemin, cette condition doit tenir à chaque étape. L’observation des seules extrémités ne vérifie pas cette condition. Un corpus inconnu, l’ordre des lots et les moments d’Adam ajoutent des degrés de liberté.

## Application et risque

Les six premières inversions par régression de C169 ont manqué le seuil annoncé. Les expériences C172 sont donc exploratoires. Les gradients initiaux sont recalculés séparément. On teste la séparation ternaire sur les 2 186 différences non nulles des sept cibles, les résidus exacts sur 128 politiques et les distances critiques sur les six couples modèle et algorithme. La nature analytique du modèle mathématique ne garantit pas que des différences inférieures à la précision d’une machine soient mesurables. Le dossier distingue les équations, le modèle déterministe en précision simple et l’entraînement réel de Tülu.
