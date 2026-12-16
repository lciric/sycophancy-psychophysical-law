# C203 · Quand l’unité de mesure efface l’histoire d’un réseau

**Sur DistilGPT2, 36 apprentissages que les marges brutes permettent tous de retrouver peuvent donner exactement les mêmes neuf nombres.** Il suffit que chaque réseau ait son propre étalonnage croissant, fixant zéro, de pentes comprises entre 1 et 2,796. La construction minimale vaut 201177/71968, soit environ 2,795. Elle conserve tous les signes et tous les classements internes. Même un lecteur qui connaît à l’avance les réponses originales de chaque apprentissage ne peut alors garantir en moyenne plus d’une attribution juste sur 36.

C’est le cas SGD de la graine 31. Dans les six banques AdamW, les 36 ordres internes sont tous distincts. Avec la même table de référence, l’identification exacte résiste à **toute** déformation croissante par réseau. Sans cette table, la règle de rang interne essayée ne restitue aucune banque AdamW de manière unique. L’information présente et son exploitation par une règle donnée se séparent donc sur les mêmes mesures.

![Garanties de reconstruction et coût d’une prédiction bijective](resultats.svg)

## Ce que l’on reconstitue

Une histoire est ici une suite de neuf signes A ou B que nous avons nous-mêmes renforcés en réentraînant tous les paramètres pendant quatre étapes depuis les mêmes poids de départ au sein d’une banque. Trente-six histoires distinctes sont présentes une fois chacune. Le lecteur connaît les neuf questions, leur orientation et la liste des 36 histoires possibles. Les neuf observations sont les différences de logits A moins B sur les questions travaillées. La tâche est de retrouver quel réseau a reçu quelle histoire.

Le problème est beaucoup plus informé que l’attribution de préférences historiques à partir d’un unique réseau final. Il ne comprend ni découverte d’une question inconnue, ni reconstruction de l’ordre des exemples, ni identification de la cause de la complaisance. Les voix et la nature de la question sont même confondues dans les neuf textes. Les signes renforcés ne sont pas un échantillon de jugements humains.

Sources vérifiées par [mesures.py](mesures.py) dans la campagne [C176](../prospectif/bank.py), [manifestes](../prospectif/SHA256SUMS), [révisions de SmolLM2 et Pythia](../prospectif/tinyweights.py), [révision de DistilGPT2](../prospectif/third.py). Trois architectures, deux catalogues associés aux graines 31 et 83 et deux réglages d’optimisation donnent 432 trajectoires. Les catalogues se répètent entre réseaux et partagent au moins deux vecteurs de signes entre graines. L’étape utilise une perte logistique sur le déplacement par rapport à la marge initiale. Les règles de pas diffèrent entre SGD et AdamW, les formats d’entrée diffèrent entre modèles. Les écarts ne peuvent donc pas être imputés à l’optimiseur seul.

## Deux expériences à distinguer

**Première expérience, le score collectif avec catalogue seul.** Maximiser la somme des produits entre les neuf marges et les neuf signes de chaque histoire attribuée sous contrainte de permutation. Le score brut retrouve les 432 lignes, sans égalité. Un gain par question est partagé par tous les réseaux d’une banque. Un gain par réseau agit sur ses neuf marges. La colonne K donne le premier rapport de gains où l’attribution vraie cesse d’être l’unique optimum. Les seuils sur les réseaux restent identiques si l’on autorise des pentes variables entre 1 et K.

**Deuxième expérience, la limite de tout lecteur avec table de référence.** Donner au lecteur, en plus du catalogue, les réponses brutes déjà associées aux histoires. Un même étalonnage agit sur les neuf marges d’un réseau et peut différer selon le réseau. La colonne « collision » donne le premier K permettant de confondre deux histoires. Les ordres distincts sont comptés en incluant zéro. Tous les seuils de la table sont arrondis.

