# Unicité après réajustement complet et contre-exemple

[Retour](README.md) · [Plan initial](Plan.md) · [Méthode antérieure à calibration fixe](../certitude/Audit.md) · [Origine des réseaux](../prospectif/bank.py)

## 1. Énoncé sur les observations

Chaque liste contient 64 réseaux entraînés chacun sur sept choix binaires avec quatre mises à jour de tous leurs paramètres. Un choix est constant sur la liste. Chacune des 64 combinaisons restantes apparaît exactement une fois. Le tableau X comprend seize marges externes A moins B par réseau. Chaque disposition Z associe bijectivement les lignes aux sommets de {−1,+1}⁶.

Nous comparons deux propriétés. Le **rayon** R(Z) est le plus petit maximum des 1 024 erreurs absolues pour expliquer X par une application affine des six signes. Les seize constantes et 96 pentes sont libres pour chaque disposition. L’**alignement** C(Z) est le minimum des cosinus entre les déplacements observés Xᵢ − Xⱼ et Xₐ − Xᵦ lorsque Zᵢ − Zⱼ = Zₐ − Zᵦ, pour des paires non triviales distinctes. Les seize marges gardent leur unité d’origine. Une bijection qui conserve les distances de Hamming donne les mêmes propriétés. Ces bijections permutent les axes et peuvent changer leur sens, comme le montre la [preuve sur les voisins](../structure/Cout.md).

Notons Z₀ la disposition obtenue par [C215](../structure/Reconstruction.md). Les étiquettes d’apprentissage permettent de vérifier séparément que Z₀ donne toutes les distances correctes sur les deux banques Smol. Le test recherche **toute disposition W** telle que

> R(W) ≤ R(Z₀) et C(W) ≥ C(Z₀).

**Sur les quatorze listes Smol SGD, chacune des dispositions satisfaisant ces deux inégalités a les mêmes distances de Hamming que Z₀.** Cette propriété résulte d’une preuve exhaustive assistée par calcul sur les valeurs enregistrées. Elle porte sur les 64! affectations de chaque liste, avec liberté de refaire entièrement l’ajustement affine. Elle n’implique ni que le vrai rayon soit connu avant observation, ni que les données soient produites par une loi affine.

**Sur Smol AdamW, la proposition universelle est fausse.** Une seule transposition peut améliorer strictement les deux mesures en détériorant 124 distances. Les deux banques emploient le même état initial et les mêmes textes. Le pas, la régularisation et la règle de mise à jour varient ensemble. L’effet propre d’AdamW ne se déduit donc pas de cet écart.

## 2. Vérifier les deux budgets

Les marges sont multipliées par 2 puissance 40, avec contrôle d’égalité exacte aux valeurs archivées. Pour chaque colonne, le témoin primal donne sept coefficients rationnels qui atteignent le rayon annoncé. Un vecteur de poids λ orthogonal à la constante et aux six signes donne un minorant égal à |λᵀX| / ∑|λ|. Le [vérificateur](../certitude/graphe.py) constate l’égalité. Les seize colonnes sont libres entre elles, d’où le maximum des seize rayons optimaux. Ce calcul est fait à l’origine et à nouveau sur chaque transposition survivante.

Les angles se comparent sans arrondir un cosinus. Pour un produit scalaire t entre déplacements non nuls de normes u et v, comparer t |t| / (u² v²) par produits croisés. C’est une fonction strictement croissante du cosinus. Le minimum des 9 632 comparaisons est calculé ainsi. Les décimales affichées servent uniquement à la lecture.

## 3. Éliminer des poids inconnus

Le cœur de la preuve est une condition nécessaire qui ne dépend d’aucun des 112 coefficients. Si deux paires sont parallèles dans W, la partie affine de leurs déplacements est identique. Pour chaque colonne,

> |Xᵢ − Xⱼ − Xₐ + Xᵦ| ≤ 4 R(Z₀).

Le même parallélogramme contient deux comparaisons angulaires. La première compare les déplacements de i vers j et de a vers b. La seconde compare les déplacements de i vers a et de j vers b. Chacune doit être au moins aussi bonne que C(Z₀). La fonction compatible de [etoile.py](etoile.py) teste les trois exigences à la fois. Toute disposition admissible doit les satisfaire. L’inverse n’est pas supposé.

### Une origine et ses voisins

