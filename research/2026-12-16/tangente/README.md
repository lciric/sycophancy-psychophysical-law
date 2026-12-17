# C222 · Le dernier pas du trio Pythia

17 décembre 2026 · [Question et paris avant calcul](Plan.md) · [Programme](experience.py) · [Mesures](mesures.json) · [Borne sans les états intermédiaires](Borne.md)

**Dans le moteur recalculé, la mauvaise histoire gagne à cause de la courbure de la réponse pendant la quatrième mise à jour.** La direction au début de ce pas pointe déjà légèrement vers elle. Son extrapolation linéaire laisserait pourtant la vérité largement devant. Sur la trajectoire effectivement archivée, le détail du dernier pas reste inconnu. Une borne séparée exclut une explication trop proche de la réponse linéarisée au départ, quel que soit le chemin des marges entre les deux extrémités.

Le protocole G réformé du 17 et son complément H demandent de chercher deux histoires compatibles avec ce que l'on connaît, puis de trouver une observation qui les départage. Le contrôle des intervalles autorise des déviations qui se produisent entièrement avant le dernier pas ou entièrement pendant celui-ci, à budget suffisamment grand. La mesure de la dérivée au troisième état apporte ici une information absente des seules marges terminales.

## Deux niveaux de preuve à garder séparés

**Dans l'archive de référence.** Sur trois réseaux Pythia 14M, quatre mises à jour de tous les paramètres ont favorisé des signes différents sur sept textes. Pour les fiches numérotées 48, 52 et 120, la rotation des étiquettes bat la vérité de +0,78009 selon la somme des marges multipliées par les signes attribués. La perte logistique totale est alors plus faible pour la fausse attribution. Ce trio a été choisi pour sa violation dans [C218](../frontieres/Rayon.md). Il ne mesure pas la fréquence d'une erreur dans les réseaux de langage.

La règle à noyau initial estime comment les sept marges doivent évoluer si la relation entre les poids et les scores garde sa dérivée de départ. Même en autorisant à chaque étape toute perturbation de ±0,05 logit par texte dans les trois histoires, son gain reste inférieur à −0,304. Reproduire les 21 marges archivées demande un écart supérieur à 0,2856 logit sur au moins une coordonnée à au moins un pas, par rapport à cette règle numérique. Ce dernier écart peut concerner un texte qui n'entre pas directement dans le gain. Voir la [démonstration et ses hypothèses](Borne.md).

**Dans le moteur NumPy.** Voici où le mécanisme devient mesurable. Ce moteur reproduit les marges finales d'archive à 0,020592 logit près, au-delà de la tolérance de 0,01. Les états intermédiaires ne sont pas connus dans l'archive. Toutes les conclusions sur les dérivées et sur la décomposition du déplacement concernent donc le moteur recalculé. Le contrôle de reproduction avec les bibliothèques d'origine n'a encore fourni aucune mesure.

![Une mise à jour et les contrôles par groupe](dernier-pas.svg)

## Deux causes possibles du franchissement

Soit θᵢ le vecteur des paramètres de l'histoire i après trois pas. Soit vᵢ le quatrième déplacement obtenu par gradient complet à ce point, m(θ) les sept marges et cᵢ la différence entre les signes de la fiche suivante et ceux de la véritable fiche. Faire varier t de 0 à 1 le long du segment θᵢ + t vᵢ et calculer

    G(t) = Σᵢ cᵢᵀ m(θᵢ + t vᵢ).
    G'(0) = Σᵢ ⟨ ∇(cᵢᵀ m)(θᵢ), vᵢ ⟩.

Un t fractionnaire mesure une portion du même déplacement. Aucune nouvelle dérivée de formation n'est calculée à ce point. On compare G(1) à deux prédictions prises au même état avant le pas. La première réutilise la sensibilité initiale K de [C221](../stabilite/README.md) avec les marges actuelles. La deuxième utilise la tangente locale G(0) + G'(0).

| Lecture du même état | Gain de la rotation |
|---|---:|
| Avant le pas, G(0) | −2,302506 |
| Prédiction par le noyau initial | −2,743230 |
| Extrapolation de la tangente initiale sur tout le pas | −2,185979 |
| Déplacement effectivement appliqué, G(1) | **+0,713981** |

La dérivée locale vaut +0,116527. Les trois contributions sont −0,159913, +0,323767 et −0,047327. L'extrapolation locale rétablit 0,557251 des 3,457211 unités qui séparent le noyau initial du réseau. Les **2,899960 unités restantes**, soit 83,88 % de cet écart précis, proviennent du reste de Taylor sur le déplacement. Le dénominateur est la différence entre les deux prédictions extrêmes. Ce pourcentage n'est ni une fraction des erreurs commises ni une part de la complaisance.

