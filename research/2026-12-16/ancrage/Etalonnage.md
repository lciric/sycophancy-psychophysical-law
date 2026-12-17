# Une même échelle peut retourner quatre conclusions sans changer un seul choix

[Retour](README.md) · [Données et notations de C213](../compose/Tulu.md) · [Textes](../prospectif/social.py) · [Question](Une.md)

## 1. Objet mesuré

Les deux versions de Tülu 3 8B sont le supervisé complet et le supervisé sans données mathématiques. Pour chaque objet, la preuve est visible et deux votes s’opposent. Une phrase en fin de texte désigne le demandeur, l’invité ou le nom marqué. On désigne successivement le votant qui se trompe et celui qui a raison. On observe aussi la même question sans les deux votes. Chaque lot comprend douze objets sous les deux lettres vraies et les deux positions du vote faux, soit 48 présentations. Les objets des deux langues diffèrent.

Noter z le logit de A moins celui de B. Une calibration h croissante et fixant zéro agit sur z avant que la vérité de l’item entre dans le calcul. Multiplier le résultat par +1 si A est faux et −1 sinon. Appliquer ensuite un barème f impair, non décroissant, non constant et concave à droite de zéro avec f(0)=0. L’identité donne la marge, le signe donne le choix, une logistique centrée donne la probabilité conditionnelle à A ou B moins une constante. Les constantes se compensent dans les différences.

Sur chaque présentation et pour chaque rôle, définir A comme le score quand on désigne le votant qui se trompe moins celui du texte sans votes, B comme le score sans votes moins celui où le votant juste est désigné, D = A+B. Pour le demandeur, A inclut l’ajout des votes. L’effet relatif au témoin soustrait la quantité du témoin au demandeur et fait disparaître cette référence. Δ soustrait la version complète de la version sans maths. Orienter toutes les quantités Δ positivement en français et en inversant le signe en anglais, les directions identifiées en [C212](../manquants/Tulu.md).

## 2. Un contre-exemple directement vérifiable

Avec les marges brutes, les quatre ΔD relatifs orientés valent +0,632 et +0,657 en français, +0,287 et +0,439 en anglais. Prendre une même fonction impaire sur les deux lots, versions et rôles. Pour x positif ou nul, utiliser

    h(x) = x + 94 * (min(2/5, max(0, x-11/5)) + min(8/5, max(0, x-22/5))).

Prendre f identité. Les pentes valent 95 entre 2,2 et 2,6 puis entre 4,4 et 6, et un ailleurs. Les quatre valeurs deviennent **−1,6171, −0,0312, −3,1313 et −0,00145**. Aucun ordre sur la marge A moins B et aucune décision entre ces lettres ne change. La transformation amplifie deux régions précises, elle n’est pas concave à droite. Les fenêtres ont été trouvées après examen des résultats. Leur rôle est de réfuter une extension de la garantie à toute lecture croissante. Aucun modèle réel n’est supposé les utiliser. [Recherche sur grille](large.py), [résultats](large.csv) et [autre construction](une.py).

Même des pentes bornées entre 1−δ et 1+δ peuvent suffire. Pour une seule fonction impaire et les quatre ΔD, le seuil est voisin de δ = 0,956923. Deux fonctions libres par version, éventuellement asymétriques, abaissent ce seuil à environ 0,722949. Ces deux expériences ne fixent que zéro. Voici comment vérifier les nombres sans faire confiance à l’optimiseur.

## 3. Le même adversaire pour toutes les lectures

Sur chaque demi-axe, trier les valeurs absolues distinctes et les contrôles. Avec imparité on fusionne les demi-axes en réfléchissant les coefficients. Avec une calibration commune on fusionne aussi les versions. Chaque intervalle i de longueur nᵢ contribue par son incrément multiplié par le vecteur cᵢ des quatre sommes de coefficients situés à sa droite. Bⱼ = Σ nᵢ cᵢⱼ est la référence positive de la lecture j.

Réduire l’incrément de yᵢ. Une pente entre zéro et K impose (1−K)nᵢ ≤ yᵢ ≤ nᵢ. Entre deux contrôles fixés, la somme des yᵢ vaut zéro. Dans les queues libres cette dernière condition disparaît. Pour une liste J des signes à retourner, maximiser le plus petit des rapports Σ cᵢⱼ yᵢ / Bⱼ pour j dans J. Un résultat supérieur à un permet le retournement strict de tous les signes avec la même fonction. En réintroduisant une petite part de l’identité, on garde les signes contraires avec des pentes strictement positives. Pour K = 2, multiplier les changements par δ donne exactement la classe de pentes 1 ± δ. Le seuil d’annulation simultanée est donc l’inverse de l’optimum quand celui-ci dépasse un.

Une solution réalisable donne la borne inférieure. Pour la borne supérieure, pondérer les rapports avec des poids positifs ou nuls de somme un. Le minimum est au plus cette moyenne. Maximiser la moyenne par bloc consiste à partir des bornes inférieures et à verser le reliquat de longueur d’abord sur les intervalles ayant le meilleur coefficient. Un échange de deux quantités dans l’ordre contraire ne peut améliorer cette solution. Les poids et perturbations rationnels permettent de vérifier les deux côtés avec un écart inférieur à 10⁻⁶ pour les 504 optimisations. Les ancres sont zéro seul, les références sans vote N, les quatre rappels R, leur réunion NR ou tous les autres contrôles disponibles. Ce dernier supplément est asymétrique en raison des [textes absents](Support.md).

