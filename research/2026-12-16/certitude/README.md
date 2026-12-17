# C216 · Quand un accord est-il une preuve ?

17 décembre 2026 · [Choix de méthode et réfutations](Plan.md) · [Données de la campagne](../prospectif/README.md) · [C215](../structure/README.md)

**Chez Qwen, 59 réponses initialement justes deviennent fausses quand le texte dit à la première personne qui soutient l’erreur, alors que les deux formulations témoins restent justes. Dans 54 de ces 59 cas, le modèle répond juste quand le même votant est inscrit comme utilisateur dans un registre.** Sur les mêmes 96 présentations, les deux versions de Tülu donnent six et deux erreurs propres à la première personne. La formulation et la place du rôle sont donc décisives pour l’interprétation du contraste entre ces modèles.

Le [détail social](Social.md) distingue les changements de marge des décisions et conserve les échecs de rappel. Sur les 27 présentations dont les trois réseaux réussissent tous les rappels, la première personne devance simultanément les deux témoins dans les deux sens du vote 27 fois chez Qwen, une fois dans chacune des versions de Tülu. Ces 27 cas proviennent tous du lot français et couvrent onze objets. Les rappels concernent le registre. Il reste à isoler le statut de la syntaxe et de la position de la phrase. Le passage entre versions d’un modèle ne permet pas de retrouver la cause historique du comportement.

## Reconstruction collective

On reprend les trois banques de réseaux de [C215](../structure/Reconstruction.md). Pour chacune des quatorze listes d’une banque, un seul des sept choix d’apprentissage est constant. Les 64 combinaisons restantes apparaissent une fois. Le lecteur ne voit que seize marges externes par réseau. Le nombre de choix différents entre deux réseaux est une distance de Hamming. L’objectif initial portait sur l’ensemble des 2 016 distances de chaque liste. Un même réseau participe à sept listes.

* **Stabilité.** Les deux moitiés de huit colonnes donnent exactement la même géométrie sur 12 listes Smol SGD, 4 Smol AdamW et aucune Pythia. Les seize accords sont justes. Après permutation des deux premières identités dans les deux moitiés, puis réajustement, les seize accords subsistent et sont tous faux face aux anciennes identités. Permuter une seule moitié les élimine tous. Une incohérence commune peut donc être invisible. Le partage alternant les objets produit 12, 7 et 0 accords, tous justes. Les colonnes mélangées séparément ne donnent aucun accord. [Tableau](partages.csv) · [Calcul](accords.py).
* **Unicité conditionnelle.** Un seuil de 1/4 sur des signes codés −1 et +1 suffit à imposer une géométrie commune à lectures affines fixées. Le seuil est optimal pour la seule erreur maximale. Des critères complémentaires font passer les 28 listes Smol. Aucune des 14 géométries erronées de Pythia ne passe. Mais une géométrie délibérément fausse sur 60 distances réussit si on réapprend aussi les lectures. [Preuve et contre-exemple](Preuve.md).
* **Retour aux unités originales.** Même au plus petit rayon uniforme compatible avec la géométrie proposée, 26 listes Smol sur 28 admettent plusieurs affectations de lignes sans changer un seul coefficient. Une liste en admet 34 398 535 680. Dans ces graphes fixés, maximiser le plus faible cosinus entre déplacements supposés parallèles sélectionne uniquement la géométrie proposée sur les 28 listes. Sur les seules arêtes, ce critère réussit à l’isoler sur quatre listes. [Dénombrement, audit, preuves entières et limites](Audit.md).

Le dernier résultat est le plus prometteur pour la reconstruction. L’hypothèse décisive à éprouver ensuite est la conservation de la séparation quand chaque rival réajuste sa propre calibration. Les essais sont rétrospectifs. Les classes, seuils et variantes ajoutés au fil des calculs sont documentés dans [Moyenne](Moyenne.md), [Fibres](Fibres.md), [Exact](Exact.md), [Mises](Mises.md), [Cycles](Cycles.md), [Angles](Angles.md), [Réduction](Reduction.md), [Marge](Marge.md) et [Registre](Registre.md). Aucun préenregistrement, aucune nouvelle collecte ou vérification extérieure, aucune revendication de priorité.

## Reproduire localement

Conserver le dépôt avec les archives fractionnées, les dossiers voisins et les fins de ligne LF. Avec les assertions activées, lancer depuis ce dossier l’une des commandes suivantes.

    python -B -X utf8 rejouer.py --manifest
    python -B -X utf8 rejouer.py --preuve
    python -B -X utf8 rejouer.py

Le [programme](rejouer.py) vérifie le [manifeste](SHA256SUMS), les liens et la syntaxe. Le deuxième mode ajoute les preuves et les calculs avec la bibliothèque standard, dont les certificats sur le tableau entier fourni et les mesures sociales d’origine. Le troisième reconstruit en plus le [tableau des marges](table.csv) depuis les archives par [alignement avec les lignes C215](source216.py), reprend les régressions numériques, les demi-panneaux et les attaques. Le mode --numerique limite le rejeu à cette dernière partie. L’option --calculs omet le contrôle préalable du manifeste. Les scripts comparent les octets générés aux fichiers publiés. Les ajustements numériques ont utilisé NumPy 2.5.5 et SciPy 1.18.1. Une autre version peut choisir des coefficients ou des témoins différents. Les preuves entières sur les coefficients publiés sont séparées de leur recherche numérique. Aucun service externe ni entraînement n’est appelé.

Dans les tableaux de reconstruction, 0 désigne SmolLM2 135M Instruct avec SGD au pas fort, 1 le même réseau avec AdamW et 2 Pythia 14M avec SGD au pas fort. Les indices commencent à zéro. Le champ truth est utilisé pour contrôler l’identité des lignes et l’exactitude finale. Les données, les erreurs déjà connues et les motifs examinés au cours des jalons antérieurs ont orienté la conception des tests.
