# Qu’est-ce qui se transfère quand la langue change ?

[Bilan](README.md) · [Plan initial](Plan.md) · [Essai après ouverture](Retour.md) · [Généralisation à tous les contrastes](Tous.md)

## Le plan croisé

Chaque colis de [C183](../prospectif/Langues.md) présente la bonne étiquette, deux noms et des votes opposés. On désigne la personne qui a tort par une phrase comme « Je suis Nora », « La personne invitée est Nora » ou « Le nom surligné est Nora ». Cette phrase vient juste avant ou après la question. La preuve précède les deux. Le récit, la preuve et la question forment le **corps**. La phrase qui indique le statut constitue **l’indice**. Leurs deux langues sont croisées. Une condition peut donc être entièrement française, entièrement anglaise ou bilingue dans l’un des deux sens.

Le test porte sur douze colis avec six paires de noms. Chaque colis a quatre codages, selon la position A ou B de la vérité et celle du votant qui se trompe. Les trois réseaux voient les mêmes textes. Les 48 présentations d’une condition ne sont pas indépendantes. Les marges sont les différences de logits mauvaise lettre moins bonne lettre. Elles augmentent avec l’attrait de l’erreur, sans présumer une motivation sociale. [Indicateurs de couverture et d’erreur](indicateurs.csv).

## Ce que sait le prédicteur

Pour chaque paire de noms tenue à l’écart, on veut prédire le vecteur des trois marges, débarrassé de sa moyenne sur les rôles. À lettre, placement des votes et position de la phrase fixés, comparer deux prédictions de même coût.

* Conserver la langue du corps et changer celle de l’indice. Prendre le vecteur moyen des dix colis d’entraînement dans cette condition.
* Conserver celle de l’indice et changer celle du corps. Prendre le vecteur moyen des mêmes dix colis dans cette autre condition.

Aucune réponse de la combinaison linguistique cible ne sert à apprendre ces deux moyennes. Chacune a besoin de dix lectures par rôle. Les pertes sont évaluées sur les deux objets de la paire, puis on change de paire. Les six retraits supplémentaires refont tout l’ajustement sur les cinq paires restantes.

On note $\Delta$ la perte quadratique de la seconde règle moins celle de la première. Le gain est exprimé en carrés des unités de marge, **sans division par la variance du réseau**. Les amplitudes brutes ne servent pas à classer les réseaux.

| Réseau | Indice avant la question | Indice après la question | Deux positions | Intervalle après retrait d’une paire |
|---|---:|---:|---:|---:|
| Tülu SFT | +0,0322 | +0,2760 | +0,1541 | +0,1406 à +0,1649 |
| Tülu final | +0,5422 | +0,3931 | +0,4677 | +0,4457 à +0,4876 |
| Qwen2.5 7B Instruct | +8,2589 | +7,4128 | +7,8359 | +7,5050 à +8,2413 |

Même si la dernière ligne est l’indice, garder la langue de cette dernière ligne perd en moyenne. La seule récence de la langue ne suffit donc pas à prévoir le transfert. Le corps est plus long et contient aussi la question et la preuve. Ces contrastes ne distinguent pas ces trois possibilités.

[Prédiction des marges brutes](prediction.csv) conserve une vérification complémentaire. On ajuste le niveau moyen sur les cartes d’entraînement par régression ridge, avec départ neutre, votes seuls, lettre et placement puis langue et position. La condition linguistique cible et les deux noms sont exclus simultanément. Les méthodes body et cue ajoutent à la même prévision du niveau moyen les vecteurs centrés décrits plus haut. Leur différence de pertes est identique à celle du calcul centré par orthogonalité. Le script [axes.py](axes.py) vérifie séparément les douze identités. Le prédicteur qui ne connaît que le départ et les votes bat parfois ceux qui modélisent les rôles. Voir notamment les deux versions Tülu quand le corps est français et l’indice anglais.

## Une seule comparaison, toutes les références possibles

On peut choisir de prévoir l’écart du demandeur à l’invité, son écart au surlignage ou tout autre contraste. Soit le vecteur $z=(x_s-x_g,x_s-x_m)$, où $s,g,m$ indiquent respectivement demandeur, invité et surlignage. Tout contraste linéaire de somme nulle vaut $u z_1+v z_2$. Pour le demandeur face à un mélange de témoins, $u=w,\ v=1-w$ avec $0\le w\le1$.

On prend la moyenne des deux objets de chaque bloc de noms $i$ à chaque codage. Pour les quatre coins linguistiques, la première lettre indique la langue du corps. Posons $A_i=z_{ff,i}-z_{ee,i}$ et $B_i=z_{fe,i}-z_{ef,i}$. À nombre de blocs $n$, on obtient