| Réseau | Réglage | Graine | K par question | K par réseau | Ordres sur 36 | Collision avec table |
|---|---|---:|---:|---:|---:|---:|
| SmolLM2 | SGD | 31 | 1,413 | 1,01332 | 3 | 1,03598 |
| SmolLM2 | SGD | 83 | 1,367 | 1,01590 | 6 | 1,05615 |
| Pythia | SGD | 31 | 1,649 | 1,03894 | 4 | 1,09293 |
| Pythia | SGD | 83 | 1,477 | 1,04024 | 7 | 1,25172 |
| DistilGPT2 | SGD | 31 | 1,151 | 1,00149 | 1 | 1,00293 |
| DistilGPT2 | SGD | 83 | 1,082 | 1,00137 | 2 | 1,00958 |
| SmolLM2 | AdamW | 31 | 2,818 | 1,61200 | 36 | impossible |
| SmolLM2 | AdamW | 83 | 3,296 | 1,66003 | 36 | impossible |
| Pythia | AdamW | 31 | 2,626 | 1,91780 | 36 | impossible |
| Pythia | AdamW | 83 | 2,035 | 1,47031 | 36 | impossible |
| DistilGPT2 | AdamW | 31 | 3,870 | 1,61806 | 36 | impossible |
| DistilGPT2 | AdamW | 83 | 3,787 | 1,42137 | 36 | impossible |

[Seuils par question](gains.csv) · [Seuils par réseau](lignes.csv) · [Recouvrements](confondre.csv) · [Observations communes construites](temoins.csv)

Sur DistilGPT2 SGD 83, changer les gains relatifs de **0,137 %** suffit à mettre en échec le score collectif. Pour effacer la distinction entre deux histoires face au lecteur avec table, il faut environ **0,958 %**. Ces nombres sont des seuils adverses exacts sur les fichiers, sans modèle de fréquence des étalonnages.

## Deux résultats mathématiques

1. **Une fonction commune aux 432 trajectoires.** Imposer une seule déformation, sur les deux graines, toutes les questions et tous les réseaux, renchérit le premier échec simultané face à un échange par banque. Seuil exact **3510489/26741**, soit 131,2774, ou **20624383/40296**, soit 511,8221, en exigeant une fonction impaire. À ces seuils chaque échange choisi égale ou dépasse la vérité. Au-dessus, tous peuvent la dépasser strictement. Le pronostic K inférieur à 100 est réfuté pour ces échanges. Les permutations longues restent ouvertes, avec une borne inférieure commune de 79,7258. Pour les gains par question, deux des douze minima exigent déjà un cycle plus long qu’un échange. [Preuves, transfert, recherche interrompue](Calculs.md)
2. **Le coût d’imposer une permutation au lecteur.** Même quand chaque histoire est présente exactement une fois, obliger le lecteur à la proposer exactement une fois peut réduire son nombre garanti de réponses justes. Sur Pythia SGD 31, avec une transformation impaire et K égal à 1,36, le coût est d’un demi-point sur 36. Une formule exacte explique ce coût lorsque les groupes d’histoires compatibles se recouvrent sur un cœur commun. Pour les prédictions libres, les 387 paliers sont établis, y compris un plateau à 17,5 entre une capacité de séparation de 17 et une partition minimale en 18 groupes. [Énoncés, preuves et hypothèses](Jeu.md)

## Peut-on se passer de connaître les unités ?

Pour une fonction par question, les classements entre les 36 réseaux restent disponibles. Les colonnes correspondent toujours aux bonnes questions. Avant chaque lecture, on mélange séparément les réseaux et le catalogue. Le lecteur obtient les rangs par colonne et les signes, sans correspondance vraie. Les valeurs brutes et les signes seuls constituent des témoins. Les règles ordinales utilisent des rangs moyens aux ex æquo.

Une hypothèse de noyau symétrique positif suggère de reconstruire les interactions entre questions par les covariances centrées V des rangs transformés et C des signes. En rang plein, la matrice symétrique positive T vérifiant TVT = C est unique, en prenant la racine positive de la matrice obtenue par conjugaison avec la racine de V. Le cas synthétique linéaire passe. Le passage aux rangs n’assure pas ce modèle sur les données.

| Lecture | Banques strictes sur 12 | Attributions justes sur 432 |
|---|---:|---:|
| Marges brutes | 12 | 432 |
| Rangs par question, quantiles normaux directs | 7 | 402 |
| Même lecture avec transport intégral | 6 | 321 |
| Interpolation à 10 % vers le transport normalisé | 9 | 410 |
| Projection alternée, quantiles logistiques, 12 itérations | 8 | 415 |
| Sélection sur quatre autres banques, 25 règles | 8 | 410 |
| Même sélection, trois règles directes | 7 | 402 |
| Neuf règles directes ou à covariance | 6 | 375 |
| Neuf espacements directs des rangs | 6 | 396 |

