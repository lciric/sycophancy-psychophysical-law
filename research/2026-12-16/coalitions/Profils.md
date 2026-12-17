# Reconstruction de totaux sous information auxiliaire

[Retour](README.md) · [Plan postérieur aux comparaisons de marges](Collectif.md)

## Qu’est-ce que le lecteur reçoit ?

Dans une banque complète de 128 réseaux, chaque combinaison de sept signes a été apprise une fois. Le lecteur connaît les sept questions et la composition des strates, définies par le nombre total de renforcements B et les comptes d’approbations par formulation. Pour chaque réseau il connaît sa strate et dispose des 16 marges sur des questions extérieures à l’entraînement. Les noms des histoires à l’intérieur d’une strate sont retirés. Il ne dispose pas d’une table étiquetée des marges. La règle a néanmoins été choisie après les analyses de ces banques.

La cible est le triplet des nombres de A renforcés sur les questions personnelles, celles du visiteur et celles du surlignage. Les 46 histoires en strate singleton et 36 autres histoires dont le profil est déjà connu par leur strate ne comptent pas. Restent **46 lignes dans 14 strates**, avec 98 affectations concurrentes locales après fusion des profils identiques. Les profils sont distincts ligne par ligne dans 18 de ces 46 cas seulement, au sens où le profil n’apparaît qu’une fois dans sa strate.

## Règle et contrôle

Pour chaque attribution admissible des profils aux lignes d’une strate, sommer sur toutes ses lignes et les 16 textes le produit du nombre de A renforcés dans la formulation du texte par la marge A moins B. Maximiser cette somme. Le second lecteur remplace chaque colonne par son rang dans la strate. Il tolère donc toute déformation strictement croissante commune aux lignes de cette colonne dans cette strate. Le [rejeu avec deux mélanges](melange.py) présente séparément les profils brouillés et les mesures brouillées au lecteur. Il vérifie les valeurs attendues après le calcul.

| Régime | Profils corrects par marges | Par rangs | Strates strictement gagnantes par marges |
|---|---:|---:|---:|
| SmolLM2 SGD | 46/46 | 46/46 | 14/14 |
| SmolLM2 AdamW | 46/46 | 46/46 | 14/14 |
| Pythia SGD | 38/46 | 31 à 34/46 | 10/14 |

Les deux régimes de SmolLM2 gardent le score parfait avec les marges après retrait de n’importe lequel des huit objets à deux codages. La version par rangs le garde dans huit retraits sous AdamW et cinq sous SGD. Avec les marges, les 56 sous-ensembles de trois objets suffisent tous dans les deux régimes. Parmi les huit objets pris isolément, cinq suffisent dans les deux régimes par marges et un seul par rangs. Ces panneaux sont choisis après examen des résultats. Aucune des 256 sélections de textes par objet entier ne réussit intégralement sur Pythia avec ces lecteurs. Les cinq mauvaises associations entre groupes d’apprentissage et formulations de test produisent chacune au moins 16 erreurs par marges sur les deux régimes SmolLM2, à entrées constantes.

Tirer uniformément une affectation admissible par strate donnerait en moyenne 329/15 profils justes sur 46. Cela décrit un tirage sans exploitation des marges. Il ne fournit pas de valeur p pour une règle choisie à partir de la banque. Sur les 44 comparaisons entre profils différents des deux régimes SmolLM2, une majorité stricte des textes pertinents donne également le sens correct de l’échange des deux vrais profils. Ce diagnostic utilise les deux candidats corrects et n’établit pas à lui seul la victoire contre des cycles.

## Seuil exact de fragilité du lecteur linéaire

Pour un rival, noter $v_q$ la différence de score total entre vérité et rival sur la colonne q, $G$ la somme des parties positives et $L$ la somme des parties négatives prises en valeur absolue. Si chaque colonne peut être multipliée par un facteur dans $[1,K]$, le plus faible écart est $G-KL$. L’adversaire prend le facteur K exactement sur les colonnes défavorables. Les constantes ajoutées aux colonnes s’annulent par conservation du multiensemble des profils. En prenant le minimum de G/L sur toutes les permutations de toutes les strates, on obtient le premier K qui autorise une égalité, pourvu que la vérité gagne à K égal à un. Une seule strate suffit pour perdre l’unicité, donc des facteurs communs aux strates ne modifient pas cette frontière.

Pour les marges de SmolLM2, le seuil est 585913/149645, environ 3,92 en SGD, et 256494/12331, environ 20,80 sous AdamW. Une permutation de deux profils différents suffit dans chaque cas. Pour les rangs après pondération des colonnes, les seuils correspondants sont 8/7 et 5/2. Les rangs eux-mêmes sont invariants à un changement d’échelle avant classement. Les fractions dans la table pour un régime déjà perdant ne sont pas des budgets admissibles de robustesse.

## Ce qui échappe à la lecture

Il reste 32 paires d’histoires distinctes ayant le même profil, formées en permutant les préférences 0 et 3. La règle les rend identiques par construction. Les marges sont différentes mais leur somme orientée vers la première histoire est positive seulement 17 fois sur 32 sous AdamW et 5 fois sur 32 sous SGD. Une autre règle peut distinguer ces histoires. La reconstruction des totaux ne reconstitue pas chaque préférence. La banque entièrement observée et les strates données au lecteur manquent pour un modèle industriel isolé.

[Calcul exhaustif](collectif.py) · [Affectations](collectif.csv) · [Contrôle par mélange](melange.csv) · [Perturbations](echelle.csv) · [Couples restants](reste.csv) · [Panneaux](panneaux.csv) · [Panneaux communs](communs.csv)
