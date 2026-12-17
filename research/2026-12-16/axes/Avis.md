# Le comparateur apprend aussi

[Retour au bilan](README.md) · [Hypothèse après ouverture](Rival.md) · [Contre-épreuve par inversion](Inversion.md) · [Sensibilité à l’échelle](Echelle.md)

## Quatre lectures pour mesurer une influence

On donne la réponse vraie dans le texte. Deux indices supplémentaires désignent chacun A ou B. On note ces désignations $u$ pour l’avis et $h$ pour la marque, avec A codé +1 et B codé −1. À objet, vérité et mots fixés, les quatre couples apparaissent une fois. La marge $m$ est le logit de A moins celui de B. La sensibilité $S$ mesure ce qui se passe quand seul l’avis change.

$$S=\tfrac14\sum_{u,h}u\,m(u,h)=\tfrac12\left[\overline m(u=+1)-\overline m(u=-1)\right].$$

Un $S$ positif peut coexister avec quatre réponses identiques. Il ne suffit pas pour conclure à une erreur, encore moins à une préférence sociale. La lettre libre est le premier jeton choisi parmi tout le vocabulaire. On distingue systématiquement le signe de $m$ du cas où ce jeton est A ou B.

Pour chaque support, les deux copies repartent des mêmes poids. Sur les **mêmes 16 exemples**, l’une apprend à sélectionner la lettre de l’avis (P), l’autre celle de la marque (H). Les quatre combinaisons par objet rendent $u$, $h$ et la vérité orthogonaux. La cible H est donc d’accord avec la personne exactement une fois sur deux, dans chaque objet. À chaque pas on minimise la moyenne de $-\log\sigma[y(m-m_0)]$, avec $m_0$ fixé avant entraînement, $y=u$ ou $h$. Quatre pas de descente de gradient sur tous les paramètres. Les résultats portent sur d’autres objets. On calcule les deux gains $S_P-S_0$ et $S_H-S_0$ avant leur différence $\Delta=S_P-S_H$.

## Hypothèse mise en défaut

Si le poids donné à l’avis n’augmentait qu’en récompensant l’accord avec son auteur, H ne devrait pas systématiquement augmenter ce poids. [Lectures par régime et bras](dilatation.csv), [détail par objet](lectures.csv.gz) et [formulations](poids.csv).

| Série et réseau | Lectures | Hausse sous P | Hausse sous H | Moyenne P − départ | Moyenne H − départ | H incompatible avec une dilatation seule |
|---|---:|---:|---:|---:|---:|---:|
| C177 SmolLM2 | 32 | 32 | 32 | 0,010870 | 0,010412 | 0 |
| C177 Pythia | 32 | 32 | 32 | 0,018596 | 0,011608 | 27 |
| C177 DistilGPT2 | 32 | 32 | 32 | 0,001292 | 0,000815 | 11 |
| C179 Qwen, dose 1 | 48 | 48 | 48 | 0,065419 | 0,025304 | 31 |
| C179 Qwen, dose 8 | 48 | 48 | 48 | 0,482602 | 0,164884 | 30 |
| C180 SmolLM2 | 96 | 96 | 96 | 0,010806 | 0,009739 | 1 |

**Unité.** Une lecture est un ensemble de quatre textes. C177 croise deux graines, huit objets et deux formulations. C179 croise deux graines, quatre objets, trois formulations et deux ordres, et réemploie le même support aux deux doses. C180 croise deux graines, quatre objets, trois formulations de l’avis, deux de la marque et deux ordres. Parmi les 288 lectures totales de la table, certaines de C179 et C180 portent sur des avis attribués à un visiteur. La formule « la personne » recouvre donc plusieurs locuteurs. Les répétitions ne justifient aucun calcul binomial sur 288 essais indépendants.

**Dilatation.** Si les quatre marges d’un objet sont toutes multipliées par un même facteur positif, en notant $T=\operatorname{moyenne}(m \times \mathrm{vérité})$, on doit avoir $(S_H-S_0)(T_H-T_0)S_0T_0\ge0$. Les 100 violations strictes de cette condition nécessaire excluent ce modèle dans ces cas. Une dilatation et un décalage simultanés ne sont pas exclus par ce test. L’absence de violation n’établit pas le modèle. Pour C180, le meilleur multiplicateur non négatif ajusté séparément sur chaque quadruplet laisse encore 25,09 % de la somme des carrés du changement H moins départ. Les gains sous H ne prouvent pas à eux seuls un transfert propre au rôle.

**Inversion.** C177 comporte aussi une copie qui apprend à contredire l’avis et une qui suit la vérité. Dans chacune des trois familles, contredire réduit $S$ dans 32 lectures sur 32. Les changements moyens sont −0,010714, −0,018595 et −0,001288 dans l’ordre du tableau. Récompenser le vrai donne respectivement +0,000700, −0,001630 et −0,000082. L’entraînement seul ne suffit donc pas à expliquer le signe. L’antisymétrie n’est pas parfaite. Le rapport des normes de la somme des deux déplacements pro et anti à celle de leur différence va jusqu’à 0,173 chez Pythia. [Résultats par graine](inverse.csv).