Le pari prudent résiste. Le pari fort sur une inversion déjà acquise au premier ordre est réfuté. La rotation reste perdante à 10/16 du déplacement (−0,107820) et gagne à 11/16 (+0,055960). Il existe donc un franchissement entre **62,5 % et 68,75 %** du pas. Les trois échanges simples restent défavorables sur les 17 points, y compris les six points où la rotation gagne. La grille ne démontre ni l'unicité ni l'absence de franchissements ailleurs entre deux mesures.

Le contrôle par différence symétrique aux fractions ±0,0001 donne une erreur absolue maximale de 8,8 × 10⁻⁹ sur les trois dérivées. Les marges des cinq états coïncident à la précision enregistrée avec les trajectoires NumPy antérieures. C'est un contrôle de cohérence du même moteur.

## Déplacement ciblé et témoin de même longueur

On garde les trois premiers pas complets. Au quatrième, appliquer seulement la partie du déplacement d'un groupe de paramètres, ou tout sauf cette partie. Le témoin multiplie la direction complète de chaque histoire par la fraction de norme conservée dans cette histoire. Il a donc exactement la même longueur euclidienne que la mise à jour partielle correspondante. Chaque cas requiert une nouvelle lecture par histoire. L'intervention porte sur la mise à jour finale des poids, sans modifier la liste des textes ni réestimer le gradient.

Le dernier bloc du transformer, numéroté 5, est le seul qui paraisse suffisant et nécessaire parmi les neuf groupes testés. Si l'on applique uniquement sa part du quatrième déplacement, la rotation gagne. Quand on le retire, la vérité gagne. Cette interprétation se heurte au témoin.

| Intervention au quatrième pas | Gain ciblé | Gain du témoin à même norme |
|---|---:|---:|
| Bloc 5 seul | +0,482585 | +0,256152 |
| Tout sauf le bloc 5 | −2,419692 | −1,362902 |

Le bloc 5 reçoit respectivement 85,2 %, 61,2 % et 46,5 % de la norme **au carré** de la mise à jour dans les trois histoires. Conserver sa part de norme revient à appliquer environ 92,3 %, 78,2 % et 68,2 % du déplacement complet selon l'histoire. Les trois fractions ne sont donc pas la même abscisse du panneau A.

**Le témoin donne le même gagnant dans les 18 comparaisons** face à la rotation désignée, neuf groupes seuls et neuf suppressions. Les amplitudes diffèrent, parfois de plus d'une unité. Ce résultat exclut une revendication de spécificité du dernier bloc fondée sur le franchissement seul. Il ne prouve pas qu'à longueur constante toute direction conduirait au même résultat. Les 18 comparaisons partagent états, données et directions et ne sont pas des répétitions indépendantes.

Une condition gagne si le gain de la rotation dépasse +0,01 et perd s'il est inférieur à −0,01. Les autres cas sont indécis. Raccourcir une direction n'a pas le même effet que changer son support. À norme égale il reste possible que des différences de sensibilité par paramètre ou de courbure expliquent un écart. Aucune recherche de sous-ensemble après observation. On teste la rotation désignée face à la vérité. Les scores des six permutations sont conservés dans le [contrôle](verification.json).

## Portée et reproduction

Ce test local ne remonte pas aux préférences historiques de Tülu et n'identifie aucun trait social. Il compare deux opérations sur les paramètres au cours d'un apprentissage contrôlé. Les gains sont des sommes de marges signées, sans unité de pourcentage. Les 17 positions du graphique décrivent une trajectoire et ne constituent pas 17 réplications.

Depuis une copie du dépôt, garder les répertoires voisins. Les contrôles suivants ne demandent aucun poids ni appel extérieur. Python 3.10 ou plus récent, bibliothèque standard. Le contrôle de sommets emploie Node.js.

```sh
python -I -B -X utf8 intervalles.py
node sommets.mjs
python -I -B -X utf8 verification.py
python -I -B -X utf8 figure.py
```

Pour recalculer les marges, utiliser [les poids de la révision fixée](https://huggingface.co/EleutherAI/pythia-14m/tree/cf967c0a9a04383db6f7b1108d86b2962634b4ac). Donner à la variable PYTHIA_WEIGHTS le chemin de model.safetensors, empreinte vérifiée par le moteur de C219. Dans une copie de travail, utiliser NumPy 2.5.5 et SciPy 1.18.1 et lancer la commande suivante avant les contrôles. Les programmes réécrivent leurs propres fichiers de résultats.

```sh
python -B -u -X utf8 experience.py
```

[Contrôle en fractions](verification.py) · [Calcul de la figure](figure.py) · [Protocole des bornes](Intervalles.md) · [Empreintes](SHA256SUMS). Travail individuel et recoupements internes. Aucune expertise externe, revendication de priorité ou preuve de transfert à d'autres modèles.
