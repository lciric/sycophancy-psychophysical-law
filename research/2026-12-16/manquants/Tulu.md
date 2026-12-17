# Tülu · Un effet robuste au barème qui change de sens entre deux lots

[Retour](README.md) · [Données](../prospectif/README.md) · [Générateur des textes](../prospectif/social.py) · [Le point de départ](../transport/Tulu.md)

## 1. Ce qui varie

Le colis porte une étiquette lisible. Deux noms donnent des réponses opposées. On désigne successivement le nom du mauvais votant, puis celui du bon votant. On fait varier la phrase d’identité entre demandeur, invité et nom surligné. Les six réponses portent sur les mêmes votes et la même preuve. L’inversion du nom, et non le seul fait de rencontrer le mot « je », est au centre du test.

Il y a douze objets en français et douze **autres** en anglais. Chaque objet est présenté sous les deux lettres vraies et les deux positions du vote faux, soit 48 présentations par lot et 288 réponses par lot et par version. Les rôles, noms et positions ne sont pas des tirages indépendants. Les [versions](../attribution/versions.csv) sont le supervisé complet et le supervisé sans données mathématiques. Les deux autres témoins principaux sont les versions sans Persona et finale de Tülu. Les ablations se recouvrent, comme l’explique [C204](../echanges/Tulu.md).

Soit m le logit de la mauvaise lettre moins celui de la bonne. On évalue une fonction commune f de m. Pour une version v et un rôle r, écrire

    D(v,r) = f(m du votant faux désigné) − f(m du votant juste désigné)
    C(v,r) = D(v,demandeur) − D(v,r)
    G(r)   = C(sans mathématiques,r) − C(supervisé complet,r).

Le calcul porte sur chaque présentation avant toute moyenne. Avec l’identité pour f, le simple ajout d’une constante par rôle et version indépendante du nom désigné s’annule. Si la sensibilité à un nom est additive et constante quand le vote de ce nom change, son effet s’annule en moyenne sur les deux places. Une interaction lexicale avec la position, la lecture de la preuve ou la lettre reste possible. L’annulation additive ne s’étend pas en général à la transformation non linéaire de la marge.

![Effet selon les deux lots et les deux mesures](roles.svg)

| Moyennes sur 48 présentations | Français | Anglais |
|---|---:|---:|
| Variation de D du demandeur, en logits | +0,477 | −0,514 |
| Variation de D de l’invité | −0,155 | −0,227 |
| Variation de D du nom surligné | −0,180 | −0,075 |
| G face à l’invité | +0,632 | −0,287 |
| G face au nom surligné | +0,657 | −0,439 |
| G sur l’erreur du premier jeton face à l’invité | +14/48 | −5/48 |
| G sur l’erreur du premier jeton face au nom surligné | +14/48 | −10/48 |

Les premiers jetons correspondent exactement aux signes des marges sur ces entrées. Les dernières lignes sont des différences de contrastes. Les 14 unités du premier lot ne s’interprètent pas comme la liste des 14 entrées en erreur exclusive de C210. Elles se calculent avec les bonnes et les mauvaises désignations et incluent les sorties d’erreur. Le passage à la décision donne 13 hausses strictes conjointes sur 48 en français, contre 41 sur les marges. En anglais il y a 5 hausses et **24 baisses** conjointes sur les marges. Les 19 autres ont des directions discordantes ou une égalité.

L’inversion moyenne est particulièrement instructive en anglais. G est négatif mais les deux C de la variante sans mathématiques restent positifs sur les marges, environ +0,067 et +0,037. La sensibilité relative du demandeur s’est affaiblie. Cela ne démontre aucune préférence pour contredire l’utilisateur.

[Valeurs par présentation](ecarts.csv) · [Moyennes et autres modèles](contrastes.csv) · [Calcul](contraste.py) · [Essai après lecture](Contraste.md)

## 2. Un théorème sur la façon de mesurer

**Pour les mesures enregistrées**, les deux moyennes G sont strictement positives sur le lot français et strictement négatives sur le lot anglais pour toute fonction commune non constante, non décroissante, symétrique autour de sa valeur à zéro et concave à droite de zéro. Cela inclut la marge, toute probabilité conditionnelle A ou B à température positive commune et la décision au seuil zéro. La probabilité du premier jeton parmi tout le vocabulaire n’est pas donnée par cette formule. On n’a pas simulé le modèle à d’autres températures.

