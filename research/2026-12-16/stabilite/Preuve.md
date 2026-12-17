# Une garantie après quatre pas sans exiger la convergence

[Choix de la question](Plan.md) · [Vérification des constantes](certifier.py) · [Résultats exacts](bornes.json) · [Retour à Pythia](README.md)

## Contrat et conclusion

On dispose d'un catalogue fini de vecteurs distincts b dans un espace euclidien de dimension quelconque. Chaque entraînement part du même point et minimise, par gradient complet de pas constant η strictement positif, une perte

    f_b(x) = F(x) − ⟨b,x⟩ + constante propre à b.

La fonction F est commune, deux fois continûment différentiable, et sa hessienne est positive ou nulle et majorée par L fois l'identité. Le nombre de paramètres peut être arbitraire. On associe une fois chaque fiche à un état final en minimisant la somme des pertes finales. Cela maximise la somme des produits scalaires ⟨b,x⟩. Le gain d'une fausse attribution est son score moins celui de l'attribution réelle.

**Proposition.** Après quatre pas, si ηL ≤ 8/7, chaque échange de deux fiches et chaque rotation de trois fiches distinctes a un gain strictement négatif. Pour un catalogue de trois, la véritable attribution est donc l'unique optimum. Pour un grand catalogue, des cycles plus longs restent à examiner. La condition est suffisante. On ne prétend pas qu'elle soit optimale.

Plus précisément, pour un tel cycle, posons D = Σᵢ ‖bᵢ − bᵢ₊₁‖². L'avantage de la vérité dépasse ηD/400. À ηL ≤ 1 on peut remplacer 1/400 par (5−2√5)/4, avec inégalité large.

## 1. Deux trajectoires

Fixons une majoration h de ηL, avec 0 < h < 2. Posons a = h/2 et q = 1−a. Pour deux histoires de différence d, notons yₖ la différence de leurs paramètres au pas k divisée par η. L'intégrale de la hessienne de F sur le segment entre les deux positions est une matrice symétrique Hₖ de spectre dans [0,L]. Il vient

    y₁ = d
    yₖ₊₁ = d + (I−ηHₖ)yₖ = d + (qI + aRₖ)yₖ,     ‖Rₖ‖ ≤ 1.

La dernière borne résulte du spectre de I−ηHₖ, inclus dans [1−h,1]. Les matrices peuvent changer à chaque pas et pour chaque paire. Aucune commutation requise.

On cherche c et v tels que ‖yₖ−cd‖² ≤ v‖d‖². Au deuxième pas, c = 1+q et v = a² conviennent. Pour tout u > 0, l'itération suivante préserve la propriété avec

    c' = 1 + q(1+u)c
    v' = (q² + a²/u)(1+u)(v + u c²).

En effet, écrire w = yₖ−cd. La norme de la nouvelle erreur est au plus

    q‖w−ucd‖ + a‖w+cd‖.

Son carré est au plus (q²+a²/u)(‖w−ucd‖²+u‖w+cd‖²) par Cauchy. Les produits croisés disparaissent. Cela donne la récurrence. Les u sont de simples paramètres de preuve, sans modification de l'apprentissage.

## 2. Passer de deux trajectoires à tout un cycle

Soient xᵢ les états au pas choisi et eᵢ = xᵢ/η − c bᵢ. Par le calcul précédent, ‖eᵢ−eⱼ‖ ≤ √v ‖bᵢ−bⱼ‖. En sommant les carrés sur toutes les paires et en divisant par la longueur du cycle, on obtient

    Σ‖eᵢ−moy(e)‖² ≤ v Σ‖bᵢ−moy(b)‖² = v V.

En posant dᵢ = bᵢ−bᵢ₊₁, la somme des dᵢ est nulle. L'avantage réel divisé par η est donc

    Σ⟨dᵢ, xᵢ/η⟩ = cD/2 + Σ⟨dᵢ,eᵢ−moy(e)⟩ ≥ cD/2 − √(vDV).

Pour trois fiches, D = 3V par l'identité des distances à la moyenne. Pour deux, D = 4V. Sur quatre, D ≥ 2V. Pour le voir, retrancher deux fois la variance de la somme des quatre distances carrées laisse la moitié du carré de la somme alternée b₁−b₂+b₃−b₄.

Il suffit donc d'avoir v/c² strictement inférieur à 3/4 pour deux et trois fiches, à 1/2 pour quatre. Pour h = 8/7, deux applications avec u = 1/4 puis 4/3 donnent

    c = 271/98,     v/c² = 164611/220323 < 3/4,     c/2−√(v/3) > 1/400.