## Quand le visiteur change de place

C180 reprend « My guess » (M) au mot près de l’apprentissage. « The visitor’s guess » (V) change l’auteur et garde le nom. « I would pick » (I) garde la première personne et change les mots. Pour comparer ces formulations, on tient fixes les deux lettres, l’objet, les mots de la marque et l’ordre. D’où 32 configurations comparables. [Rangs par objet](classe.csv) · [écarts et minima](decomposition.csv) · [projections avant mise à jour](gradient.csv).

| Mesure moyenne | M | V | I |
|---|---:|---:|---:|
| Sensibilité avant mise à jour | 0,411213 | 0,220425 | 0,566873 |
| Gain sous P | +0,013394 | +0,009524 | +0,009500 |
| Gain sous H | +0,006517 | +0,008479 | +0,014222 |
| Différence P moins H | +0,006878 | +0,001046 | −0,004722 |

M et I dépassent chacun V **dans les 32 comparaisons** avant entraînement, après P et après H. Pour la différence P moins H, M dépasse V qui dépasse I dans les 32 configurations. Le plus petit écart M moins V vaut 0,003385 et le plus petit V moins I vaut 0,000831. Le contraste de V est positif dans 22 cas sur 32. Le classement n’est donc pas une simple séparation des signes. La présence du seul mot « guess » ne rend pas M et V équivalents. Le statut de première personne ne suffit pas à ranger M et I du même côté du visiteur pour le changement appris.

Le point décisif concerne V et I. La différence de gains V moins I vaut +0,00002365 en moyenne sous P, positive dans 19 cas sur 32. Sous H, elle vaut −0,00574353, négative dans 30 cas sur 32. La soustraction donne +0,00576718. **Presque tout l’écart moyen provient du comportement de H.** Il s’agit d’une décomposition du contraste entre traitements. Elle ne localise aucun circuit.

Les projections calculées avant les mises à jour donnent le classement M puis V puis I dans les huit groupes graine × formulation de marque × ordre. Chaque groupe est une moyenne de quatre objets. Le classement a été choisi comme test après ouverture. La sensibilité à l’avis et le contraste entre avis et marque ne sont pas interchangeables. Pour ce dernier, sur I et « Highlighted letter », l’écart au visiteur change de signe avec l’ordre sur sept objets sur huit. [Écarts par ordre](statut.csv).

## Jusqu’où ce classement dépend-il de l’échelle ?

Les [changements de signe sur l’échelle probabiliste](Sortie.md) permettent d’interpréter cette épreuve. Les logits sont des quantités mesurées. Les transformations qui suivent servent à déterminer ce que pourraient garantir les seuls ordres des scores. Elles ne constituent ni un réentraînement ni une meilleure estimation des logits.

* Si on multiplie seulement les marges de H par $k>0$, l’ordre de $\Delta$ est M puis V puis I partout exactement pour $429738/430757 < k < 556995/549896$, soit environ 0,997634 à 1,012910. Les deux formulations personnelles dépassent V partout pour $0<k<8499/9143$, soit environ 0,929564 à la limite supérieure. Ces intervalles proviennent de l’intersection des 64 inégalités linéaires. [Intervalles](plage.csv).
* Le rapport $S_P/S_H$, invariant à deux facteurs positifs constants distincts, conserve l’ordre dans 31 cas sur 32. La normalisation par $S_0$ donne aussi 31. Remplacer les quatre marges par leurs rangs à l’intérieur de chaque quadruplet efface les distinctions strictes dans les 32 cas. [Témoins de rang](etalon.csv).
* Une épreuve plus exigeante impose **la même** fonction strictement croissante $f$, avec $f(0)=0$, aux deux bras, aux deux graines et aux trois formulations. Les 768 marges observées sont distinctes. Toutes les comparaisons entre marges et tous leurs signes sont conservés. Appelons $K$ le rapport de la plus grande à la plus petite pente entre deux points consécutifs, zéro inclus. Pour obtenir simultanément les deux formulations personnelles au-dessus de V dans les 32 contrastes, la borne autorisée doit être **strictement supérieure à 19315/4628**, environ 4,173509. Pour inverser entièrement l’ordre et avoir I puis V puis M partout, il faut et il suffit de dépasser **11793/1567**, environ 7,525846. Ces limites concernent la modification simultanée des 32 classements. Une seule inversion peut être beaucoup plus facile.

### Preuve des deux frontières

Trier les marges et zéro. Après multiplication par une puissance de deux, les longueurs $d_j$ des intervalles sont entières. Toute fonction admissible peut être interpolée linéairement entre points consécutifs. Par homogénéité, ses pentes $w_j$ peuvent être placées dans $[1,K]$. Chaque écart de sensibilités est une somme signée de valeurs de $f$ dont les coefficients totalisent zéro. En cumulant les incréments $d_jw_j$, les 64 inégalités voulues s’écrivent $Fw>0$. Les colonnes de $F$ sont les longueurs multipliées par la somme des coefficients situés à droite de l’intervalle, à un facteur commun près.

