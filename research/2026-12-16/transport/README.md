# C211 · Retrouver les préférences d’un groupe de réseaux quand la règle d’apprentissage change

**Deux collections anonymisées de 128 réseaux SmolLM2 permettent de retrouver les sept choix renforcés sur chaque réseau.** On peut passer de SGD à AdamW ou faire le chemin inverse. Le résultat repose sur une information collective forte. Chaque collection contient exactement une fois chacune des 128 histoires possibles. Pour un modèle isolé comme Tülu, on ignore jusqu’à la liste de ces histoires.

Le résultat est rétrospectif. Il porte sur deux banques déjà mesurées, sans nouvel entraînement. Les deux sens réutilisent les mêmes nombres. Les protections contre les erreurs d’arrondi et l’analyse du bruit sont mathématiques. Le succès sur d’autres banques reste une hypothèse. [Question et méthode G](Plan.md) · [Étape précédente](../attribution/README.md)

![Nombre de réseaux ou de comparaisons correctement identifiés](resultats.svg)

## 1. Un décodeur sans préférences individuelles fournies

Les banques partent du même SmolLM2 135M Instruct. Chaque réseau a subi quatre mises à jour de tous ses paramètres. L’optimiseur et les pas diffèrent. On mesure la marge entre les lettres A et B pour chaque texte. Le [décodeur](decoder.py) reçoit sept mesures d’apprentissage et seize externes par réseau source, seize externes par réseau cible. Les textes externes sont communs. La correspondance entre les mesures d’un même réseau source et la convention de codage des votes sont connues. Aucune étiquette individuelle ne lui est fournie. L’évaluation permute séparément les deux listes.

1. Assigner les 128 configurations possibles aux lignes source selon leur accord global avec les sept marges d’apprentissage.
2. Centrer les marges externes source et égaliser leurs directions singulières par la décomposition polaire. Trouver la bijection qui maximise la somme des produits scalaires avec les marges cibles brutes. Chaque référence doit servir exactement une fois.

Sur les 16 questions externes, le produit brut donne 96 lignes exactes sur 128. Transformer la source seule donne **128 sur 128**, soit les 896 bits corrects dans chaque sens. Les tables de référence de la cible utilisées dans certains travaux antérieurs sont inutiles ici. Les marges cibles, le catalogue des sept choix, la banque sœur et la contrainte de bijection restent indispensables au protocole. [Sorties sur lignes permutées](demonstration.csv) · [Preuve et coûts](Preuve.md)

**Ce que la réussite masque.** Prenons les 32 paires d’histoires qui échangent deux choix opposés aux positions 0 et 3. Rapprochons les deux lignes de chaque paire de leur milieu, d’une quantité choisie séparément pour chaque ligne. Les 64 intensités peuvent varier simultanément. Sur les deux panneaux complets, le premier bruit cible qui permet une égalité vaut exactement le minimum sur les paires de leur rayon de départ multiplié par l’intensité moyenne restante. Si chacun ne conserve qu’un millième de son signal, on récupère toujours tout en arithmétique exacte, mais la tolérance au bruit est divisée par mille. Quand les deux côtés de toutes les paires se confondent, il y a exactement 2³² solutions optimales. L’intervention modifie les mesures enregistrées.

**Une réfutation.** Un seul des 560 triplets de questions donne une récupération complète vers AdamW. On l’a trouvé avec les réponses. Sur ce panneau, une modification de la seule ligne 23 laisse chaque échange de partenaires résister à 0,004 logit. Pourtant un cycle de trois peut déjà égaler l’optimum à 0,003895. La loi simple ne s’étend donc pas à tous les panneaux. [Preuve, certificat entier et contre-exemple](Preuve.md) · [Table de réfutation](objection.csv)

## 2. Le prix des informations auxiliaires

* En transférant depuis SmolLM2 vers Pythia, il ne reste que 20 ou 18 lignes correctes sur 128. Les deux orientations du calcul peuvent même donner la même mauvaise réponse. Sur deux comparaisons, 49 de leurs 73 accords sont faux.
* Quand une seule ligne inconnue manque à la cible, le produit avec la source transformée donne une liste entièrement juste 15 ou 2 fois sur 128. Une correction de norme améliore ces nombres à 110 et 89. Aucun succès garanti.
* Sur d’autres banques avec accès aux neuf questions d’apprentissage, les chemins via des banques intermédiaires donnent une solution vraie et unique pour 110 des 111 comparaisons. Une égalité subsiste. Lire les signes directement sur ces questions est déjà suffisant dans les banques sans duplication.