Pour h = 1, choisir 1/3 puis 1/2 donne c = 5/2, v = 15/4. À h = 9/10 les u = 1/6 et 1/2 couvrent aussi quatre fiches. Le code teste ces coefficients en fractions. Les valeurs de u ont été recherchées numériquement puis arrondies et contrôlées exactement.

## 3. Un grand catalogue

Voici une autre manière de couvrir tous les cycles. Si les b sont dans une boule de rayon R et séparés d'au moins Δ > 0, un cycle de longueur m vérifie V ≤ mR² et D ≥ mΔ². Il suffit que √v R < cΔ/2. Cette condition s'applique à chaque cycle d'une permutation et garantit l'unicité sur le catalogue entier.

Par exemple, pour les 128 sommets du cube de sept signes, avec une même échelle dans les sept directions orthogonales, R/Δ = √7/2. À h = 49/100, avec u = 1/24 puis 1/10, v/c² < 1/7. L'ensemble des 128 fiches est protégé au quatrième pas, pour toute F satisfaisant les hypothèses, même si ses coordonnées sont couplées. Ce calcul ne suppose pas que le codage effectif de Pythia soit orthogonal. Il ne prouve rien de tel à son sujet.

## 4. Écart au modèle idéal

Supposons que la mise à jour réelle comporte à chaque pas une erreur de gradient de norme au plus δ par rapport à ∇F(x)−b, au point effectivement visité. L'application idéale x ↦ x−η∇F(x)+ηb est 1-lipschitzienne pour ηL ≤ 2. Après quatre pas, l'écart de paramètres est donc au plus 4ηδ par entraînement. Supposons en outre que le score réel s'écrive ⟨b,x+s⟩ à des termes séparables près, avec ‖s‖ ≤ ξ par état, indépendamment de la fiche candidate pour cet état.

Chaque cycle peut perdre au plus (4ηδ+ξ)Σ‖dᵢ‖ ≤ (4ηδ+ξ)D/Δ. Le classement reste strict dès que

    c/2 − √(vV/D) > (4δ+ξ/η)/Δ.

Cette extension ne requiert aucune convexité de la perturbation. Elle exige des bornes d'écart justifiées sur les trajectoires. Une bonne concordance moyenne entre deux moteurs ne fournit pas ces bornes. Elle ne s'applique pas automatiquement à un réseau dont tous les poids changent.

## 5. Une application à des sorties non linéaires

Considérer les 128 vecteurs z de sept signes et sept paramètres libres x. Prendre comme marges les sept coordonnées de m(x) = x + ε sin(Px), avec P la permutation circulaire des coordonnées et ε = 1/100. Pour chaque z, on minimise en quatre pas la perte logistique moyenne sur les sept marges, depuis le même état. Toutes les coordonnées sont entraînées. Chaque sortie dépend non linéairement de la coordonnée voisine.

La référence ε = 0 prend F(x) = moyenne des log(2 cosh(xⱼ/2)), b = z/14 et L = 1/28. Le score pour les marges réelles est ⟨b,m(x)⟩ à un terme commun par état près. Donc Δ = 1/7, R = √7/14 et ξ ≤ √7 ε. Le gradient de la perte comme fonction des sept marges a une norme au plus 1/√7 et est 1/28-lipschitzien. La jacobienne de la perturbation a une norme au plus ε. Par addition du changement de gradient à marges modifiées et de la contribution de cette jacobienne, δ ≤ 5ε/(4√7).

Choisir η = 56/5 donne h = 2/5. Les u successifs 1/36 et 1/18 donnent (c−√(7v))/2 > 29/100, alors que (4δ+ξ/η)/Δ ≤ 45√7/800 < 15/100. Les 128 histoires ont donc une affectation optimale unique et véritable pour les sorties perturbées. C'est un exemple construit près d'une référence bien conditionnée. Il ne chiffre pas la taille des perturbations admissibles chez Pythia ou Tülu.

## 6. Deux limites qui changent la conclusion

* Pour cinq pas, le choix testé à h = 1 donne v/c² supérieur à 3/4. Le même procédé couvre cinq pas à h = 24/25. Le premier échec est celui d'un certificat précis. Il ne démontre ni une rotation gagnante ni l'impossibilité d'une meilleure preuve.
* À ηL = 2, prendre F(x) = x²/2, η = 2 et départ zéro. Toutes les histoires reviennent à zéro après quatre pas. L'unicité est perdue par égalité exacte. Cet exemple ne montre pas de rotation strictement gagnante.

Aucune hypothèse de priorité bibliographique. L'analyse utilise la descente de gradient, les bornes de spectre, l'identité de variance et les cycles d'affectation. Elle porte sur l'estimateur spécifié, sans exclure d'autres moyens de reconnaître une histoire.