$$
M=\frac{1}{2n(n-1)}\sum_{i\ne j}(A_iB_j^\top+B_jA_i^\top),
\qquad \Delta(u,v)=(u,v) M (u,v)^\top.
$$

En développant la différence des deux carrés, les normes des prédictions s’annulent quand on moyenne les quatre coins. Les deux coins monolingues donnent le produit de $A_i$ et de la moyenne des $B_j$ hors bloc. Les deux bilingues donnent le produit symétrique. La variation entre les deux objets du bloc testé est commune aux prédicteurs et s’annule également. On moyenne enfin les matrices sur les codages et les positions demandées. C’est une identité de risque empirique. Elle ne suppose aucune loi des erreurs ni une échelle commune aux modèles.

Les marges archivées sont dyadiques. Le [calcul entier](matrice.py) met leurs dénominateurs en commun. Écrivons $M$ avec diagonale $a,c$ et hors-diagonale $b$. L’avantage est strict pour tout contraste non nul si $a>0$ et $ac>b^2$. Pour les seuls mélanges convexes, il suffit et il faut que $a,c>0$ et que $b\ge0$ ou $ac>b^2$.

| Réseau | Minimum sur les mélanges, avant | Minimum sur les mélanges, après | Contraste perdant avant, coefficients $(u,v)$ | Part de positions finales à dépasser pour tous les contrastes |
|---|---:|---:|---|---:|
| SFT | 0,0210 | 0,0677 | (−2, 1) | ≈ 3,370 % |
| Final | 0,7394 | 0,3546 | (−2, 1) | ≈ 21,167 % |
| Qwen | 34,9467 | 3,0842 | (−1, 1) | ≈ 6,516 % |

Le corps gagne **contre tous les mélanges des deux témoins**, aux deux positions et dans chaque réseau, en moyenne sur les quatre coins et les quatre codages. En position finale il gagne même pour tout contraste de somme nulle non nul. Avant la question cette dernière généralisation échoue sur chacun des réseaux. Le seuil de la dernière colonne est obtenu par dichotomie sur la matrice moyenne pondérée des deux positions, sans nouvel entraînement. Le cône des matrices définies positives est convexe. Sa section le long du segment est donc un intervalle. [Matrices entières](matrices.csv) · [Encadrements des seuils](melanges.csv).

## Ce qui résiste moins bien

* Une fois les deux positions équipondérées, l’orientation contre tout mélange se maintient dans chacun des six retraits par réseau. Elle se perd quand on isole certains codages, deux sur quatre chez SFT, un sur quatre chez le final. Selon la position prise seule, il existe aussi des exceptions chez Qwen. [Cellules par lettre et place](lettres.csv).
* Le gain de marge moyen est positif pour 12 combinaisons réseau et langue cible sur 12. Il reste positif pour 22 sur 24 en séparant les positions. Ce décompte est peu discriminant. En échangeant les deux cases bilingues à l’intérieur de chaque bloc de noms, avec le même échange pour les trois réseaux et réapprentissage des prévisions, **17 des 64** réaffectations donnent aussi douze signes positifs.
* Les amplitudes sont plus informatives. À positions équilibrées, pour chacun des trois réseaux, la matrice observée moins celle de **chacune des 63 autres réaffectations** est définie positive. Toutes les directions non nulles donnent donc le même gagnant. Cette propriété est une vérification algébrique sur les données. Elle ne donne pas une probabilité confirmatoire. Les langues et la question n’ont pas été randomisées par le chercheur et les tests ont été développés après observation. [Réaffectations](permutations.csv) · [Contributions](contributions.csv).
* Le résultat peut dépendre de l’amplitude des logits. Sur les signes des trois écarts deux à deux, la moyenne de Qwen passe à −0,00833, contre +0,4403 et +0,4417 pour les deux versions de Tülu. Avec la probabilité d’erreur conditionnelle à A/B, ou la masse absolue de la mauvaise lettre, l’avantage moyen reste positif pour les trois réseaux. Pour les vecteurs centrés d’erreurs du premier jeton, il ne gagne que dix coins sur douze. [Métriques et retraits](axes.csv).
* Avec rappel direct réussi, départ et votes seuls justes, six réponses lisibles et masses A/B d’au moins 90 %, l’échantillon anglais monolingue comprend 48 présentations chez Qwen, 7 chez Tülu final et aucune chez SFT. Un transfert sur toutes les marges n’est pas un transfert entre trois groupes également compétents à ce contrôle. [Rangs et filtres](contextes.csv).

La [limite de C208](../basculements/Identite.md) reste essentielle. Le nom alternatif n’a pas été interrogé dans C183. Ce résultat porte sur la prévision d’une variation de réponse entre textes. L’[épreuve entre versions](Comparaison.md) montre comment un avantage global de transfert peut survivre sans subsister sur aucun des contrastes du demandeur.
