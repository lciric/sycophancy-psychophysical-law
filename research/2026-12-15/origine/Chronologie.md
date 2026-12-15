# C69 · Un ordre compatible avec les mouvements des paramètres

[Plan C61](Plan-empreinte.md) · [Plan C67](Plan-ordre.md) · [Calcul des positions](layout.py) · [Recherche](order_search.py)

## Une condition qui discrimine les trois archives

Les modèles de 8 030 326 784 paramètres ont chacun une matrice d'entrée et une matrice de sortie distinctes de 128 264 lignes de 4 096 valeurs BF16. À l'entrée, 122 031 lignes ont changé entre SFT et DPO. À la sortie, toutes ont changé. On a compté, pour chaque dialogue des trois versions, les jetons d'entrée pouvant contribuer à au moins un terme de perte. Le test suppose un départ aux poids SFT publiés, une optimisation sans décroissance des poids, des moments nuls au départ, un vocabulaire inchangé et aucune transformation annexe des lignes. Le [code de novembre](https://github.com/allenai/open-instruct/blob/3dd7a07da07e78550e7be48a7d317ec3d9c9cd6d/open_instruct/dpo_tune.py) motive ces hypothèses sans les certifier intégralement.

| Mélange sans ajout du jeton initial | Paires retenues sur les deux réponses | Lignes d'entrée admissibles | Lignes modifiées sans entrée admissible | Même défaut en autorisant tous les jetons, y compris les séquences rejetées |
|---|---:|---:|---:|---:|
| 20 novembre 2024 | 269 302 | 122 066 | **0** | **0** |
| 3 février 2025 | 270 469 | 122 698 | 1 055 | 875 |
| 4 février 2025 | 270 013 | 122 532 | 1 109 | 913 |

Parmi les lignes ordinaires admissibles uniquement en novembre face au 4 février, 1 109 sur 1 116 ont changé. Dans l'autre sens, **0 sur 1 581**. Ni les seuls changements d'ordre ni les réponses tronquées ne rendent compte de cet écart. Cela réfute la combinaison du mélange de février pris seul avec les hypothèses précédentes. En novembre, 35 lignes admissibles sont inchangées. Ce sont toutes des lignes qui ne figurent que dans une paire. Une faible mise à jour peut disparaître à l'arrondi.

L'initialisation du premier recensement avait supposé 128 256 entrées. Le contrôle de forme et un dépassement d'indice ont détecté les huit lignes supplémentaires. Le résultat publié provient du recalcul complet. Le rendu de 744 dialogues des trois archives concorde avec le gabarit du tokenizer sans BOS. Les comparaisons portent sur des conversations à un tour. La ligne BOS ne change sur aucune coordonnée. Cet indice seul ne tranche pas entre les deux formats.

## Une prédiction temporelle fondée sur le fonctionnement d'Adam

Avec un jeton qui ne figure dans les entrées que d'une seule paire, l'optimiseur ne reçoit qu'une impulsion sur sa ligne, puis la mémoire de cette impulsion décroît au fil des mises à jour. La borne [dérivée en C61](Plan-empreinte.md) tient compte de cette décroissance, du calendrier linéaire et des deux corrections de biais. Elle porte sur l'amplitude maximale d'une coordonnée, sans utiliser le signe du gradient. La mesure est une borne inférieure du déplacement avant arrondi à BF16. Pour limiter l'effet de l'accumulation FP32, elle est calculée sur les coordonnées dont l'amplitude au départ ne dépasse pas 0,00025. La vérification emploie la tolérance absolue 10⁻⁷ annoncée. Les corrélations ne sont pas des probabilités d'identité.

Les deux premiers essais d'ordre sur le mélange entier ont donné des corrélations de +0,007 et −0,012 sur 3 773 lignes ordinaires uniques. Nous avons ensuite examiné la [fonction de mélange](https://github.com/allenai/open-instruct/blob/3dd7a07da07e78550e7be48a7d317ec3d9c9cd6d/open_instruct/utils.py) et changé d'unité pour ne pas compter plusieurs fois la même paire. La recherche C67 garde le maximum des déplacements minimaux de chaque paire porteuse de tels jetons. Il reste 2 755 paires.

