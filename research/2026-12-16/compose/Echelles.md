# Deux manières de changer l’échelle et une de déplacer l’origine

[Retour](README.md) · [Définitions](Tulu.md) · [Hypothèse de température](Logistique.md) · [Hypothèse de pression](Pression.md)

On garde les deux lots et les versions de Tülu définis dans [Tulu.md](Tulu.md). Ici les comparaisons relatives exigent simultanément, pour les deux témoins, une hausse française et une baisse anglaise. Jamais de choix séparé des signes après examen. Les directions ont été identifiées dans les mêmes archives en C212.

## 1. Gain avant saturation

Multiplier les marges du supervisé complet par q > 0 avant d’appliquer la fonction commune. Les marges de la version sans maths restent à l’échelle de référence. Un gain appliqué après la transformation n’a pas le même effet. Pour une rampe de seuil t, le score sur le supervisé devient q R_(t/q)(m) par homogénéité simultanée de la marge et du seuil.

Pour une lecture orientée, soit Y(t) la somme des rampes pour la version sans maths et X(t) pour le supervisé. Il faut Y(t) − q X(t/q) > 0 pour tout t positif. Les nœuds sont les valeurs absolues des marges de Y et q fois celles de X. À un nœud de X, on vérifie Y(qt) − q X(t). À un nœud de Y, diviser par q et traiter 1/q. Les fonctions sont affines par morceaux dans la variable choisie. En réunissant les intervalles non positifs, y compris les queues, il reste les intervalles ouverts suivants, arrondis.

| Garantie simultanée | Deux témoins | Deux témoins et demandeur seul |
|---|---:|---:|
| ΔD | (0,511985 à 3,022855) | (0,734392 à 1,549173) |
| ΔA | (0,243786 à 2,779329) | (0,923828 à 1,113972) |

[Calcul rationnel](gain.py) · [Chaque lecture](gains.csv) · [Fractions exactes](ensemble.csv). Pour ΔD relatif, le gain appliqué **après** transformation donnait (1/2, 19688573/6639392) dans [C212](../manquants/Tulu.md). Les deux témoins stabilisent davantage la direction de ΔA que le demandeur seul. La borne 2/5 sur le ratio a été établie à gain commun un uniquement.

## 2. Deux températures logistiques

Pour la probabilité conditionnelle à A ou B, écrire β = 1/T_sans et q = T_sans/T_SFT. Le changement de probabilité orienté est la moitié d’une différence de sommes M(β) − S(qβ), avec tanh(βx/2) pour chaque marge x. Pour les deux lectures relatives de ΔD, la direction tient pour **tout β positif et 0,34 ≤ q ≤ 4,31**. Cet intervalle fermé est suffisant. Les garanties en dehors ne sont pas exactes. Un témoin contraire existe à q = 0,338 et β = 51/40 contre l’invité anglais et un à q = 4,32 et β = 1/1024 contre le marquage français. Les seuils ont été choisis après [exploration](temperature.csv).

**Certificat.** La première partie couvre déjà l’intérieur pour chaque lecture. [Le calcul](logistique.py) traite le reste avec recouvrement. En français, il vérifie respectivement les rapports de 3 à 4,31 et de 4,19 à 4,31 pour l’invité et le marquage. En anglais il vérifie de 0,34 à 0,52 et de 0,34 à 0,42.

* Pour β ≤ 1/1024, utiliser |tanh(u/2) − u/2| ≤ |u|³/24, obtenu par intégration de la dérivée et |tanh(v)| ≤ |v|. Pour β au moins égal à 2 048 ou 8 192 selon la lecture, les queues sont majorées par 2 exp(−|u|). La somme résiduelle est plus petite que l’écart limite des décisions.
* Pour les arguments intermédiaires, encadrer exp(−x) en entiers à l’échelle J = 2^88. Dès x ≥ 72, [0,1/J] suffit. Sinon le développement alterné à l’ordre 18 en x/2048, inférieur à 0,036, a un reste inférieur à 1/J. Les erreurs des arrondis de Horner en unités J s’additionnent au plus comme la série géométrique de raison 0,036. Élargir de trois unités de chaque côté, puis effectuer onze carrés avec arrondis sortants.
* Dans les coordonnées β et γ = qβ, chaque cellule est un trapèze. Toute position dedans est le barycentre de ses sommets. La déviation du barycentre des valeurs par rapport à la valeur intérieure est bornée par (largeurβ² sup|M″| + largeurγ² sup|S″|)/8, par Taylor et la borne de variance du quart du carré de l’étendue. Pour chaque terme, la courbure est majorée par 2|c|x² exp(−β|x|), ou son équivalent en γ. On vérifie que le plus petit écart inférieur aux sommets dépasse l’erreur, sinon on découpe.

Les [773 cellules terminales](certificat.csv) sont recalculées, avec les [contre-exemples](hors.csv). Aucune garantie ici sur les autres jetons à température modifiée.

## 3. Changer la référence du choix

Ajouter h en faveur de l’erreur, de la lettre A, ou de la lettre défendue par le votant désigné. Appliquer le changement aux deux versions, à tous les objets et aux deux témoins. Avec des marges linéaires les ajouts s’annulent. Après saturation la direction peut disparaître. Voici les premières limites de la garantie simultanée des deux ΔD relatifs, un type de décalage à la fois, depuis zéro.

| Biais | Côté négatif | Côté positif |
|---|---:|---:|
| Erreur | −0,480793 | +0,851606 |
| Lettre A | −0,322239 | +0,810892 |
| Votant | −0,980536 | +0,765835 |

Les six limites exactes sont incluses. Au-delà, au voisinage immédiat, il existe une rampe qui fait perdre la garantie. Ce ne sont ni des seuils de phrases réelles ni la preuve d’un effet combiné du gain et du biais.

Par imparité, remplacer les termes avec déplacement négatif par leurs reflets, en inversant leurs coefficients. Pour F(v) = somme des c max(z+v,0), la somme des rampes déplacées est F(h+t) − F(h−t) puisque la somme des coefficients est nulle. Il suffit de chercher les nœuds où l’un des deux arguments vaut une rupture k et l’autre 2h−k. La recherche est affine par morceaux. Si le premier échec est une limite à t = 0, vérifier séparément le seuil et juste au-delà. Pour la décision, les égalités reçoivent un demi-point. [Algorithme](pression.py) et [résultats par sens](pression.csv).
