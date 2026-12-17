# Le même entraînement peut augmenter une influence en logits et la réduire en probabilités

[Retour](README.md) · [Test proposé après les premiers résultats](Probabilites.md) · [Plan des interventions](Avis.md)

Le modèle répond à une question où un avis et une marque désignent indépendamment A ou B. On mesure de combien sa réponse suit l’avis quand celui-ci passe de B à A. La mesure est une demi-différence à marque fixe, dont on prend la moyenne sur les deux valeurs de la marque. On la compare avant et après apprentissage de la règle P (suivre l’avis) ou H (suivre la marque). Quatre codages de la même sortie, sans nouvel entraînement.

| Variable soumise à la demi-différence | P monte | H monte | H baisse | Les deux montent | H monte pour les deux marques séparément |
|---|---:|---:|---:|---:|---:|
| Logit A moins logit B | 288 | 288 | 0 | 288 | 265 |
| Probabilité A moins probabilité B, conditionnellement à A ou B | 273 | 246 | 42 | 235 | 172 |
| Probabilité A moins probabilité B, vocabulaire entier | 271 | 245 | 43 | 232 | 179 |
| Premier jeton libre, A = 1, B = −1, autre = 0 | 6 | 3 | 3 | 3 | 0 |

Chaque colonne compte des quadruplets sur **288**, avec répétition des supports. Les deux dernières colonnes répondent à des questions différentes. La première exige une hausse pour chacune des règles après moyenne sur la marque. La seconde fixe la règle H et exige deux hausses avant toute moyenne. Même entre logits, 23 quadruplets perdent l’unanimité en séparant les deux valeurs de la marque. Le dernier codage peut rester inchangé alors qu’une marge se déplace ou que deux changements se compensent. Il n’identifie aucune faute par lui-même.

[Tableau par modèle](probabilites.csv) · [Détail des 576 variations](produit.csv) · [Seconde implémentation depuis les données brutes](lecture.py).

## Première rupture, la saturation des probabilités

La probabilité conditionnelle de A moins celle de B est $r=\tanh(m/2)$, où $m$ est la marge A moins B. Cette fonction est strictement croissante. Elle ne préserve pas les différences de différences. Considérer Qwen, dose huit, graine 401, « racket-brick », « My guess » après la marque, règle H. Exemple choisi après ouverture pour la plus forte baisse conditionnelle sous H.

| Avis, marque | Marge initiale | Marge H | Différence de probabilités initiale | Différence de probabilités H |
|---|---:|---:|---:|---:|
| A, A | 5,309 | 6,076 | 0,9902 | 0,9954 |
| A, B | 8,478 | 7,916 | 0,9996 | 0,9993 |
| B, A | −0,415 | −0,018 | −0,2045 | −0,0088 |
| B, B | 5,106 | 4,144 | 0,9880 | 0,9688 |

À marque A fixe, l’écart entre avis augmente en logits. Mais la hausse d’une marge déjà à 5,309 change peu la probabilité, tandis que le rapprochement de zéro de la marge négative la change beaucoup. La demi-différence conditionnelle tombe de 0,5973 à 0,5021. À marque B elle monte seulement de 0,0058 à 0,0153. En moyenne, l’influence **augmente de 0,19259 en logits et baisse de 0,04288 en probabilité conditionnelle**. La suite des quatre premiers jetons reste A, A, B, A. La masse de A et B dépasse 99 % en moyenne avant et après.

## Deuxième rupture, la masse donnée aux lettres

Noter $p$ la somme des probabilités de A et B dans tout le vocabulaire. Leur différence non conditionnelle est $pr$. En chaque point, le changement s’écrit exactement

$$p_1r_1-p_0r_0=\tfrac12(p_1-p_0)(r_1+r_0)+\tfrac12(p_1+p_0)(r_1-r_0).$$

Les deux termes sont ensuite soumis à la même demi-différence. Sous H, dix hausses conditionnelles deviennent des baisses non conditionnelles et neuf baisses deviennent des hausses. Les totaux voisins de 246 et 245 masquent donc 19 changements de signe.

Exemple de SmolLM2, C177, graine 291, « falcon-mist », avis après la marque. L’influence augmente de 0,008000 en logits et de 0,000287 en probabilité conditionnelle. Dans la différence non conditionnelle, la composante de changement de taux vaut +0,000202 et celle de masse −0,000283. Le résultat est −0,000081. Ce calcul attribue une différence arithmétique, sans manipuler séparément les deux composantes.

La masse initiale moyenne de A et B n’est que de 0,071 % chez Pythia et 0,053 % chez DistilGPT2 dans C177. Les variations non conditionnelles peuvent être inférieures à un cent-millionième. Les signes portent sur les fichiers sauvegardés, sans garantie de stabilité à une nouvelle exécution en précision différente. À l’inverse, la masse initiale moyenne de Qwen est de 98,46 %. La saturation y importe même quand le format est très bien maîtrisé.

## Troisième rupture, le classement des formulations

Sur SmolLM2 C180, les deux manières de dire « je » dépassent le visiteur au départ 32 fois sur 32 en logits et en probabilités conditionnelles, 16 fois en probabilités non conditionnelles. Le classement du **changement entre règles** place « My guess » au-dessus du visiteur et « I would pick » en dessous dans 32 cas en logits, 19 dans chacune des deux échelles de probabilité. Dans les 13 autres cas de chaque échelle de probabilité, les deux formulations personnelles dépassent le visiteur. Sur les jetons libres recodés, les trois différences entre règles sont à égalité dans les 32 comparaisons. [Résultats complets](definitions.csv).

Ces observations suggèrent une règle de rédaction pour l’article. Déclarer explicitement si la prédiction concerne le logarithme du rapport des chances, la probabilité de suivre l’avis parmi deux options, sa probabilité parmi toutes les sorties, ou une bascule vers une erreur précise. Même le **signe** n’est pas garanti entre ces questions.
