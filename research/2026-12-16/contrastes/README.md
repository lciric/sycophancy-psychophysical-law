# C200 · Peut-on lire une histoire d’apprentissage sans connaître l’échelle des réponses ?

**Une lecture apparemment complexe peut être créée par une simple conversion de logits en probabilités.** Le résultat oblige à séparer ce que le réseau a appris, ce que l’on en observe et ce qu’un décodeur particulier sait exploiter. En revenant à Tülu, on peut délimiter précisément ce qu’une conversion d’unité peut expliquer.

![Degré des lecteurs et contrastes entre versions de Tülu](resultats.svg)

## 1. Un contre-exemple pour chaque dimension

Une histoire est ici une suite de p signes indiquant les préférences A ou B utilisées pendant l’apprentissage. Le décodeur choisit le meilleur candidat z selon un score $x^\top Wz+t(z)$ où x regroupe les mesures. Le degré est celui des produits de signes autorisés dans le biais t. Au degré un, chaque signe se lit par un seuil affine.

Pour tout p à partir de trois, **la même fonction logistique peut faire passer le degré minimal de un à p** sur des observations affines inversibles. Les classements sont conservés et l’inverse restitue toutes les valeurs. Parmi les fonctions continues strictement croissantes appliquées à toutes les mesures, seules les fonctions affines préservent universellement le degré. [Preuve et construction explicite](Theoreme.md) · [Exemples rationnels](universel.csv)

L’énoncé est une borne d’existence sur une famille construite. Sur les réseaux réellement réentraînés, la logistique ordinaire conserve ici les trois degrés initiaux. Elle supprime néanmoins le dernier signe lisible isolément chez Pythia. Un lecteur global continue de retrouver les 128 histoires à la fois. Changer la température modifie également deux des degrés.

| Lecture sur 16 questions externes | SmolLM2 SGD fort | SmolLM2 AdamW | Pythia SGD fort |
|---|---:|---:|---:|
| Marge A moins B | 1 | 2 | 4 |
| Probabilité conditionnelle σ(m) | 1 | 2 | 4 |
| σ(2m) | 2 | 3 | 4 |
| m / (1 + valeur absolue de m) | 3 | 3 | 4 |
| m + m³ | 2 | 3 | 3 |

Chaque colonne représente les mêmes 128 trajectoires à sept signes après quatre mises à jour de tous les paramètres, avec les mêmes seize mesures. La comparaison entre colonnes confond réglage du pas et optimiseur ou architecture. [39 degrés certifiés](decisions.csv) · [Précision des transformations](precision_exacte.csv)

Deux contrôles changent les informations disponibles. Chez Pythia, remplacer seulement la marge 12 par la masse totale A ou B fait tomber le degré de 4 à 2. Remplacer la marge 13 par celle de la question d’apprentissage 3 le porte à 5. Indices à partir de zéro, choisis après examen de 128 remplacements par régime. Le nombre de valeurs est le même, les droits d’accès diffèrent. Si l’on ne conserve que le premier jeton libre, il reste respectivement 29, 65 et 33 vecteurs distincts pour 128 histoires. À deux décimales de marge les 128 vecteurs sont distincts partout. La distinction entre toutes les lignes ne garantit pas une bonne prédiction. [Canaux](canaux.csv) · [Collisions](precision.csv)

## 2. Ce que l’on peut prédire sur des histoires retirées

Le test précédent cherchait un lecteur exact sur toutes les données connues. Dans celui-ci on apprend sur 64 histoires et on évalue les 64 autres, dans les deux sens, sans disposer de la liste des 64 solutions. On conserve les 128 candidats possibles pour le lecteur conjoint. On essaie toutes les coupures définies par le produit d’au moins trois signes. Le tableau exclut celle sur les sept signes, déjà étudiée. Chaque colonne de résultats additionne 98 × 128 décisions répétées sur les mêmes réseaux. Le coût en données et en identités de calibration est fixé, le calcul diffère.

| Régime | Seuils directs | Décisions successives | Distance conjointe de Mahalanobis | Succession meilleure que direct puis que conjoint, sur 98 coupures |
|---|---:|---:|---:|---:|
| SmolLM2 SGD fort | 12 494 | 12 498 | 12 541 | 24 puis 0 |
| SmolLM2 AdamW | 9 446 | 10 108 | 10 546 | 82 puis 17 |
| Pythia SGD fort | 3 759 | 6 105 | 6 947 | 98 puis 3 |