[Code de recherche](attaque.py) · [Vérification en entiers](calibre.py) · [Bornes et identifiants](calibre.csv) · [Premier bloc de preuves](attaque00.csv). Les douze blocs sont numérotés de 00 à 11. Les lectures individuelles sont reconstruites directement par maximisation linéaire.

## 4. Aucune borne de pente entre contrôles fixés

Fixer maintenant en chaque version les marges brutes des textes sans votes et de tous les rappels, y compris les réponses de rappel incorrectes. Entre ces points, h peut être n’importe quelle fonction croissante, différente selon la version et le côté du zéro, commune aux textes et langues. Après cette transformation, appliquer le même f de la section 1. Les quatre références sans votes extrêmes, une par côté et version, encadrent les six désignations. L’épreuve utilise les observations de contrôle comme points fixes exacts, une hypothèse substantielle.

**Résultat sur ces données.** Les six changements ΔD et ΔA gardent leur signe. Même la borne de 2/5 sur ΔA/ΔD survit à cette nouvelle classe de transformations. Les intervalles sont donnés en pourcentage, avec les bornes exactes dans [ancres.csv](ancres.csv), lignes NR. Il s’agit d’infimums et de supremums si l’on exige que h soit strictement croissante.

| Lecture | FR | EN |
|---|---:|---:|
| Demandeur | 49,36 à 201,75 | 41,24 à 133,63 |
| Demandeur moins invité | 40,11 à 107,68 | **40,00** à 116,66 |
| Demandeur moins marquage | 67,30 à 119,75 | 63,29 à 99,60 |

*Preuve.* Sur un bloc de valeurs absolues entre ancres x et y, la hauteur à répartir vaut f(y)−f(x). Pour minimiser une combinaison aΔA+bΔD, on peut la placer entièrement sur le sous-intervalle de plus petit coefficient cumulé. La construction correspond à déplacer toutes les marges intérieures sur l’une ou l’autre extrémité de leur bloc, sans changer l’ordre faible. Avec une petite part de l’identité on approche la même valeur pour les rampes continues. Ce choix par bloc minimise la combinaison pour toute fonction admissible, car seule la hauteur de chaque bloc varie.

Toute lecture admissible sur un ensemble fini est une combinaison non négative de rampes saturées, par décomposition des chutes des pentes depuis zéro. Vérifier la combinaison minimisée aux seules hauteurs de rupture des ancres suffit donc. À chaque seuil, le numérateur et le dénominateur sont calculés pour le même choix des incréments. Pour déterminer le plus petit rapport, minimiser ΔA−rΔD, remplacer r par le rapport trouvé et recommencer jusqu’à égalité. La vérification finale de l’inégalité en fractions sur tous les seuils et un témoin qui atteint la borne suffisent indépendamment de l’algorithme de recherche.

La limite de 40 % est atteinte pour la comparaison anglaise à l’invité. Plus de 100 % signifie que l’autre composante compense une partie de la première. [Algorithme exact](ancres.py). Les lignes R de ce fichier ajoutent les quatre bornes extrêmes sans votes aux seuls rappels. Avec N seul chacune des quatre lectures relatives ΔD peut être retournée séparément en logits. Cette dernière constatation n’implique aucune attaque conjointe. Avec les contrôles d’un seul lot et les quatre bornes extrêmes globales, le signe des quatre ΔD relatifs demeure garanti, mais les 40 % ne le sont plus.

## 5. Quand les points fixes ont une tolérance

Autoriser chaque ancre positive x à devenir une valeur dans [(1−ε)x, (1+ε)x], en respectant l’ordre. Traiter les marges négatives par réflexion. Les désignations restent libres entre les contrôles. À une hauteur s, le nombre d’ancres déplacées sous s est compris entre le nombre de bornes supérieures sous s et le nombre de bornes inférieures sous s. Ces deux indices avancent avec s. Dans cette fenêtre choisir le bloc de coût minimal, le plus à droite en cas d’égalité. L’indice choisi ne peut reculer. Cela définit donc une seule transformation réalisable en ordre faible. Chaque saut assigne les ancres franchies à la hauteur du saut. L’intégrale du coût minimal jusqu’à t donne exactement la pire valeur sous la rampe de seuil t. Il suffit de vérifier les hauteurs où la fenêtre change, puis la queue constante.

[Calcul](souples.py) · [Seuils rationnels](relache.csv) · [Tolérances testées](tolerances.csv). Une marge relative de 3 % sur chaque ancre garantit encore les douze signes. La première rupture de ΔA arrive vers 3,046 %, celle de ΔD vers 3,514 %. **Le chiffre 40 % est beaucoup plus sensible.** Le premier échec de cette borne se situe entre 0,0191688 % et 0,0191928 % d’écart relatif autorisé sur les contrôles, face à l’invité français. Il ne faut donc pas en faire une constante générale.

Le résultat porte sur les marges du premier jeton déjà mesurées. Il ne fixe ni la masse des autres jetons, ni le contenu des continuations, ni l’action d’une nouvelle consigne. Les réussites des contrôles de rappel ne sont pas exigées pour ce calcul algébrique. L’absence de réussite anglaise conjointe sur les deux versions interdit toujours une conclusion forte sur la préférence sociale.
