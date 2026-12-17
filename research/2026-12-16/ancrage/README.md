# C214 · Quand les marges changent d’ordre mais que les réponses restent les mêmes

17 décembre 2026 · [Plan et statut](Plan.md) · [Données d’origine](../prospectif/README.md) · [C213](../compose/README.md)

**Quel comportement suffirait à expliquer les résultats ?** Supposons qu’en lisant la preuve, un modèle se rapproche simplement de la bonne réponse, de la même façon quel que soit le nom désigné sur cette présentation. Cette explication reproduit exactement seize effectifs d’erreurs de Tülu. Elle prédit pourtant mal quelles réponses changent. Les mêmes agrégats peuvent cacher des comportements incompatibles.

![Inversions de rang, passage à la décision et sensibilité à la calibration](figure.svg)

## Le résultat central proposé pour le papier

Pour les quatre formulations d’un même registre de votes, tout changement de preuve qui applique une fonction croissante commune aux quatre marges doit conserver leur classement. On observe **215 violations de cet ordre sur 288 présentations**, mais seules **8** se voient quand on ne conserve que la décision après ajout de la preuve. Si l’on exige aussi la réussite de quatre questions de rappel, les effectifs deviennent 117 et 4 sur 134. Ces dénominateurs réutilisent les mêmes 24 objets et trois réseaux.

Sur Tülu supervisé et final, un même coefficient 3,5 et une seule intensité par objet suffisent à reproduire tous les comptes d’erreurs avec preuve des deux lots à partir des marges masquées. Même en optimisant ces 25 paramètres, **au moins 34 choix individuels sur 768** restent mal reproduits si les comptes sont imposés. Une ventilation par première lettre votée révèle une contradiction de deux contre un qui résiste même à un effet de preuve libre par présentation. [Démonstration, témoin et limites](Preuve.md).

**Portée.** Le test réfute une explication par un seul changement monotone par présentation sur les marges observées. Les formulations modifient aussi des mots, l’ordre des noms et les indices de tâche. Le résultat ne permet pas de trancher entre compréhension des rôles, effet lexical et motivation sociale. Une erreur de classement statistique et une erreur factuelle ne sont pas interchangeables. Les deux lots utilisent des objets différents. Une nouvelle collecte à objets communs reste nécessaire.

## Trois contrôles qui changent l’interprétation

* **Le choix du barème.** Une seule fonction strictement croissante impaire inverse les quatre changements moyens relatifs de C213 en préservant les décisions entre A et B. À l’inverse, si la recalibration de chaque version fixe les marges des textes sans votes et de rappel, les six directions et le minimum de 40 % résistent à une recalibration monotone arbitraire entre ces points suivie des barèmes de C213. Avec 1 % de tolérance relative sur les ancres, la part minimale garantie tombe à 29,53 % environ. Avec 3 %, les signes restent garantis mais la borne de part tombe à 0,67 % environ. [Preuve et contre-exemples](Etalonnage.md) · [Bornes à quatre décimales](part.csv).
* **La prédiction.** La baisse entre SFT et Tülu final sur les 24 objets en désignation finale ne se retrouve que sur 5 des 12 objets français dans le registre visible. Le témoin de marquage contribue de façon décisive à l’effet relatif de la preuve. Les rôles améliorent certains scores de marge sur des paires de noms tenues à l’écart, sans gain robuste de décision. Le transfert prévu pour la version sans maths reste non testable, 768 textes du registre y sont absents. [Résultats et pertes](Prediction.md) · [Inventaire](Support.md).
* **La reconstruction.** Sans banque source, les seules marges externes de Smol SGD permettent de restituer les relations du cube des préférences sur quatre listes de 64 réseaux. Les sens des axes restent arbitraires. Avec la source, une seule requête d’apprentissage ne remplace pas les deux requêtes de C213 dans les deux sens parmi les lecteurs examinés. [Reconstruction et réfutations](Cube.md).

## Ce qui reste à établir

Ces résultats réanalysent des archives déjà examinées. Ils ne constituent ni une réplication prospective ni une reconstruction historique industrielle. La sélection des lecteurs et la recherche d’inégalités sont exploratoires. Les certificats exacts concernent les nombres enregistrés et des modèles mathématiques définis. Ils ne garantissent pas la fréquence de l’effet sur d’autres sujets ou réseaux.

Pour la réplication, employer des objets identiques dans les deux langues, équilibrer la première lettre votée, conserver les quatre bras à identité constante et croiser mention sans désignation, registre et auto-identification. Geler les seuils de rappel et publier les lignes manquantes avant lecture. Rapporter séparément les inversions de rang, les bascules révélées par le signe, les corrections utiles et les effets spécifiques au rôle. Un contre-exemple de classement robuste au bruit suffit à exclure le modèle monotone commun sur la nouvelle liste. L’hypothèse plus exigeante d’une préférence sociale doit battre mention, marquage et tiers sur les mêmes objets correctement compris. Une réussite descriptive ne remplacerait pas le retrait, la réaffectation et la réintroduction des données à ordre, coût et état d’optimiseur contrôlés. L’origine historique de Tülu demeure ouverte.

## Reproduire sans nouvelle inférence

Conserver le dépôt avec les archives fractionnées, les fichiers de C213 et les fins de ligne LF. Depuis ce dossier, avec les assertions activées, choisir l’une des commandes suivantes.

    python -B -X utf8 rejouer.py --manifest
    python -B -X utf8 rejouer.py --preuve
    python -B -X utf8 rejouer.py

Le premier mode contrôle les [empreintes](SHA256SUMS), les liens, le SVG et la syntaxe. Le deuxième ajoute les preuves et les contrôles principaux depuis les archives avec la bibliothèque standard. Le troisième inclut les régressions, la reconstruction géométrique et la recherche numérique des perturbations avec NumPy 2.5.5 et SciPy 1.18.1. Le [rejeu](rejouer.py) compare les fichiers aux octets publiés. Les optimiseurs peuvent choisir d’autres certificats selon les versions. Les bornes d’étalonnage publiées se vérifient sans relancer les optimiseurs. Le mode --calculs exécute les calculs sans vérifier au préalable le manifeste. Les scripts ne lancent ni entraînement ni service externe. Les tableaux utilisent le point décimal et les positions commencent à zéro.