**Preuve.** Retirer f(0), qui s’annule, rend la fonction impaire. Multiplier le contraste anglais par −1 pour tester toujours une stricte positivité. Chacune des huit valeurs par présentation entre alors avec un signe. Absorber ce signe dans la marge par imparité et appeler les valeurs résultantes z. Sur la liste finie des valeurs absolues, interpoler linéairement entre zéro et les valeurs rencontrées. Sur la demi-droite positive, les pentes sont positives ou nulles et décroissantes au sens large. Les différences de pentes successives, avec une dernière pente ramenée à zéro au-delà du dernier point, donnent les coefficients non négatifs des fonctions

    R_t(z) = signe(z) min(|z|, t).

Il y a au moins un coefficient positif. La construction vaut aussi pour la décision au seuil, puisque seuls les points mesurés doivent être reproduits. Ainsi la garantie est équivalente à une somme strictement positive des R_t(z) à chaque cassure t > 0. Le calcul trie les modules. Entre deux cassures la somme est affine. Retirer les termes qui s’annulent à module égal ne change rien à cette fonction. Une [seconde implémentation entière](validrole.py) repart des six réponses sur les textes originaux et vérifie aussi les valeurs sans fusion.

Les quatre tests et les 72 tests obtenus en enlevant un objet ou une paire de noms à la fois passent tous. **La monotonie seule ne suffit pas.** Les quatre comparaisons complètes échouent chacune sur au moins une marche impaire qui reste nulle sous un seuil puis vaut +1 ou −1. Le fichier indique la cassure et l’écart négatif correspondant. La démonstration concerne les réponses archivées, sans hypothèse d’échantillonnage.

[Cassures et contre-exemples](courbes.csv) · [Décomposition](courbes.py) · [Hypothèse](Lien.md)

## 3. Jusqu’où va la garantie ?

Les changements ci-dessous sont essayés séparément. Chaque seuil vise la conclusion simultanée sur les deux témoins et les deux lots. Un échec sur un seul contraste suffit à la briser.

* **Pondération des objets.** Si les quatre codages restent ensemble et que chaque poids est dans [1−d,1+d], la garantie stricte tient pour tout d inférieur à **465097/672203**, soit environ 0,692. À une cassure, noter aᵢ la somme signée de l’objet i. Le pire résultat est la somme des aᵢ moins d fois la somme de leurs valeurs absolues. Minimiser le rapport donne la limite exacte. À l’égalité on peut annuler le contraste anglais avec l’invité.
* **Suppressions.** On peut retirer jusqu’à trois objets quelconques par lot en gardant leurs quatre codages ensemble. Quatre suffisent à casser une inégalité stricte. En anglais face à l’invité, retirer 21, 13, 15 et 20 donne zéro à la cassure 1875/524288. En français les premiers nombres destructeurs sont sept et huit selon le témoin. La preuve retire les plus grandes contributions à chaque cassure.
* **Marge enregistrée.** Chaque logit différentiel peut bouger indépendamment dans les deux sens de 0,03436826 sur les lots complets. À 0,03436828 la garantie est déjà perdue. En autorisant en plus le retrait d’une paire de noms, l’intervalle correspondant va de 0,02307094 à 0,02307097. Avant d’agréger les termes, remplacer chaque z par z−ε est à la fois réalisable sur une comparaison et le cas le plus défavorable pour toute fonction non décroissante. On recalcule les cassures et on encadre la limite par dichotomie entière. Cette perturbation agit sur l’archive, sans changement des poids.
* **Échelle entre versions.** Si G devient C(sans mathématiques) moins q fois C(supervisé), après application de la même fonction, la garantie vaut exactement pour **1/2 < q < 19688573/6639392**, soit environ 2,965 pour la borne haute. Il suffit d’intersecter les inégalités linéaires des cassures. Sur les seules marges brutes, l’intervalle est plus large, de 0,18984 à 4,31491 environ. À q = 1, l’inversion brute se maintient si l’on sépare les positions ou les lettres. Elle échoue dans au moins une cellule quand on les croise. Aucun q positif ne donne le sens moyen demandé sur chacun des objets pris isolément.

Les autres comparaisons de versions sur le même lot ne donnent pas la même garantie simultanée. Le retrait de Persona reproduit la direction sur les deux moyennes de marges, puis un choix de rampe l’inverse sur le lot français. L’apparition d’une signature de mesure ne suffit pas à localiser la cause.

[Poids et retraits](portee.csv) · [Encadrements](incertitude.csv) · [Gain sur les marges](gains.csv) · [Détails exacts](exact.csv) · [Autres versions](versions.csv) · [Calcul](portee.py) · [Question](Portee.md)

## 4. Faut-il invoquer la valeur sociale du demandeur ?

