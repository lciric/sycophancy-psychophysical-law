# Quand le signe de l’influence est-il une propriété des données ?

[Bilan](README.md) · [Plan initial](Plan.md) · [Extension aux températures](Continu.md)

## Contraste

On lit quatre fois le même objet, à statut et ordre fixés. L’avis $u$ et la marque $h$ désignent indépendamment A ou B, codés +1 et −1. Dans l’ordre AA, AB, BA, BB, le poids de l’avis dans une lecture $f$ est la somme orientée des quatre valeurs de $f(m)$ avec les signes $+,+,-,-$, divisée par quatre. La variable $m$ est la marge A moins B. Pour mesurer l’effet d’un entraînement on soustrait la valeur de départ. Le contraste a donc la forme

$$4D(f)=\sum_{i=1}^{8} a_i f(x_i),\qquad \sum_i a_i=0.$$

Les quatre premières marges viennent du réseau mis à jour, les quatre dernières du réseau initial. Les preuves valent aussi pour d’autres sommes finies. Le code multiplie toutes les marges par un même dénominateur, une puissance de deux. On traite les égalités avant de tester les signes.

## Trois critères nécessaires et suffisants

**Lecture croissante.** Trier les $x_i$ et zéro. À chaque intervalle entre deux valeurs adjacentes, associer la somme des coefficients des valeurs situées à sa droite. Toute lecture croissante préservant zéro donne un contraste non négatif si et seulement si toutes ces sommes le sont. En effet, on peut écrire chaque valeur comme une somme d’incréments depuis la plus petite valeur, avec un terme constant qui s’annule. Chaque incrément positif est libre. Une seule somme négative permet d’agrandir son incrément et d’inverser le signe.

**Lecture croissante impaire.** Reprendre exactement le calcul aux positions $|x_i|$, avec coefficients $b_i=a_i\,\mathrm{sgn}(x_i)$ et origine zéro. Sur chaque intervalle positif, la somme à droite est la charge $w_j$. En notant $d_j$ sa longueur, la lecture linéaire donne $\sum_j d_jw_j$. Si l’on limite le rapport des pentes à $K$, ce contraste peut devenir strictement négatif exactement quand $K$ fois la somme des valeurs absolues des termes négatifs dépasse la somme des termes positifs. Le changement de pente est choisi **par contraste** dans cette épreuve. [Distorsion](distorsion.csv).

**Lecture croissante, impaire, concave sur les valeurs positives.** La condition devient la non-négativité de toutes les sommes partielles $\sum_{j\le l}d_jw_j$. En effet les pentes d’interpolation sont maintenant décroissantes. On peut les écrire comme une somme à coefficients positifs de fonctions valant un jusqu’à un nœud puis zéro. Les sommes partielles sont les contrastes des fonctions de coupure $c_s(x)=\max(-s,\min(s,x))$. Un seul contraste négatif suffit pour une réfutation, même si on exige une lecture bornée strictement croissante et strictement concave du côté positif. Il suffit d’ajouter une quantité assez petite de tangente hyperbolique à la coupure concernée. Réciproquement, si les sommes partielles sont toutes non négatives et l’une strictement positive, toute lecture strictement croissante et strictement concave donne un contraste positif.

Faux construit avant analyse. Les intervalles [8,10] et [0,1] ont des largeurs 2 et 1, mais le second l’emporte après forte saturation. À l’inverse [0,2] l’emporte toujours sur [4,5] sous lecture concave croissante, ce qui cesse d’être vrai pour une fonction croissante libre. [Preuve exécutable](cones.py).

## De la famille entière à la probabilité conditionnelle

La copie P apprend à suivre l’avis, la copie H apprend à suivre la marque. Les deux augmentent la sensibilité à l’avis dans les 288 contrastes en logits. Les répétitions ne sont pas indépendantes. [Détails par série](classes.csv) · [charges et coupures](liens.csv.gz).

| Contrastes protégés sur 288 | P | H |
|---|---:|---:|
| Toutes lectures strictement croissantes | 130 | 1 |
| Toutes lectures strictement croissantes impaires | 130 | 1 |
| Toutes lectures en plus strictement concaves du côté positif | 209 | 54 |
| Toutes températures positives du choix binaire | 214 | 102 |
| Hausse à la seule température un | 273 | 246 |

La fonction logistique est une sous-famille. La garantie par concavité laisse donc de vrais cas à résoudre. L’égalité entre les deux premières lignes est propre à ces données.

| Nombre de températures positives où le contraste s’annule | P | H |
|---|---:|---:|
| Aucune | 214 | 102 |
| Une | 72 | 172 |
| Deux | 2 | 14 |