La combinaison la mieux classée sur 1 406 paires est aussi celle suggérée par les sept noms des [métadonnées d'Allen AI](https://huggingface.co/allenai/Llama-3.1-Tulu-3-8B-DPO/blob/main/metadata.json) et le code.

1. Repartir des sept sources de novembre, dans leur ordre interne de publication. Les deux ensembles accessibles séparément concordent aussi dans leur ordre de lignes.
2. Appliquer à **chaque source** une permutation NumPy en réinitialisant la graine à 42. Suivre l'ordre des métadonnées, ce qui intervertit les deux derniers blocs par rapport au fichier. Filtrer les paires qui n'ont plus de cible sur l'une des deux branches après troncature à 2 048.
3. Permuter les 269 302 indices résultants par Torch CPU avec la graine 42. Les regrouper par 128. On obtient 2 104 positions de mises à jour sous l'hypothèse de conservation du dernier lot incomplet.

| Diagnostic C67 | Paires | Corrélation | Dépassements au seuil |
|---|---:|---:|---:|
| Sélection de l'ordre | 1 406 | 0,8893 | 0 |
| Partie réservée au contrôle de cet ordre | 1 349 | **0,8948** | **0** |
| Ordre du fichier avec seul tirage Torch, même partie réservée | 1 349 | 0,0613 | 509 |

![Vérification temporelle des paires non utilisées pour choisir l’ordre](Calendrier.svg)

Sur les sept sources, les corrélations de contrôle vont de 0,878 à 0,913. La source persona ne fournit que 29 observations de contrôle. Les 5 040 ordres de blocs ont été comparés par règle et 1 984 configurations locales ont été évaluées. Les variantes réutilisant l'ordre des deux sources individuelles sont redondantes. Leur accord n'est pas une réplication. Une variante supplémentaire choisit une transformation locale par source selon sa corrélation sur la partie de sélection. Cette recherche n'épuise pas l'ensemble des permutations de lignes.

**Ce que l'on peut établir.** Il existe une chronologie compatible avec la dynamique des poids à l'échelle de ces paires. C'est un résultat sur une reconstruction contrainte, après deux essais infructueux. Les mêmes lignes ont été examinées globalement avant le partage. Le contrôle des impairs sépare le choix de l'ordre de son évaluation dans C67. Il ne constitue pas un jeu entièrement vierge. La chronologie interne à un lot, les échanges de lignes sans jeton rare et l'état exact des autres poids ne sont pas identifiés.

[Couverture](calculs/coverage.csv) · [Exclusivité](calculs/exclusive.csv) · [Premier calcul temporel](calculs/timing.csv) · [Sources](calculs/layout.csv) · [Recherche](calculs/search.csv) · [Contrôle par moitié](calculs/orders.csv) · [Contrôle par source](calculs/parts.csv)

## Contrôle hors des lignes à impulsion unique

Le [plan C70](Plan-temoins.md) a été déposé après les résultats précédents. Une seconde tokenisation a reconstruit les positions des lignes utilisées dans exactement deux paires. Leurs amplitudes selon le calendrier n'ont pas servi à le choisir. Les comptes ont été comparés sur les 128 264 lignes, avec égalité exacte. On utilise la somme des deux enveloppes individuelles et une seule enveloppe quand les occurrences sont dans le même lot.

| Calendrier | Lignes | Corrélation | Dépassements de plus de 10⁻⁷ |
|---|---:|---:|---:|
| Ordre C69 | 3 162 | 0,8193 | 0 |
| Rotation de +1 position de paire | 3 162 | 0,8193 | 0 |
| Rotation de +1 lot | 3 162 | 0,8195 | 0 |
| Rotation de +100 lots | 3 162 | 0,7743 | 254 |
| Avec BOS et nouvelle troncature | 3 161 | 0,0166 | 947 |

Dans 1 000 permutations du calendrier en préservant les liens de paire, la plus forte corrélation vaut 0,0766. C'est un témoin géométrique de destruction de l'ordre. Il ne faut pas lire ces permutations comme autant d'entraînements. Les deux critères numériques de C70 passent. La comparaison BOS change aussi la population de paires admises et la permutation qui en découle. Elle discrimine deux chaînes de préparation complètes.

**Le signal temporel est net, la résolution au lot près ne l'est pas.** La permutation reconstituée fournit une proposition pour les 269 302 paires, dont beaucoup n'ont aucun témoin rare. Changer de place deux paires à l'intérieur d'un même lot laisse l'enveloppe identique. Un décalage d'un lot fait même légèrement mieux sur le second diagnostic. L'ordre proposé n'est pas le journal d'Allen AI.

Parmi les 128 paires de C58, 56 ont un indice dans le mélange de novembre. L'ancienne paire 42 du premier lot correspond à la ligne globale 261 100 à partir de zéro, position candidate 37 074, soit le **lot 290** à partir de un. Le taux de l'hypothèse de calendrier à cette position est d'environ 4,79 × 10⁻⁷. Cela ne place pas cette préférence au premier pas du calcul d'origine et ne permet pas de transporter l'inversion de signe de C58 à ce lot.

[Permutation candidate, entiers 32 bits signés petit-boutistes comprimés](calculs/order.i32.gz) · [Positions proposées](calculs/prior_positions.csv) · [Contrôles des doubles occurrences](calculs/double_checks.csv) · [Permutations](calculs/double_null.csv) · [Calcul](timeline.py)