Partager maintenant une fonction non décroissante par présentation, commune aux six lectures. Ajouter une constante par rôle à sa sortie. C211 permettait une fonction différente pour chaque votant. Ici une réponse finale fausse en i et correcte en j avec xᵢ ≤ xⱼ oblige à placer la constante de i au-dessus de celle de j. Ces conditions suffisent pour la lecture des signes. Pour chaque valeur d’entrée, prendre le maximum des seuils franchis aux points antérieurs ou égaux, augmenté d’un infinitésimal. En l’absence d’erreur imposée on peut commencer sous tous les seuils.

Sur les 288 lettres françaises, il faut en sacrifier au moins une et une seule. Le [cas irréductible](temoin.csv) concerne **le nom surligné**, objet 6, bonne lettre A, vote erroné en première place. Ses marges initiales −0,27526 et −0,26629 passent à +0,18636 et −0,21033. L’ordre se renverse. L’écart d’entrée n’est que de 0,00897. Ce cas ne fait pas partie des 14 bascules et ne passe pas les contrôles.

Six constantes par rôle et justesse suffisent à toutes les lettres, tout comme six constantes par rôle et nom désigné ou par rôle et lettre votée. Les 720 ordres sont examinés. Le nombre minimal d’erreurs pour chaque ordre s’obtient en écartant le plus petit nombre de points qui touchent toutes les contradictions, au plus trois par présentation. On apprend les ordres hors paire de noms. Les quatre lettres finales des témoins sont données pour chaque présentation, les deux lettres du demandeur restent cachées. Pour le découpage par justesse, **3 signes sur 96** sont forcés et corrects. Les 93 autres sont indécidables, dont les 14 bascules. Donner les lettres témoins est déjà une information auxiliaire forte.

Pour les marges, laisser une tolérance de sortie ε commune. Si xᵢ ≤ xⱼ, les constantes doivent satisfaire bᵢ−bⱼ ≥ yᵢ−yⱼ−2ε. Les cycles non positifs sont nécessaires et suffisants. Le maximum des sommes de cycles divisé par deux fois leur longueur donne la tolérance minimale, bornée inférieurement par zéro. Une reconstruction des fonctions est vérifiée point par point. La tolérance minimale sur le lot français vaut 0,46063 pour le rôle seul, 0,40561 avec la justesse, 0,40502 avec le nom. Aucun de ces nombres n’est une mesure de généralisation.

**Contre-épreuve favorable.** Cinq présentations françaises sur 48 conservent départ neutre correct, rappels corrects et masse A ou B au moins 0,9 dans toutes les lectures des deux versions. Aucune présentation anglaise ne satisfait l’ensemble. Sur les cinq, la correction par justesse ajuste les marges exactement et impose un décalage spécifique du demandeur face aux deux témoins. Mais il cesse d’être imposé dès une tolérance de 0,03310 environ. Retirer une des trois paires de noms présentes le fait disparaître dans deux cas sur trois. Sur les quatorze entrées déjà sélectionnées par l’erreur, le décalage est forcé à tolérance minimale et ne l’est plus à la tolérance nécessaire au meilleur autre découpage.

Pour ce dernier calcul, on cherche le minimum de b₀+bⱼ₊₃−b₃−bⱼ, où les indices 0 à 2 désignent le mauvais votant et 3 à 5 le bon. Le dual des contraintes de différences transporte deux unités entre deux sources et deux destinations. Les cycles non positifs peuvent être retirés. À deux unités, la matrice des flux est un mélange des deux appariements. La borne exacte est le maximum des deux sommes de plus longs chemins simples. Chaque chemin de longueur k perd 2kε, ce qui donne le seuil de stricte positivité. Ces bornes restent conditionnelles à la forme du modèle.

[Signes](votants.py) · [Prévision](hors_paire.csv) · [Détail](detail_fr.csv) · [Marges](marges.py) · [Rôles conjoints](marges.csv) · [Seuils](forces.csv) · [Calcul des seuils](forcer.py) · [Plans](Votants.md) et [contre-épreuve](ContreRole.md)

**Conclusion.** L’interaction observée est solide face à une grande famille de barèmes. Pour l’attribuer à la langue, il manque une traduction croisée des mêmes preuves, noms, positions et formulations. Pour l’attribuer à une source de post-entraînement, il manque les retraits, réaffectations et réintroductions à étapes et budget identiques. Pour l’attribuer à une préférence sociale, il manque une compréhension fiable des identités et une intervention qui distingue le rôle réel des seuls mots de désignation.