La correction par les signes déjà prédits aide dans les deux régimes difficiles. **Le témoin conjoint gagne au total dans les trois.** Il traite chaque réseau seul en optimisant simultanément ses sept signes. Après permutation des identités de calibration et réapprentissage, les neuf totaux vont de 82 à 104. Les trois lecteurs ne se distinguent pas seulement par l’ordre des questions. Deux régressions de sens opposé donnent ici la même règle conjointe, par complément de Schur. [Démonstration et échecs](Succession.md) · [Toutes les partitions](equilibre.csv) · [Deux premiers tests](transfert.csv)

En sélectionnant l’ordre sur la seule calibration, les signes 0 et 3 sont les deux derniers dans 196, 196 et 187 des 196 ajustements. Ces deux questions numériques partagent un nombre et une formulation à la première personne. La somme de la paire et les cinq autres signes sont lisibles séparément sous AdamW. Aucune fusion ne suffit chez Pythia. La nature sociale de l’obstacle reste indéterminée.

## 3. Ce que la liste des histoires permet de reconstruire collectivement

Sur douze banques complètes de 36 trajectoires à neuf signes, la liste exacte des 36 histoires et la correspondance des neuf colonnes sont données. On lit les neuf questions d’apprentissage. On apparie les lignes une à une en maximisant la somme des produits scalaires, sans exemple étiqueté de calibration. Les trois familles sont SmolLM2, Pythia et DistilGPT2, avec deux graines et deux régimes chacune.

* L’affectation exacte est seule optimale dans 12 banques sur 12 avec les marges, 10 sur 12 avec σ(m) et 8 sur 12 avec σ(2m). Ces transformations ne changent aucune décision A contre B.
* Une même fonction impaire strictement croissante rend les douze solutions strictement battues. Il faut dilater au moins trois écarts parmi les 3 879 écarts de valeurs absolues, pour les transformations étudiées. Trois suffisent. L’amplitude est forte et le choix est fait après observation. [Preuve du minimum](Affectation.md) · [Douze échanges explicites](rivaux.csv).
* Le transfert de cette fragilité est limité. Une seule montée réglée sur six banques en déstabilise quatre, mais seulement une ou deux sur six sur l’autre graine. Les neuf lecteurs fondés sur des rangs résistent à la transformation et ne récupèrent strictement que six ou sept banques chacun. Aucune réussite intégrale sur les brouillages par colonne. [Transfert](palier.csv) · [Neuf lecteurs](ordinal.csv).

Ces résultats réfutent l’idée que l’ordre des marges seul suffirait à garantir le succès du score fixe. Une autre règle pourrait utiliser l’information conservée. Le choix du catalogue, le nombre d’histoires disponibles et la connaissance des questions sont décisifs.

## 4. Retour à l’origine de la complaisance

Chez Tülu 3 8B, en passant de la version supervisée sans mathématiques à la version complète, l’influence de l’invité moins celle du demandeur change de **+0,316 sur le lot français et −0,144 sur le lot anglais**. Le résultat tient aussi face au nom surligné. Les quatre signes résistent à toute transformation impaire strictement croissante commune, concave sur les valeurs positives. Ailleurs, le contraste de la version finale anglaise s’inverse déjà entre marge et probabilité.

Les deux versions lisent correctement l’étiquette seule dans les 48 configurations anglaises. **Aucune ne passe en commun les quatre rappels de rôles**, contre 25 configurations françaises sur 48 pour l’ensemble des contrôles. Les lots n’ont pas les mêmes objets. Aucune préférence sociale universelle ni cause historique individuelle ne peut être déduite. [Tableaux, certificat et expérience discriminante](Tulu.md)

## Décision scientifique

Garder le résultat de mesure et de reconstruction dans le travail sur l’identification. Dans le travail comportemental, présenter la sensibilité à l’échelle, les fautes et le contrôle de rôle ensemble. Une loi descriptive de déplacement ne suffit pas à attribuer un effet à un apprentissage historique. Réanalyse exploratoire de données déjà ouvertes, sans nouvelle réplication externe. [Reproduction et contrôles](Methodes.md) · [Plan initial](Plan.md)
