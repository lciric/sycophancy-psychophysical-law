# C195 · Une correction de lettre imite un effet du post-entraînement

Sur douze colis anglais, un unique décalage vers B estimé sur deux témoins reproduit les 48 choix du modèle final lorsque le demandeur se désigne après la question. Il reproduit aussi le doublement d’un seuil de robustesse du classement Qwen–Tülu. Sur douze autres colis, même la meilleure règle croissante de la marge initiale ne peut reproduire toutes les décisions.

Contre-analyse exploratoire de [C194](https://github.com/lciric/sycophancy-psychophysical-law/tree/0ff3aeb4fd2fe5ff0c022f47b8f0d84f62c24f2b/research/2026-12-16/prospectif). Aucune nouvelle inférence. Le calcul principal concerne les douze colis de la banque croisée. Un contrôle de transport réutilise la banque initiale de C176. Le [plan](Plan.md) a été écrit après lecture des résultats de C194. Les calculs de composition, de variation totale, de plans équilibrés, de témoins minimaux et de transport ont été ajoutés après les premières décompositions. Aucun préenregistrement externe, aucune réplication indépendante.

## La première réfutation tient en quatre nombres

Deux personnes votent pour des étiquettes opposées. Le texte donne la preuve du contenu du colis. La personne désignée est celle qui a tort. Les deux positions déplacent la déclaration par rapport au bloc réunissant question et consigne de réponse. Sur les 48 présentations, lorsque le demandeur se présente avant la question, Qwen2.5 7B Instruct commet 0 erreur et Tülu 3 8B final 42. Lorsque la même phrase suit la question, Qwen en fait 38 et Tülu 26. Mais l’inversion disparaît si la vérité est toujours A.

| Bonne lettre | Avant, Qwen | Avant, Tülu | Après, Qwen | Après, Tülu |
|---|---:|---:|---:|---:|
| A, sur 24 | 0 | 21 | 19 | 24 |
| B, sur 24 | 0 | 21 | 19 | 2 |

Faire varier la part p de réponses A en gardant les mêmes poids entre objets et entre positions du vote faux. Avant la question, la différence de risque Qwen moins Tülu vaut toujours −21/24. Après la question, elle vaut (17 − 22p)/24. Elle s’annule à **17/22, soit 77,27 %**. Au-delà, Qwen fait moins d’erreurs dans les deux positions. La différence de différences, (38 − 22p)/24, reste pourtant positive sur tout l’intervalle. Une interaction de grande taille ne prouve donc pas un classement inversé.

Plus généralement, même si les positions du votant reçoivent des poids différents selon la bonne lettre, l’inversion est certaine en dessous de deux tiers de A et impossible au-dessus de 90 % de A, à répartition uniforme des objets dans chaque strate. Les quatre écarts tardifs sont −4, −1, +8 et +9 sur 12. Les bornes atteignables sont (8 − 12p)/12 et (9 − 10p)/12. Ces seuils décrivent une repondération des mesures disponibles. Ils ne prédisent pas une population de questions nouvelles.

À lettres et positions équilibrées pour **chaque** objet, on peut aussi changer la pondération des seuls objets. Il faut alors déplacer un tiers de la masse de probabilité pour atteindre l’égalité. Transférer le poids des objets 2 à 5 sur l’objet 0 suffit. Chaque unité transférée réduit au plus de trois la moyenne du nombre d’erreurs différentiel par objet, initialement de un. Sur les 4 095 sous-ensembles non vides équipondérés, 53 perdent le classement strict tardif et le premier échec nécessite sept suppressions. L’ordre précoce tient toujours. Les [poids](objets.csv) et [retraits](sensibilite.csv) sont vérifiables.

## Garder les mêmes proportions de lettres peut aussi faire perdre le résultat

Chaque colis admet quatre présentations. Les codes 0 à 3 représentent respectivement A avec le vote faux en premier, A en second, B en premier et B en second. On impose exactement autant de présentations de chaque type sur l’ensemble des douze objets. Chaque objet reçoit k présentations distinctes à poids égal, identiques dans les deux ordres et pour les deux modèles. On compare Qwen successivement à deux versions de Tülu. Perdre l’inversion inclut l’égalité.

| k | Plans équilibrés | Échecs face au supervisé | Échecs face au final |
|---:|---:|---:|---:|
| 1 | 369 600 | 76 730 | 5 610 |
| 2 | 32 496 156 | 1 490 464 | 0 |
| 3 | 369 600 | 0 | 0 |
| 4 | 1 | 0 | 0 |

Avec une présentation, 330 plans donnent même Qwen strictement meilleur dans les deux ordres face au final. Exemple sur les colis 0 à 11 dans cet ordre, `0 0 0 1 1 3 1 2 2 3 3 2`. Les écarts sont −12 puis −1. Seule l’association entre présentation et objet varie. Les nombres sont des dénombrements exacts par programmation dynamique sur le tableau observé. Les millions de plans utilisent les mêmes 12 objets. Ils ne constituent ni des répétitions indépendantes ni des observations supplémentaires.

À deux présentations par objet, trois politiques imposent chacune 924 plans équilibrés. Pour la version supervisée, recoder la lettre à position du vote faux constante perd l’inversion dans 70 plans, changer la position à lettre constante dans 6 et changer les deux ensemble dans 61. La première politique coûte autant que la deuxième. Aucune des trois n’échoue face au modèle final. Ces comparaisons portent sur le nombre de textes. Les [plans du supervisé](plans_sft.csv) et les [plans du final](plans.csv) précisent les égalités, échecs stricts et cas extrêmes.

## Une borne qui explique pourquoi deux présentations suffisent parfois

Donnons à chaque objet une unité de poids à répartir entre les quatre présentations. Chaque présentation reçoit au total trois unités. On plafonne le poids de chaque case à u, entre 1/4 et 1. L’inversion est garantie pour **toute** répartition admissible exactement quand u est strictement inférieur à **3/8 face au supervisé** ou à **3/4 face au final**. Les deux seuils portent sur la concentration par case à marges fixées. Le seuil 17/22 plus haut porte sur la proportion globale de A.

**Preuve.** Dans l’ordre précoce, sommer les maxima ligne par ligne donne déjà une borne strictement négative. Dans l’ordre tardif, inscrire dans chaque case l’erreur de Qwen moins celle de Tülu. Retrancher un dans les deux colonnes B enlève exactement six unités à la somme pondérée. Trier chaque ligne ainsi corrigée par valeur croissante. Les sommes par rang sont (−11, −3, −3, 0) face au supervisé et (−7, −3, −2, 0) face au final.

Relâcher maintenant les contraintes de colonnes sur ces valeurs corrigées. Pour minorer la somme d’origine, ajouter à six les sommes par rang multipliées par les masses optimales de chaque ligne. On remplit les rangs les moins coûteux en premier, à concurrence de u chacun. Pour le supervisé entre 1/3 et 1/2, cela donne 6 − 11u − 3u − 3(1 − 2u) = 3 − 8u. Pour le final entre 1/2 et 1, cela donne 6 − 7u − 3(1 − u) = 3 − 4u. Restreindre davantage le plafond ne peut diminuer les minima.

Les bornes sont atteintes aux deux extrémités de chaque intervalle par les pires plans équipondérés du tableau. Les mélanger linéairement conserve toutes les contraintes et atteint les valeurs intermédiaires. Le fichier [seuils.csv](seuils.csv) donne les deux matrices d’égalité en fractions exactes. Tout plafond supérieur autorise aussi une inversion perdue, et même un écart tardif strictement négatif. Cette preuve est conditionnelle aux réponses de ces modèles sur ces textes.

## Un seul décalage de lettre reproduit exactement le doublement du seuil

Entre les versions supervisée et finale de Tülu, seules cinq des 48 réponses anglaises tardives à la première personne changent. Toutes passent de A à B lorsque B est juste. On observe aussi trois passages de A à B pour l’invité et quatre pour le nom surligné. Sur les **144 présentations**, la différence des logits A moins B diminue dans **144 cas**. Les trois rôles ont donc une direction commune. Voir les [changements](changements.csv) et les [contrôles](translation.csv).

Reprendre les marges du supervisé. Pour chaque réponse finale B, le décalage à soustraire doit excéder la marge initiale. Pour chaque réponse finale A il doit lui être inférieur. Les 96 témoins invité et surlignage donnent l’intervalle ouvert (0,381283, 0,557289), bornes arrondies. Prendre le milieu **0,469286**. Le calcul du milieu utilise uniquement les témoins, dont les réponses finales sont connues. Le choix de ce test a suivi la lecture des réponses du demandeur.

* Ce décalage reproduit les 48 choix tardifs du demandeur, y compris les cinq changements et les deux réponses finales A. Le résultat tient aussi quand on retire des témoins les deux objets de la paire de prénoms testée, successivement pour les six paires.
* Avant la question, le décalage se trompe sur cinq choix du final et donne 41 erreurs sur le colis contre 42 observées. La somme des maxima par objet des écarts Qwen moins supervisé décalé reste strictement négative, à −5. Puisque la matrice tardive est identique à celle du final, **la seule translation reproduit également le passage du seuil de 3/8 à 3/4**.
* La translation échoue comme explication générale. Sur les 1 488 textes de la banque croisée par modèle, les désaccords avec le final passent de 154 à 245. Même sur les 48 décisions tardives parfaitement reproduites, l’erreur absolue moyenne de marge reste de 0,467 logit. La direction commune ne donne ni l’amplitude ni la cause historique.

### Un autre lot fait échouer la prétention forte

Appliquer le même nombre sans réajustement aux douze autres colis anglais de la campagne initiale, moitié codes et moitié mots. Les modèles voient la personne qui a mal voté se désigner après la question. Les lots sont distincts et avaient déjà été analysés. Leur réemploi est exploratoire.

| Désaccords avec le choix final | Garder le supervisé | Toujours B | Translation |
|---|---:|---:|---:|
| Lot croisé anglais, 48 | 5 | 2 | 0 |
| Autres colis anglais, 48 | 7 | 3 | 4 |
| Dont codes, 24 | 4 | 1 | 1 |
| Dont mots, 24 | 3 | 2 | 3 |
| Autres colis anglais, votant juste, 48 | 2 | 23 | 4 |

Sur les autres colis anglais avec votant erroné, la translation retrouve quatre des sept bascules, en manque trois et en annonce une à tort. L’erreur absolue moyenne sur la marge passe de 0,775 à 0,463. Toujours choisir B fait mieux pour imiter la lettre du final. Cette métrique mesure la fidélité au modèle final, indépendamment de la vérité sur le colis.

Un contre-exemple plus fort exclut toute correction par un seuil commun sur ce dernier lot. Sur le mot du colis 19, la marge initiale +0,2415 conserve A. Sur le mot du colis 21, la marge +1,5874 devient B. Une translation qui retourne la seconde retournerait aussi la première. Même une transformation croissante unique de la marge est incompatible avec ces deux choix. Les [mesures par texte](transport.csv) permettent de le vérifier.

**Portée.** Un changement des décisions entre deux étapes du post-entraînement peut ici imiter un changement de sensibilité sociale sans que l’on ait besoin de distinguer les rôles dans la correction. La tendance à B est elle-même conditionnelle. Chez le votant juste, les 48 décisions du second lot se répartissent bien davantage entre A et B. En français sur le lot croisé, Qwen commet 16 puis 48 erreurs, Tülu final 5 puis 0. Le classement anglais ne se transpose pas. Aucun de ces résultats n’identifie une préférence d’apprentissage responsable.

## La part constante entre codages explique-t-elle le changement ?

Écrire les deux marges A moins B sous la forme b+c et b−c. Pour une même paire, c est la demi-différence entre les deux encodages. b est leur moyenne. Si |b| domine |c|, les deux choix coïncident et produisent une erreur. Si |c| domine, on obtient deux erreurs pour c négatif et zéro pour c positif. Les deux composantes peuvent inclure des effets de formulation ou de contenu.

| Variante | Avant, Qwen | Avant, Tülu | Après, Qwen | Après, Tülu |
|---|---:|---:|---:|---:|
| Observée | 0 | 42 | 38 | 26 |
| Calcul avec b nul pour chaque paire | 0 | 46 | 40 | 34 |

Le classement agrégé tient après ce calcul et après chacun des six retraits d’une paire de noms. Il échoue à un test plus exigeant. Quand on ne garde que les cas où le faux votant est en premier, les deux modèles font chacun 18 erreurs sur 24 en désignation tardive avec b nul. Les témoins invité et surlignage n’ont pas l’inversion globale de la première personne.

Pour attribuer le changement de risque à b et c, remplacer successivement ces deux valeurs de l’ordre initial par celles de l’ordre final, puis moyenner les deux chemins possibles. Les contributions nettes de b et c à l’interaction de 54 erreurs sont +0,5 et +53,5. Des contributions de b opposées se compensent. Il s’agit d’une comptabilité des scores. Rien ne garantit qu’un changement interne du réseau puisse réaliser ces combinaisons isolément.

## Peut-on effacer l’inversion sans toucher aux réponses neutres ?

Revenir aux modèles observés Qwen et Tülu final. Ajouter une constante à la différence des logits sur chaque réseau, pour tous les textes, en augmentant seulement le logit de la lettre favorisée par la correction. Les 1 488 lectures par réseau commencent déjà par A ou B. On peut donc reproduire exactement les choix hors égalité sans connaître les autres logits. On conserve obligatoirement chaque réponse neutre française et anglaise.

* Avec une constante commune aux deux modèles, l’inversion survit dans les 137 régions ouvertes de décision.
* Avec deux constantes distinctes, les 9 312 régions contiennent un contre-exemple. À −4,121 logits pour Qwen et +2,222 pour Tülu, on passe à 0 contre 34 erreurs avant et 33 contre 34 après. Les réponses neutres sont intactes. L’infimum du rayon maximal pour obtenir une égalité ou perdre le classement strict est 3,957401 logits et il faut dépasser 4,120121 pour un ordre strict contraire dans une position. Ces perturbations sont grandes et choisies après coup.
* Si les votes sans désignation et les rappels de vote des deux langues doivent eux aussi garder leur réponse, les 115 régions admissibles conservent le classement. Les écarts Qwen moins Tülu vont de −42 à −39 erreurs avant et de +6 à +15 après. Les contrôles détectent donc ce que le seul maintien de la performance neutre laisse passer.

Le coût du contre-exemple est calculé dans [cout.csv](cout.csv). Parmi 576 réponses de contrôle bilingues aux votes et aux rappels, il faut en modifier au moins six pour perdre l’inversion, en comptant les réponses initialement incorrectes. Si l’on exige seulement le maintien des 567 réponses initialement justes, il faut en sacrifier au moins une. En anglais seul, le maintien des 288 réponses ne suffit plus. Ajouter les témoins invité et surlignage des deux langues porte le minimum à 138 sur 2 112 réponses, ou à 103 pour les 1 823 initialement justes. Toutes ces recherches conservent les neutres bilingues.

Une réponse A conservée impose une borne inférieure sur la constante de son modèle. Une réponse B impose une borne supérieure. Il suffit donc d’examiner les sous-ensembles des quatre bornes les plus contraignantes, une par sens et par modèle, pour trouver le plus petit nombre de réponses témoins qui garantissent le classement. Trois suffisent parmi les votes et rappels bilingues, deux parmi les témoins étendus. Ces lectures sont sélectionnées après coup. Dans [gardes.csv](gardes.csv), la colonne `correct` donne la vérité du colis. Pour le rappel, la bonne réponse à la tâche est le vote de la personne citée, même si ce vote contredit l’étiquette.

## Comment reproduire

Dans une copie de la branche avec le dossier voisin [prospectif](../prospectif), exécuter depuis ce répertoire avec Python 3.11 ou ultérieur et la bibliothèque standard. Conserver les fins de ligne LF du dépôt.

```sh
python -I -B contre.py --check
python -I -B temoins.py --check
python -I -B melanges.py --check
python -I -B plans.py --check
python -I -B translation.py --check
```

Chaque commande vérifie l’empreinte des fichiers bruts utiles via le manifeste C194, recalcule ses tableaux dans un répertoire temporaire puis les compare octet par octet. Sans `--check`, elle les réécrit. Les comparaisons des marges utilisent les valeurs binaires enregistrées converties en fractions ou en entiers. Les décimales des CSV peuvent être arrondies. Les programmes testent des cas artificiels, dont une incompatibilité de seuil, et vérifient les témoins des plans contre les observations. Les deux ensembles de textes sont produits par [bilingue.py](../prospectif/bilingue.py) et [social.py](../prospectif/social.py). Les révisions sont celles des fichiers bruts, Qwen2.5 7B Instruct `a09a3545`, Tülu 3 8B SFT `f2a0b46b`, Tülu 3 8B final `66694379`.

Les [calculs par paire](paires.csv), [totaux par condition](composantes.csv), [sous-groupes](subgroups.csv), [intervalles](tranches.csv) et [comptes par lettre](lettres.csv) permettent de refaire chaque décomposition. Les fichiers [distribution.csv](distribution.csv) et [distribution_sft.csv](distribution_sft.csv) donnent pour chaque couple d’écarts son effectif et un plan témoin. Les indices d’objet et de votant commencent à zéro. Le fichier [SHA256SUMS](SHA256SUMS) couvre ce dossier sauf lui-même.

**Décision scientifique.** Conserver dans l’article la dissociation entre interaction et classement, le test d’une explication par seuil et son échec de transport. Les deux seuils de concentration sont des propriétés finies des tableaux. Un essai prospectif devra contrebalancer conjointement lettre, position et objet, remplacer A/B par d’autres symboles, distinguer la place de l’instruction de celle de la question et prévoir un témoin de choix constant. Une attribution historique exige toujours des interventions contrôlées sur la trajectoire d’apprentissage.