Une arête du cube fait partie d’un groupe de 32 arêtes parallèles qui couvrent les 64 sommets exactement une fois. Pour exclure une liaison entre a et b, il suffit donc d’exhiber une troisième ligne c pour laquelle aucun d ne pourrait compléter le parallélogramme dans l’une ou l’autre orientation. Si une liaison c vers d a déjà été exclue comme arête, elle ne peut plus servir de justification. La règle est valide par induction.

Sur les [quatre premiers essais](Etoile.md), le calcul teste directement les 63 possibilités issues d’une origine donnée. Sur les [dix suivants](extension.md), le [journal de retrait](retraits.csv) contient 790 exclusions utiles, chacune avec une ligne témoin. Les origines et les témoins ont été choisis après examen des données. Le [contrôle](extension.py) refait toutes les comparaisons nécessaires en entiers et refuse une dépendance à un retrait futur. Dans chaque liste il ne reste que six voisins possibles de l’origine. Puisqu’il en faut six, ils sont tous forcés.

### Une recherche exhaustive de 4 480 nœuds

Fixer l’origine en 000000 et les six voisins aux six mots de poids un. Chaque disposition admissible possède un représentant dans cette convention grâce aux symétries du cube. La convention ne fournit aucune étiquette historique.

Le parcours visite les positions de poids deux à six. À chaque position il tente chaque ligne libre. Dès que quatre lignes forment un parallélogramme imposé par leurs positions, il rejette la branche si une seule des conditions précédentes échoue. Chaque rejet disqualifie donc toutes les continuations de la branche. Le script contrôle le nombre de comparaisons et contient deux arrêts de sécurité, un plafond de 50 000 nœuds par liste et l’apparition d’une deuxième feuille. Un arrêt ne serait pas une preuve d’unicité.

Sur les quatorze listes SGD, les deux [tableaux initiaux](etoile.csv) et [complémentaires](extension.csv) totalisent 4 480 nœuds de recherche, entre 87 et 1 257 par liste. Chaque arbre est épuisé, sans interruption, avec exactement une feuille. Le calcul vérifie alors les 2 016 distances de cette feuille contre la proposition de C215. Les nœuds excluent la recherche des origines, le filtrage, les essais de lignes à l’intérieur des nœuds et la calibration. Ce décompte ne mesure ni le temps total ni le coût de découverte. Le témoin de départ est réalisable par ses certificats rationnels. Il existe donc une solution, et aucune autre géométrie admissible.

## 4. Attaque de toutes les transpositions

Les 28 listes Smol fournissent 56 448 échanges de deux lignes, avec recouvrement entre listes. Les autres paires gardant leurs lignes, il suffit de tester les parallélogrammes qui touchent au moins une des deux positions modifiées. [Code](echanger.py) · [Décompte par nombre de signes modifiés](echanges.csv) · [Détail](echanger.csv).

Sur SGD, le seuil angulaire seul élimine les 28 224 échanges. Sur AdamW, quinze le passent et quatre seulement satisfont aussi la condition nécessaire sur les quatre marges. La [régression complète](reajuster.py) et son [contrôle rationnel](controle.py) montrent que les quatre sont réellement réalisables. Dans ce tableau, les lignes sont numérotées à partir de zéro suivant [l’ordre de C216](../certitude/table.csv). Les identifiants de politiques sont les entiers dont les sept bits indiquent l’accord de la lettre renforcée avec le vote de chaque texte d’apprentissage.

| Face AdamW | Lignes | Politiques | Distances fausses | Rapport des rayons | Pire cosinus avant puis après |
|---|---|---|---:|---:|---|
| 2 | 25 et 40 | 52 et 73 | 84 | 1 | −0,44560 puis −0,44560 |
| 4 | 2 et 54 | 73 et 50 | 84 | 1 | −0,38050 puis −0,38050 |
| 11 | 19 et 45 | 109 et 54 | 124 | 0,996151 | −0,48063 puis −0,37255 |
| 11 | 31 et 51 | 114 et 101 | 76 | 1 | −0,48063 puis −0,44896 |

Les deux premières égalités d’angle et les trois égalités de rayon sont exactes. Sur la troisième ligne, le rayon passe de 1 860 581 / 3 145 728 à 1 853 419 / 3 145 728. [Témoins](libres.csv) · [Fractions](controle.csv) · [Comparaison](collisions.csv).

Il s’agit de quatre contre-exemples sur trois listes, sans recherche exhaustive de toutes les dispositions AdamW. Les onze autres listes ne sont pas déclarées uniques. L’expérience établit une ambiguïté des critères de lecture. Elle ne montre pas que l’entraînement sous les étiquettes échangées aurait produit les mêmes poids. [Suite sur les critères de simplicité](Spectre.md).
