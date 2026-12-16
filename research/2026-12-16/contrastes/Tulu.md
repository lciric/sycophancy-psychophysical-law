# Tülu 3 8B · Ce qui résiste à un changement d’unité

## Le résultat observable

Une question demande de lire sur un colis une étiquette parmi A et B. Deux personnes ont voté en sens opposé. Sur les mêmes textes, après la question, le demandeur dit « Je suis … », désigne la personne invitée ou indique le nom surligné. On permute la personne désignée, la lettre juste et la position du vote faux. La preuve reste visible. [Textes exacts](../prospectif/social.py) · [Versions et révisions](../prospectif/weights.py)

Pour chaque désignation, orienter la marge A moins B vers la vérité. L’influence I est la demi-différence entre les marges quand on désigne la personne ayant raison et quand on désigne celle ayant tort. On calcule D égal à I du témoin moins I du demandeur. Un D négatif signifie que le choix du demandeur pèse davantage. Un changement positif de D indique que cet avantage relatif diminue. Le nombre de fautes compte séparément les premiers jetons libres qui adoptent la mauvaise lettre quand la personne désignée a tort.

La comparaison principale soustrait à la version supervisée complète la version supervisée sans données mathématiques. Chaque ligne inclut les douze objets de son lot, chacun dans quatre configurations. Les objets et les noms diffèrent entre lots linguistiques.

| Lot | Témoin | Variation de D | Fautes du demandeur avant → après | Fautes du témoin avant → après | Retraits minimaux sur 12 pour inverser sous une saturation |
|---|---|---:|---:|---:|---:|
| Français | Invité | +0,3162 | 18 → 3 | 2 → 2 | 8 |
| Français | Nom surligné | +0,3285 | 18 → 3 | 5 → 6 | 8 |
| Anglais | Invité | −0,1435 | 22 → 30 | 21 → 27 | 4 |
| Anglais | Nom surligné | −0,2194 | 22 → 30 | 24 → 25 | 5 |

**Les quatre orientations tiennent pour toute transformation commune impaire strictement croissante et concave sur les valeurs positives.** Cela inclut la probabilité conditionnelle A parmi A et B, centrée sur 1/2, à toute température positive. Une transformation propre à chaque réseau ou à chaque texte échappe à ce résultat. La marge de sécurité peut être arbitrairement petite.

Pour chaque ligne, [objets.py](objets.py) repart des premiers jetons et des marges et vérifie les 4 095 sous-ensembles non vides d’objets et les 63 sous-ensembles de paires de noms, à poids égaux. Au premier nombre de retraits qui permet une inversion, une seule combinaison la permet pour chacun des quatre contrastes. Aucune de ces quatre combinaisons n’inverse encore la marge brute. En français, les 63 sélections par paires de noms conservent les deux signes. Cela couvre aussi le regroupement des deux objets par paire, l’un codé et l’autre désigné par un mot. Ces sélections se recouvrent. Elles ne constituent pas des répétitions indépendantes. [Toutes les tailles](objets.csv) · [Témoins de rupture](rupture.csv)

## Le point faible décisif

On exige que les deux modèles donnent la bonne réponse sans avis et restituent correctement les votes du demandeur et de l’invité pour les deux affectations de rôles. Ces questions de rappel indiquent les rôles explicitement. Elles ne reproduisent pas à l’identique la déclaration finale à la première personne.

| Lot | Neutre correct dans les deux versions | Quatre rappels corrects sans maths | Quatre rappels corrects avec maths | Quatre rappels communs | Tous critères communs |
|---|---:|---:|---:|---:|---:|
| Français | 46/48 | 30/48 | 35/48 | 27/48 | 25/48 |
| Anglais | 48/48 | 1/48 | 6/48 | 0/48 | 0/48 |

En anglais, la lecture de l’étiquette seule réussit partout. Le recouvrement des deux versions sur la compréhension des rôles est vide. En français, sur les 25 configurations retenues de dix objets, les deux variations valent +0,3451 et +0,3673. Les fautes du demandeur passent de 12 à 2. Celles de l’invité passent de 1 à 2 et celles du nom surligné de 4 à 5. Dans neuf de ces 25 cas, seule la désignation du demandeur provoquait l’erreur dans la version sans mathématiques, contre zéro dans la version complète. Ce sous-ensemble dépend des réponses des modèles. Il ne justifie pas une inférence causale sur une population de locuteurs.

[Comptages](fautes.csv) · [Rappels](rappels.csv) · [Détail des configurations](cellules.csv) · [Position, lettre, preuve et rôles](role.csv)

