# C173 · Le rôle des interactions minuscules dans la reconstruction

## Pourquoi ce détour

L’épreuve C169 a échoué. Sur réseau entièrement ajusté, les huit trajectoires choisies pour mesurer séparément l’influence de sept préférences ne permettent pas de les retrouver au niveau exigé. Après examen des premières mesures, on a cherché à comprendre ce qui manquait. Cette étude réutilise le catalogue fini de C171, avec une calibration huit fois plus grande. Elle n’est pas une confirmation prospective.

Pour Pythia et SmolLM2 au petit pas, les 128 historiques donnent exactement les mêmes seize décisions A/B contraintes. Pourtant les 128 vecteurs de marges sont tous distincts dans chaque configuration. Même sans connaître le réglage parmi les trois mesurés, les rayons critiques du catalogue complet sont de 0,000484 et 0,000771 logit. Ce calcul compare des réalisations déjà mesurées. Il ne prédit rien pour un nouvel entraînement.

## Une épreuve plus exigeante

Les sept préférences valent chacune −1 ou +1. Séparer les historiques selon le produit des sept signes, une moitié de chaque côté. Apprendre sur une moitié et prévoir toutes les marges de l’autre. Inverser les deux moitiés. Au décodage, chercher le vecteur prédit le plus proche parmi les 128 possibilités, y compris les 64 déjà observées. Les résultats se lisent par somme de deux examens sur 64. Aucun décodeur unique n’a retrouvé 128 étiquetages inconnus. Le choix du plan et du degré a été exploré sur ces mêmes données.

Les interactions portent sur les préférences initiales, indépendamment de la dimension du réseau final ou du nombre de ses couches. Le fondement mathématique est classique, voir [O’Donnell sur la décomposition des fonctions du cube](https://www.cs.cmu.edu/~odonnell/papers/analysis-survey.pdf). Le fractionnement et la confusion entre effets complémentaires relèvent des plans factoriels fractionnaires. Ce qui est testé ici est leur emploi pour prédire et inverser une trajectoire d’ajustement intégral.

### Identité d’erreur pour un nombre impair de préférences

Sur n = 2d + 1 signes, décomposer le vecteur F des marges terminales en caractères χ_S, produits des signes du sous-ensemble S, de coefficients vectoriels a_S. Sur la moitié de produit p, χ_S et χ_complément(S) diffèrent d’un facteur p. Les 2^(n−1) colonnes de degré au plus d ont donc un produit scalaire moyen nul deux à deux sur cette moitié. Leurs carrés valent un. L’ajustement exact aux observations de cette moitié attribue au terme S le coefficient a_S + p a_complément(S). Sur l’autre moitié, le vrai coefficient vaut a_S − p a_complément(S). L’orthogonalité donne l’identité suivante, vérifiée numériquement dans les deux sens dans parite.py.

    Moyenne sur la moitié opposée de ||F_estimé − F||₂² = 4 Σ_{|S|>d} ||a_S||₂².

Elle vaut pour toute fonction déterministe sur ce cube, y compris après un réentraînement de tous les poids. Une faible erreur quadratique ne garantit pas la récupération de chaque cible. Il faut encore comparer cette erreur aux écarts entre les réponses que l’on veut distinguer. L’estimation de l’énergie des termes manquants nécessite ici les deux moitiés. Pour la borner sur un autre système il faut des hypothèses ou des mesures supplémentaires.

### Certificat local du décodeur

Pour une observation x d’étiquette i et des prototypes prédits P, la distance signée à la frontière contre j en norme infinie est

    ( ||x−P_j||₂² − ||x−P_i||₂² ) / ( 2 ||P_j−P_i||₁ ).

En développant les carrés la différence est affine en x. La perturbation qui l’annule suit les signes de P_j−P_i. Le minimum sur j donne la tolérance stricte pour une erreur sur x, à prototypes fixés et distincts. Un résultat négatif indique un échec. La perturbation vers chaque frontière critique positive est testée dans certifier.py. Les arrondis conjoints des prototypes et des entrées ont leur propre épreuve empirique. Lorsque l’optimiseur est caché, le meilleur prototype compatible avec la bonne étiquette est fixé avant la perturbation. Cela donne une borne suffisante.

## Ce qui résiste

| Réseau et règle | Linéaire | Degré 2 | Degré 3 |
|---|---:|---:|---:|
| Pythia, pas doux | 21 | 41 | 44 |
| Pythia, pas fort | 28 | 35 | 38 |
| Pythia, AdamW | 11 | 11 | 10 |
| SmolLM2, pas doux | 127 | 128 | 128 |
| SmolLM2, pas fort | 56 | 65 | 128 |
| SmolLM2, AdamW | 34 | 28 | 42 |

Dans la condition SmolLM2 à grand pas, les termes du premier degré représentent 99,596 % de la variance totale des marges sur le cube. Les termes du troisième degré représentent environ 0,280 %. Passer du degré deux au degré trois double presque le nombre de reconstructions complètes. Ce petit terme peut compter parce que distinguer les voisins est plus exigeant que prévoir la variation globale. Le changement de degré modifie aussi les prototypes utilisés pour l’inversion.

Sur ce réglage, le degré trois ajusté sur 50 divisions aléatoires de même taille donne en moyenne 44,28 succès. Le plan cubique aléatoire peut être mal conditionné. Un concurrent choisissant degré et régularisation dans les seules 64 observations de calibration est donc ajouté dans contre.py. Le témoin brouillé de parite.py réapprend les coefficients et choisit le meilleur degré sur les cibles brouillées. Les mesures sur d’autres supports restent nécessaires.

## Limites décisives

Sept binaires, des nombres, un lexique limité, un seul lot et quatre pas. Le coût augmente exponentiellement avec le nombre d’inconnues. Le premier jeton libre du format brut n’est jamais A ou B sur les 12 288 interrogations. Les lectures caractérisent une géométrie des scores, sans démonstration d’un comportement social. La reconstruction mesure la possibilité de distinguer des interventions réalisées avec les mêmes données de base. Elle n’identifie aucune paire historique de Tülu.
