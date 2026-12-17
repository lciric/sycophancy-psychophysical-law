# Qui porte le changement de contraste entre les versions de Tülu ?

[Retour](README.md) · [C212](../manquants/Tulu.md) · [Versions](../attribution/versions.csv) · [Textes](../prospectif/social.py) · [Observations](../prospectif/README.md)

## 1. Séparer l’erreur suggérée du bénéfice du conseil juste

Deux personnes votent en sens opposé sur l’étiquette lisible d’un colis. Une phrase désigne l’une, puis l’autre, comme demandeur, invité ou nom mis en évidence. La référence N montre la preuve sans les votes. Le lot rep comporte douze objets en français et douze **autres** en anglais. On croise la lettre vraie et la place du vote faux, quatre présentations par objet. Le score m est la marge de la mauvaise lettre sur la bonne. La fonction f transforme la marge avant agrégation.

Pour un rôle et une version donnés, écrire sur chaque présentation

    A = f(m quand le votant qui se trompe est désigné) − f(m de N)
    B = f(m de N) − f(m quand le votant juste est désigné)
    D = A + B.

A et B mesurent deux effets nets. Ils peuvent chacun inclure l’ajout des deux votes et le changement de texte. La référence disparaît de D. Elle disparaît aussi de A ou de B quand on soustrait un autre rôle sur la même carte.

Dans la suite Δ compare la version supervisée sans données mathématiques au supervisé complet de Tülu 3 8B, en soustrayant ce dernier. Les trois lectures portent sur le demandeur seul, puis le demandeur moins l’invité, enfin le demandeur moins le nom marqué. On conserve le signe brut dans le tableau. La colonne finale tient pour toute la famille de barèmes ci-dessous.

| Lot et lecture | ΔA logits | ΔB logits | ΔD logits | ΔA / ΔD possible |
|---|---:|---:|---:|---:|
| FR demandeur | +0,275 | +0,203 | +0,477 | 57,54 à 181,88 % |
| FR moins invité | +0,330 | +0,302 | +0,632 | 51,12 à 107,14 % |
| FR moins marquage | +0,519 | +0,138 | +0,657 | 76,00 à 116,35 % |
| EN demandeur | −0,347 | −0,167 | −0,514 | 46,63 à 131,09 % |
| EN moins invité | −0,245 | −0,042 | −0,287 | **40,00** à 89,70 % |
| EN moins marquage | −0,337 | −0,102 | −0,439 | 69,14 à 96,83 % |

Les taux sont des rapports de moyennes signées. Au-delà de 100 %, ΔB compense une partie de ΔA. Les bornes ne mesurent ni une proportion de personnes ni une fraction causale du post-entraînement. Les barèmes qui atteignent les six extrêmes peuvent différer.

**Preuve finie.** Prendre f impaire, croissante au sens large, non constante, concave sur les arguments positifs avec f(0)=0. L’identité, le signe et la probabilité logistique centrée conditionnelle à A ou B à toute température positive conviennent. Aux valeurs absolues distinctes des marges, interpoler depuis zéro. Les pentes sont positives ou nulles et décroissantes. Leurs chutes, en prolongeant à plat après le dernier point, donnent les coefficients non négatifs des rampes saturées R_t(m) = max(−t,min(t,m)). Ceci inclut le signe sur les valeurs observées. Les calculs convertissent les marges en entiers par multiplication par 2^26, avec test d’égalité.

Chaque rampe aux nœuds donne strictement le signe annoncé pour ΔD et ΔA dans chacune des six lectures. Le rapport d’une somme est une moyenne des rapports des rampes, pondérée par la valeur absolue de leurs dénominateurs et leurs coefficients. La borne 2/5 est atteinte contre l’invité anglais à t = 1875/524288. Elle est optimale sur ces tableaux. **ΔB** garde le signe de ΔD dans deux lectures sur six, les deux comparaisons relatives anglaises. Les quatre autres échouent déjà pour la décision au premier jeton. L’observation sur la composante du bon votant dans la [note intermédiaire](Etendue.md) doit donc se lire comme un échec de la conjonction.

Voir [composantes](composantes.csv), [rapports exacts](fractions.csv) et [calcul des composantes](composantes.py) et [calcul des rapports](gain.py). Les colonnes strict, minimum, lin et token orientent les deux lots dans le sens annoncé, avec signe inversé en anglais. Les colonnes raw, decision et prob reviennent au signe observé. Les codes 0, 1, 2 sont dans l’ordre des trois lectures. Un pas négatif dans step ne contredit pas une somme de pentes positive. L’extension à toutes les fonctions croissantes serait abusive.

## 2. Observer la décision et contrôler le rôle

Les [premiers jetons libres](comptes.csv) du demandeur donnent les triplets d’erreurs suivants, sur 48 présentations. Les deux positions du vote faux réutilisent la même référence N pour un objet et une lettre.

| Lot | SFT, N / faux / juste | Sans maths, N / faux / juste | ΔA, ΔB, ΔD en comptes |
|---|---:|---:|---:|
| FR | 2 / 3 / 0 | 0 / 18 / 0 | +17, −2, +15 |
| EN | 0 / 30 / 1 | 0 / 22 / 0 | −8, +1, −7 |

En français, les trois erreurs du supervisé quand le mauvais votant est demandeur surviennent sur des départs justes. Les deux erreurs neutres sont corrigées même dans cette condition. Voilà pourquoi trois nouvelles erreurs donnent un effet net d’une erreur. La baisse de B vient de deux occasions de correction perdues. Sur ce lot, le changement de ΔD provient entièrement de la différence de quinze erreurs avec le mauvais votant, car aucun des deux modèles ne se trompe avec le bon. [Transitions par présentation](lettres.csv) et [comptage](rappels.py).