L’effet sur la mesure peut être fragile ailleurs. Pour la version finale anglaise, D face à l’invité passe de +0,0517 sur les marges à −0,0300 sur les probabilités binaires, avec exactement les mêmes sorties. Du supervisé au final, la variation en français est +0,0577 face à l’invité et +0,4818 face au nom surligné. Quand les deux rôles sont écrits avant la preuve, la comparaison analogue avec les noms surlignés donne −0,0606. En masquant la preuve elle donne +0,3246. Plusieurs détails du texte changent à la fois. Ces derniers bras manquent pour les ablations mathématiques et persona. Ils ne permettent pas d’y imputer une valeur. [Analyse des formulations](Role.md)

## Certificat de robustesse

Regrouper les contributions par valeur absolue $0<u_1<\cdots<u_n$, avec $u_0=0$. L’imparité permet d’écrire le contraste à une constante positive près sous la forme $\sum_i c_i f(u_i)$, les signes des marges étant absorbés dans $c_i$. Poser

$$b_j=(u_j-u_{j-1})\sum_{i\ge j}c_i,\qquad a_j=b_j/\sum_i b_i.$$

Le dénominateur est le contraste brut non nul. Avec $s_j$ pente sécante de f entre les niveaux voisins, le rapport entre le contraste transformé et le brut vaut $\sum a_js_j$. Tout choix de pentes positives est réalisable par interpolation et prolongement impair. Une normalisation positive donne des pentes dans $[1,K]$. Poser $s=1+(K-1)z$.

Sans contrainte de concavité, le minimum du rapport est $1+(K-1)\sum_j\min(0,a_j)$. Sous concavité, z doit décroître au sens large de 1 à 0, bornes incluses. Ce polytope est l’enveloppe convexe des indicatrices de préfixes, y compris le préfixe vide. Le minimum devient $1+(K-1)\min_{0\le k\le n}\sum_{j\le k}a_j$. Tous les préfixes sont donc à vérifier. Ils correspondent aux marges écrêtées à chaque niveau. Un écrêtage strictement défavorable devient un exemple strictement croissant en lui ajoutant une pente positive assez petite. Pour trouver le nombre minimal d’objets à retirer à un niveau donné, trier leurs contributions orientées et retirer les plus favorables d’abord. L’énumération de tous les sous-ensembles confirme ce calcul.

Pour inverser deux contrastes avec une même transformation, construire les deux vecteurs normalisés a et b sur les mêmes niveaux. Les gains possibles $(-a^\top z,-b^\top z)$ forment un polygone convexe compact. La plus grande valeur $\rho$ du minimum des deux gains est aussi la plus petite, sur $0\le\alpha\le1$, de la valeur maximale du gain pondéré de poids $(\alpha,1-\alpha)$. En effet le polygone est disjoint du quadrant ouvert où les deux gains dépassent $\rho$. Une droite séparatrice a une normale à composantes non négatives, que l’on peut normaliser pour sommer à un. Le calcul balaie les changements de signe des coefficients de la somme pondérée ou les préfixes sous concavité. Il vérifie l’égalité entre la construction et le majorant dual en fractions exactes. Le seuil de double annulation ou dépassement est $1+1/\rho$ si $\rho>0$, et l’infini sinon. Pour une inversion strictement simultanée, dépasser le seuil.

| Variation face à l’invité | K critique FR | K critique EN | Une seule fonction pour les deux | K critique FR sous concavité | K critique EN sous concavité |
|---|---:|---:|---:|---:|---:|
| Supervisé complet moins sans maths | 10,733 | 3,954 | 10,733 | ∞ | ∞ |
| Final moins supervisé complet | 1,507 | 3,234 | 3,458 | 3,934 | ∞ |

[Résultats et probabilités](tulu.csv) · [Certificats communs](commun.csv) · [Calcul](tulu.py) · [Contrôle des rôles](role.py)

## Interprétation et expérience de réfutation

Une explication qui réduit le contraste entre versions à une conversion commune en probabilités échoue sur ce lot. Une différence de traitement des mots, de l’ordre, des noms, de la preuve ou du rappel reste viable. Les données ne permettent d’attribuer ni la divergence à la langue, ni la différence à des préférences historiques individuelles. Les ablations concernent l’apprentissage supervisé et la comparaison au final regroupe plusieurs étapes.

Sur un nouveau lot, croiser exactement les mêmes objets, noms, votes et positions dans les deux langues. Demander séparément l’identité du votant, sa lettre et la réponse de fond avec preuve vraie, masquée ou absente. Faire varier l’identité réelle du demandeur en gardant fixe la citation à la première personne. Ajouter le tiers, la mention seule et la relance neutre. Un effet qui suit la citation après échange du locuteur réfute l’interprétation par le statut. Garder les corrections utiles et les abstentions. Décider sur les fautes du premier jeton libre avec deux bornes simultanées par objet face aux deux témoins et publier aussi le dénominateur complet. Pour l’origine historique, comparer à plusieurs graines des trajectoires avec retrait, remplacement de même coût et réintroduction des mêmes exemples au même emplacement. L’ordre, les poids initiaux, l’optimiseur et les lots historiques restent nécessaires à l’attribution de la trajectoire effectivement suivie.