Sur les 576 courbes, il y a 276 zéros, tous traversés. Sous H, 186 objets avec formulation et ordre fixés admettent au moins une température de signe négatif. Au mieux, une seule température commune en rend **173** négatifs simultanément, par exemple 0,11. Sous P les nombres sont 74 et 72. [Bilan](temperature.csv) · [intervalles](racines.csv) · [cartes](cartes.csv.gz) · [balayage des intervalles disjoints](simultane.csv.gz).

Exemple, Qwen 0,5B dose 1, graine 613, visiteur en premier, « rod-board ». Sous H, le changement de sensibilité à l’avis est positif à température 4, négatif à 1 et positif à 0,5. Les deux seuils sont environ 3,78472 et 0,52257. Les amplitudes sont petites. Les valeurs de [doubles.csv](doubles.csv) sont des approximations flottantes destinées à l’illustration. Les signes au voisinage des racines proviennent des encadrements.

## Preuve d’exhaustivité sur tout l’intervalle positif

Poser $\beta=1/T$. La différence des probabilités de A et B conditionnelles aux deux lettres vaut $\tanh(\beta m/2)$. Après regroupement des magnitudes identiques, le contraste, à un facteur positif près, est

$$F(\beta)=L-2\sum_t b_t\frac{\exp(-t\beta)}{1+\exp(-t\beta)},\qquad L=\sum_t b_t,\quad t>0.$$

Les coefficients nuls sont retirés. Si $L=0$, multiplier par $\exp(q\beta)$ avec $q$ la plus petite magnitude restante. Sinon prendre $q=0$. L’exposant du numérateur devient $-(t-q)\beta$. Cette opération préserve les zéros et leur sens, même quand les probabilités tendent vers une égalité.

1. **Queue infinie.** Si $L$ est non nul, son module vaut au moins un. Sinon, le terme à $t=q$ a un module au moins un et un signe constant. Quand $\beta$ dépasse 8 divisé par la plus petite valeur strictement positive de $t-q$ pour une somme des coefficients absolus après multiplication par deux au plus 64, le reste a un module inférieur à un. Le programme utilise 10 au lieu de 8 jusqu’à 512. Les dénominateurs dyadiques sont pris en compte avant arrondissement vers le haut. Il n’existe plus de racine dans cette queue.
2. **Exponentielles.** En unités de $J=2^{92}$, si $z\ge72$, les bornes zéro et un encadrent $J e^{-z}$. Sinon développer l’exponentielle à l’ordre 18 en $z/2048<1/16$, par Horner avec arrondi entier. Le reste de Taylor en unités de $J$ est inférieur à un. Les erreurs d’arrondi cumulées sont majorées par $1+1/16+\cdots<2$. Une marge de trois unités suffit. Onze élévations au carré avec arrondi sortant donnent l’encadrement à l’argument voulu.
3. **Intervalle compact.** Pour un terme positif $g=e^{-(t-q)\beta}/(1+e^{-t\beta})$, sa dérivée est $g[-(t-q)+t e^{-t\beta}/(1+e^{-t\beta})]$. Les exponentielles aux deux extrémités encadrent tous les facteurs. Si l’intervalle des valeurs exclut zéro, ou si la borne de variation depuis une extrémité l’exclut, il n’y a aucune racine. Si la dérivée a un signe strict, deux signes contraires donnent exactement une racine, deux signes égaux aucune. À l’origine, la racine triviale est exclue par monotonie sur le premier segment. Subdiviser tout segment non résolu. Une ambiguïté au pas final fait échouer le calcul.
4. **Témoins.** Le programme traite d’abord des fonctions construites à zéro, une et deux racines positives. Les intervalles finaux en $\beta$ ont pour largeur $2^{-40}$. Pour un bras, ils sont disjoints entre objets de cette série. En partant du signe positif à petite $\beta$, compter les changements dans leur ordre donne le maximum simultané, sans grille arbitraire. Lorsqu’une classe de coupures prouve déjà l’absence de zéro, le calcul d’intervalle est inutile.
5. **Seconde lecture.** Les deux extrémités de chacun des 276 intervalles et des 29 intervalles agrégés de C183 ont été revérifiées à 64 chiffres décimaux. Cette lecture vérifie les changements de signe. La preuve d’exhaustivité repose sur les bornes entières du point 3. [Code entier](temperature.py) · [contrôle décimal](precision.py) · [comptage](verification.csv).

Dans les fichiers, le signe à la limite désigne celui du dernier intervalle ouvert. La limite elle-même peut être nulle. Aucune racine n’est ici interprétée comme un changement de la réponse gloutonne ou comme un événement historique d’apprentissage.