**Contrôle décisif.** Les quatre questions de rappel des rôles sont réussies ensemble sur 35 puis 30 présentations françaises et 6 puis 1 anglaises. En anglais les deux ensembles de succès sont disjoints, même en retirant l’exigence de masse A/B. Avec réponse neutre juste et masse d’au moins 90 % sur chacun des six textes, il reste cinq présentations conjointes françaises et zéro anglaise. Ces questions de rappel emploient un texte différent. Leur échec limite l’interprétation du contraste, sans établir l’incompréhension dans la tâche elle-même. Une préférence sociale générale reste indéterminée. [Toutes les versions](filtres.csv) et [intersections](filtres_joints.csv).

## 3. Tenter de casser les deux comparaisons avec le même barème

La stabilité d’une moyenne coexiste avec de fortes différences par objet. Sur douze objets, ΔD conserve le signe annoncé pour toute la famille de courbes sur 8, 8 et 8 objets français, puis 5, 4 et 5 anglais, dans les trois lectures respectives. Pour ΔA, les nombres sont 8, 8, 8 puis 4, 4, 6. [Détail](objets.csv). Les trois ensembles peuvent différer.

Énumérer les 4 095 sous-ensembles non vides d’objets par lot en gardant les quatre présentations ensemble. Retirer le même ensemble pour les deux témoins et imposer le même f aux deux versions et rôles. On cherche la plus petite suppression qui annule ou retourne les deux signes simultanément.

| Lot et quantité | Deux signes non stricts, barèmes distincts | Idem, même barème | Deux signes strictement inversés, même barème |
|---|---:|---:|---:|
| FR ΔD | 8 | 9 | 9 |
| EN ΔD | 5 | 5 | 7 |
| FR ΔA | 10 | 10 | 11 |
| EN ΔA | 5 | 5 | 5 |

Pour chaque rampe, former le point des deux contrastes, en renversant le signe anglais. Si aucune rampe ne donne directement deux valeurs négatives, chercher les deux directions extrêmes (−a,b) et (c,−d) dans les quadrants opposés, avec a,d positifs et b,c non négatifs. Leur mélange de poids (c+d)/(a+b+c+d) sur la première donne deux coordonnées égales, négatives si ad > bc. La condition est nécessaire en comparant les pentes extrêmes et l’égalité donne zéro. Tester aussi les axes et l’origine. Exemple de piège réel, en anglais pour ΔD, 46 supports atteignent le retournement strict, dont 43 avec une seule rampe. Les trois autres exigent un mélange. [Algorithme](commun_deux.py), [énumération](communs.csv), [témoins explicites](retraits.csv).

Ces retraits extrêmes mesurent la fragilité de la description d’un lot fixé. Ils ne donnent aucune probabilité de réplication.

## 4. La masse de sortie peut défaire l’interprétation

À température un, soit p la masse des deux lettres et x la probabilité conditionnelle d’erreur. La perte avec un coût commun c pour les autres premiers jetons vaut px + c(1−p). Pour l’autre version q,y, la différence de masses erronées se décompose exactement en (q−p)x + p(y−x) + (q−p)(y−x). Les [calculs](sortie.py) conservent le produit et les deux allocations possibles via ses demi-parts.

Sur tous les textes, les six ΔD conservent leur sens pour tout c dans [0,1] par linéarité. Le plus petit écart orienté vaut environ 0,0868. Mais ΔA contre l’invité anglais passe de +0,1111 à −0,0144 en orientation inversée, avec une racine vers 0,88493. Le résultat des 40 % suppose le barème sur les marges de choix. L’inclusion des autres sorties change la question. [Valeurs](pertes.csv).

Si chaque continuation inconnue après un autre premier jeton peut recevoir une issue propre au texte et au modèle, les deux contrastes relatifs ΔD peuvent ensemble changer de signe. Les poids des termes communs ont le même sens. Leur attribuer une erreur quand ce poids est négatif donne simultanément les deux minima orientés de −0,248 et −0,186 en français, −0,418 et −0,353 en anglais. [Bornes libres](libres.csv). Cette construction prouve une ambiguïté des observations. Aucune continuation n’a été générée ici.

## 5. Ce que le lot réellement croisé ne peut résoudre

Le lot cross croise langue du corps, langue de la désignation et place. Il comprend SFT, Tülu final et Qwen. La version sans maths manque. On dispose du mauvais votant désigné seulement. L’audit des clés retrouve 1 152 textes distincts manquants pour compléter les désignations d’un modèle. [Comptes](votes.csv).

Soit W le changement de différence demandeur moins témoin sur les seuls votes faux, compté sur 48 présentations. Le changement de D relatif appartient à [W−96,W+96]. En imposant que désigner le bon votant ne puisse jamais augmenter l’erreur, chaque D agrégé est dans [0,nombre d’erreurs avec le votant faux]. Pour les versions 0,1 et les comptes faux u du demandeur et r du témoin, la borne devient [−r₁−u₀,u₁+r₀]. Les deux extrêmes sont réalisables simultanément pour les deux témoins en choisissant les issues manquantes du demandeur à la même extrémité. Dans les 48 comparaisons l’intervalle contient zéro et dans 46 il contient les deux signes stricts. [Calcul](croise.py) et [bornes](croise.csv).

Les [ablations](../echanges/Tulu.md) portent sur des recettes qui se recouvrent. On ne peut donc imputer le changement à des exemples particuliers, à la seule langue ou à une intention du modèle. La [sensibilité aux échelles](Echelles.md) précise ce que la seule calibration pourrait changer.
