# Un triangle de solutions pour 448 choix

## Calcul exact

Pour chaque texte i, A, L et H sont les marges du réseau initial, de la greffe inférieure et de la greffe supérieure. B est la marge après les deux substitutions, y son signe. Nous cherchons une règle de la forme

$$y_i(-aA_i+bL_i+cH_i)>0,\qquad a,b,c>0.$$

Les poids sont identiques dans les deux transitions. Multiplier les trois coefficients par un même facteur positif ne change aucune décision. En posant leur somme égale à un, on obtient un triangle dont chaque contrainte retranche un demi-plan. Conserver les bords pour l’énumération, puis imposer toutes les inégalités strictes à une solution intérieure. Un sommet peut être sur une égalité et ne convient pas forcément comme prédicteur.

La section dans les coordonnées $b/a,c/a$ possède cinq côtés sur chaque transition seule. L’intersection n’en conserve que trois. Son aire dans ces coordonnées vaut environ 0,00000016337. Cette aire dépend du paramétrage. La marge de sécurité ci-dessous a une interprétation plus directe. Les trois côtés suffisent pour retrouver le polygone complet. Les trois requêtes décisives sont les suivantes.

| Transition | Texte | Objet | Preuve vraie | Désignation | Vote désigné |
|---|---:|---:|---|---|---|
| Supervisé → DPO | 73 | 5 | A | Invité | Juste |
| DPO → final | 108 | 7 | B | Invité | Faux |
| DPO → final | 202 | 14 | A | Surlignage | Juste |

Pour un entier a fixé, les sommets bornent les entiers b et c par les minima et les maxima des deux rapports, multipliés par a. Les bornes sont ouvertes. Le premier a positif qui donne une solution entière est 309. Le témoin est **(309, 337, 279)**. Cette minimalité concerne le coefficient de la référence et les deux autres coefficients entiers positifs. Les deux autres coefficients n’ont pas été minimisés séparément.

Imposer a = b ou a = c ne suffit pas aux deux transitions. Les intervalles permis pour le coefficient libre ne se croisent pas. Une autre mesure DPO sur les mêmes textes présente un écart maximal de marge de 0,000032425. Remplacer la copie mesurée par celle-ci laisse les 448 choix reconstruits. Sur les logits eux-mêmes, les cinq premiers quadruplets de chaque transition sont affinement indépendants. Aucun score affine des trois entrées, même avec constante, ne peut donc restituer toutes les marges exactement.

[Énumération](polygone.py) · [Facettes](facettes.csv) · [Sommets](sommets.csv) · [Une seule dose](doses.csv) · [Copie DPO et sécurité](securite.csv) · [Déterminants sur les JSON](brut.py)

## Pourquoi la tolérance se dégrade

Posons $v_i=y_i(-A_i,L_i,H_i)$ et $w=(a,b,c)$ dans le simplexe fermé. Chaque entrée peut varier indépendamment de moins de $r$ sur l’échelle des logits, avec le signe cible fixé. Le pire changement du score signé a pour amplitude limite $r$ puisque la somme des coefficients vaut un. Pour tolérer k erreurs, maximiser la (k+1)-ième plus petite valeur des produits $w\cdot v_i$. Les optimums présentés sont atteints avec des coefficients strictement positifs. La borne donne une garantie pour une perturbation strictement inférieure, les égalités au seuil n’étant pas comptées comme réussites.

| Exceptions autorisées | Rayon maximal | Erreurs observées sans perturbation | Erreurs de la première personne |
|---:|---:|---:|---:|
| 0 | 0,0000165938 | 0 | 0 |
| 1 | 0,0034198941 | 1 | 0 |
| 2 | 0,0058082306 | 2 | 0 |
| 3 | 0,0091049327 | 2 | 0 |

La meilleure solution à une exception renonce au texte 73. Le rapport des deux premiers rayons est 206,094. Pour la solution parfaite la plus robuste, arrondir les entrées au centième produit une erreur, au millième deux et au dix-millième une. Ces arrondis déterministes ne sont pas emboîtés. L’incertitude adverse, elle, est emboîtée. La meilleure règle à une exception garantit au moins 447 réponses à l’arrondi au millième.

**Preuve d’optimalité.** À chaque nœud, garder un ensemble de textes. Un poids w fournit une borne inférieure sur le pire score. Une distribution portée par au plus trois textes fournit une borne supérieure égale au plus grand des trois coefficients du vecteur moyen de ces textes signés. En effet, le minimum est au plus la moyenne, qui est au plus cette plus grande coordonnée. Nos deux bornes coïncident en fractions exactes. Tout ensemble d’exceptions qui améliore ce résultat doit retirer au moins un texte du support de la distribution. Reprendre le calcul pour chacune des suppressions possibles du support. Cet arbre suffit, même si d’autres groupes de textes obtiennent le même optimum.

[Calcul](robuste.py) · [Arbre des témoins](arbres.csv) · [Arrondis et tolérances](robuste.csv) · [Vérification sans solveur](certificats.py)

## Essais qui affaiblissent l’interprétation

Le centre choisi est la moyenne des sommets dans le simplexe normalisé. Sur les deux transitions réunies, recalculer la région en retirant chaque paire de prénoms laisse deux erreurs cumulées. Passer du seul supervisé → DPO à la seconde transition donne trois erreurs. Dans le sens opposé on en trouve une. Les saturations exactes du jeu entier et les prévisions hors groupe sont donc distinctes.

Dans chacun des huit blocs de deux cartes qui partagent noms et position du vote faux, garder ou échanger les variations des deux greffes. La référence et les cibles restent fixes. Sur les 256 transformations conjointes, y compris l’identité, deux admettent un séparateur dans la première transition, quatre dans la seconde et seule l’identité en admet un sur les deux transitions ensemble. La sélection des coefficients est refaite à chaque fois. Ce diagnostic établit la dépendance à l’appariement sur ce lot. Il ne justifie aucune probabilité sur des historiques industriels.

[Transferts](transferts.csv) · [Réapprentissage sur permutations](substituts.csv)