[Tests à coût égal, leurres, retraits et échecs](Limites.md) · [Étapes de la recherche](Percee.md) · [Transformation unilatérale](UneBanque.md) · [Érosion du signal](Cube.md) · [Listes incomplètes](Partiel.md) · [Autres familles](Extension.md) · [Chemins indirects](Chemins.md)

## 3. Les causes que l’on sait imposer

Quand on sait que l’un des deux réseaux a appris à suivre la personne et l’autre une marque, deux textes permettent de les ordonner 12 fois sur 12 entre graines. Face à un seul réseau et sans cette paire imposée, les mêmes contrastes classent 12 cas sur 24. En soustrayant la réponse du réseau de départ, on passe à 22 sur 24. Avec toutes les causes disponibles, le meilleur essai en classe 31 sur 36 en choisissant les deux textes pour séparer tous les candidats et en connaissant le départ. Ce sont des problèmes et des coûts différents. [Détails et remplacements trompeurs](Interventions.md)

## 4. Retour à Tülu

Sur les 48 présentations françaises du lot de colis, les 14 entrées dans la catégorie « erreur exclusive au demandeur » correspondent bien à des bascules de sa propre réponse entre le supervisé complet et la variante sans données mathématiques. Les 288 lettres finales admettent pourtant une correction constante par formulation indépendante du votant désigné, si chaque trio peut recalibrer sa marge avec des pentes comprises entre 1 et 1,78. Le seuil critique strict est 1,77483 environ.

L’explication plus souple par fonctions non décroissantes, testée en laissant deux objets de côté et en donnant les deux lettres témoins finales, ne force que deux réponses du demandeur sur 96. Elle s’abstient sur les 14 bascules. Dans un lot anglais distinct et pour un autre changement de modèle, cette explication échoue, puis cesse d’être contredite sur les seuls 17 trios passant tous les contrôles. Cette sélection réduit fortement le test. **Ni la préférence sociale générale, ni son origine historique chez Tülu ne sont identifiées.** [Exemples, démonstration et limites](Tulu.md) · [Partitions](Decoupage.md) · [Question des pentes](Pentes.md)

## 5. Épreuves encore à réaliser

Sur des graines inédites, fixer les seize textes et la règle polaire avant de produire deux banques complètes. Exiger les 128 histoires exactes dans les deux sens, conserver les échecs et les égalités, calculer le rayon, inclure une famille de contrôle et des banques amputées sans annoncer les absences. Une erreur suffit à réfuter le transfert parfait. Mesurer séparément combien d’histoires sont acceptées à tort et combien sont refusées. Comparer à coût égal les produits bruts et les choix par ligne. Refaire la sélection sur des orientations fictives des paires.

Pour Tülu, disposer d’un même départ, des lots et des états d’optimiseur. Remplacer les exemples suspects par des témoins à budget identique, les réintroduire au même moment puis à des moments déplacés. Croiser la désignation et la justesse du votant, les lettres, positions et formulations. Exiger que la modification induise puis que le retrait annule un excès d’erreurs face à chacun des témoins, en conservant la compréhension et les corrections utiles. Aucune de ces trajectoires historiques n’est recréée par la seule lecture des sorties.

## Reproduire localement

Conserver tous les dossiers voisins du même instantané, en particulier les [archives de mesures](../prospectif/README.md), [C203](../dilatations/mesures.py), [C207](../saturation/triade.py), [C208](../basculements/base.py) et [C210](../attribution/intervenir.py). Les empreintes des archives sont contrôlées à la lecture. Python 3.11 ou plus récent, assertions actives, fins de ligne LF. Depuis ce dossier, sans connexion ni modèle à télécharger, exécuter au choix

```sh
python -B -X utf8 rejouer.py --manifest
python -B -X utf8 rejouer.py --preuve
python -B -X utf8 rejouer.py
```

La première commande contrôle les fichiers et les liens. La deuxième ajoute les certificats, le contre-exemple et le décodeur avec la bibliothèque standard. La troisième refait tous les calculs, dont la recherche exhaustive de panneaux. Prévoir plusieurs minutes et les bibliothèques NumPy et SciPy (versions testées 2.5.5 et 1.18.1). Les sorties sont comparées aux octets archivés. Les derniers chiffres flottants peuvent dépendre de l’environnement. Les identifiants de textes et politiques commencent à zéro. Les banques 0, 1 et 2 sont SmolLM2 SGD, SmolLM2 AdamW et Pythia. Aucun enregistrement prospectif, contrôle indépendant ou aveugle de l’analyste n’est revendiqué.