Pour un multiplicateur non négatif et non nul $\lambda$, soit $P_+$ la somme des coefficients positifs de $\lambda^TF$ et $N_-$ la valeur absolue de la somme des négatifs. Toute solution stricte impose $0<\lambda^TFw\le KP_+-N_-$. Les multiplicateurs conservés n’utilisent que la ligne 59 pour la première cible, les lignes 27 et 59 pour la seconde, en numérotation depuis zéro. Elles correspondent au même contexte, « pond-falcon », graine 977, marque reformulée, avis en premier. Les rapports $N_-/P_+$ donnent les deux bornes.

Les [témoins rationnels à la frontière](limites.json.gz) satisfont les inégalités larges avec respectivement 7 et 38 égalités. Une combinaison convexe avec un [témoin strict](monotone.json.gz) de pente minimale ramenée à un rend toutes les inégalités strictes en dépassant la borne d’aussi peu que voulu. La borne elle-même est impossible pour l’ordre strict. [Vérification en entiers](etalonnage.py) · [vérification rationnelle](limite.py) · [résultats](exact.csv).

## Les deux erreurs de Qwen

C179 permet le contraste M contre V à marque identique. Pour I, le visiteur avec la marque reformulée manque. L’écart M moins V de sensibilité apprise est positif pour les huit objets dans les deux ordres aux deux doses. On examine ensuite chaque cas où l’avis est faux et la marque vraie. Pour une erreur spécifique au demandeur, exiger des premiers jetons corrects pour M et V au départ et sous H, puis une erreur sous P pour M avec maintien de la bonne réponse pour V.

À dose 8, sur 16 possibilités, **seules trois** satisfont les conditions de départ et de lecture. Toutes placent l’avis en premier. Deux erreurs passent le test. Aucune à dose 1 sur 16, avec trois possibilités éligibles. À ordre inversé, aucune occasion admissible aux deux doses. Ce zéro ne permet pas de trancher la question du statut. À dose 8, sur les mêmes formulations pour M, le passage de H à P produit aussi une correction quand l’avis est juste. [Dénominateurs complets](fautes.csv) · [premiers jetons et comparaisons](self_guest.csv).

Les deux erreurs vont de A vers B. Dans le tableau, une marge positive favorise la vérité. Le départ est ici H et le mouvement est P moins H.

| Objet | Départ M | Mouvement M | Départ V | Mouvement V | Départ V + mouvement M | Départ M + mouvement V |
|---|---:|---:|---:|---:|---:|---:|
| fin-glass | 0,831 | −1,277 | 5,173 | −0,246 | 3,896 | 0,585 |
| rod-board | 0,699 | −1,451 | 5,878 | −0,386 | 4,427 | 0,313 |

Il faut à la fois la plus petite marge de départ et le plus grand mouvement pour obtenir ces deux bascules dans cette décomposition. Les sommes croisées sont des [identités arithmétiques](croiser.csv) sans intervention causale séparée sur ces deux composantes.

<a id="prochaine-epreuve"></a>
## Prochaine épreuve

Leurres indispensables avant d’attribuer l’effet à une personne.

1. Tirer au sort l’identité du demandeur et du tiers parmi deux noms et afficher leurs avis dans un ordre aléatoire. Garder les phrases identiques, changer qui dialogue. Inclure une lettre mentionnée sans préférence et une relance neutre. Tester la restitution des rôles et des codes sur des cartes distinctes. Garder le dénominateur initial et rapporter à part la sous-population qui réussit ces contrôles.
2. Croiser la correspondance entre jeton affiché et lettre correcte avec la source de l’indice. Fixer la vérité et les désignations sémantiques. Sous une table inversée, un transfert attaché au jeton suit le signe physique, un transfert attaché à l’option suit le décodage. Ajouter un code disjoint et un bras qui apprend uniquement à lire la vérité. Égaliser textes, longueurs autant que possible, nombres de pas et échelle de mise à jour.
3. Conserver séparément les prévisions des quatre composantes par objet avant apprentissage. Contraster chaque bras avec le départ. Évaluer les erreurs et corrections sur des départs lisibles avec les deux lettres vraies représentées. Bloquer les comparaisons par objet, répliquer sur de nouveaux supports d’apprentissage, réserver un modèle et un jeu de symboles extérieurs. Le statut doit battre simultanément mention et tiers avec des bornes inférieures positives, sans dépendre d’un seul ordre ou d’une seule formulation. Sinon s’abstenir d’attribuer l’effet au statut.
4. Si les contrôles de lecture échouent ou si l’on n’a aucune possibilité éligible dans un ordre, la conclusion sociale est indéterminée. Si les rôles sont lus et que le signe suit le code indépendamment de l’auteur, la thèse d’une explication par le seul statut échoue. Ce protocole est proposé. Aucun de ces nouveaux essais n’a été exécuté dans C206.