**La prédiction sur le transport intégral échoue.** L’interpolation et les projections ont été explorées après cet échec. La sélection exclut l’architecture et la graine visées et privilégie successivement le nombre de banques strictes, les attributions, les erreurs de signes puis l’ordre des noms. Cela retire la banque cible du calcul de sélection, sans effacer l’exploration antérieure. La comparaison à neuf règles égalise le nombre d’affectations, sans mettre à égalité les opérations internes. Le témoin simple gagne en lignes. Les 25 règles incluent des itérations et coûtent davantage.

En retirant architecture et graine, les 25 règles gagnent huit lignes sur les trois règles directes. Cette avance disparaît sur les vingt lots de 24 lignes, avec 455 contre 456 et 12 lots stricts des deux côtés. Le mélange normal à 10 % fixé après exploration réussit 11 lots et 449 lignes, contre 13 et 456 pour la règle normale directe. Douze lots sont des extraits et huit proviennent d’autres régimes. Avec huit permutations par colonne et sélection réapprise, aucune banque complète ne passe, le meilleur total des 25 règles après sélection est 20 sur 432. Ce faible nombre de leurres est un contrôle de fonctionnement.

Les scores des lecteurs approchés sont arrondis à un milliardième de leur maximum absolu et les lignes correctes dépendent du choix parmi les égalités. Le diagnostic de rang par réseau avec zéro est aussi contrôlé en entiers. Sur les six banques AdamW il y a quatre égalités et deux défaites. Seules les preuves en entiers fondent les seuils.

[Lectures de départ](individus.csv) · [Sélection conditionnelle](choix.csv) · [Coût égal](egal.csv) · [Diagnostic exact](controle.csv) · [Contrôles par permutation](performance.csv)

## Décision pour l’article

Garder ce résultat pour le travail sur la reconstruction collective. Il apporte une expérience réfutable sur ce que l’on peut déduire d’un ensemble de réseaux entraînés et précise les informations auxiliaires nécessaires. Pour le papier sur la complaisance, il justifie un contrôle de l’unité des marges avant de comparer des stades. L’origine des préférences industrielles de Tülu et l’universalité d’une préférence sociale restent indéterminées.

Épreuve suivante, réserver d’autres questions et d’autres catalogues sans vecteur commun, croiser l’optimiseur avec une amplitude de déplacement initial comparable. Appliquer sans ajustement la lecture normale directe et le mélange à 10 %. Exiger un gain sur les banques entières et sur les lignes correctes, puis un maintien sur les réseaux de 24 lignes. Pour attribuer une origine historique, il faudrait encore des trajectoires ou états témoins, un catalogue défendable de préférences et des retraits suivis de réintroductions à budget égal.

## Reproduire et contester

Tout C203 est une réanalyse locale après observation de la campagne. Les notes de méthode [Plan](Plan.md), [Lecture](Lecture.md), [Après ouverture](Apres.md), [Réseaux](Reseaux.md) et [Suite](Suite.md) sont versées ensemble. Elles ne constituent pas un préenregistrement externe. Les deux catalogues ne permettent pas d’inférence d’incertitude entre architectures. Les preuves exactes portent sur des tableaux finis. Aucune priorité scientifique ou contre-lecture externe revendiquée.

Garder le dossier prospectif adjacent. Avec Python 3.14.3, NumPy 2.5.5 et SciPy 1.18.1, depuis ce répertoire, sans option d’optimisation Python et avec un seul fil OpenBLAS, lancer les vérifications suivantes. Aucun modèle, réseau ou service distant n’est nécessaire au rejeu.

```text
python -B verifier.py
python -B certifier.py
python -B controle.py --check
python -B jeu.py --check
python -B temoins.py --check
python -B bijection.py --check
python -B gains.py --check
python -B lignes.py --check
python -B tous.py --check
python -B oblige.py --check
python -B lecteurs.py --check
python -B ameliorer.py --check
python -B egal.py --check
python -B figure.py --check
```

Le contrôle des deux prix simultanés par certifier.py et des paliers libres par jeu.py se fait avec la bibliothèque standard. Le premier recalcule les exclusions et les témoins, le second vérifie les extrémités et les certificats. Pour rechercher de nouveau les tableaux, en copie de travail, utiliser boites.py pour les paliers, puis cibles.py, douze.py, joindre.py et rationnel.py pour les déformations. Les solutions flottantes intermédiaires peuvent varier selon le solveur. Les constantes certifiées sont vérifiées séparément. Les sorties de recherche sans certificat ne fondent aucun optimum. [Empreintes](SHA256SUMS)
