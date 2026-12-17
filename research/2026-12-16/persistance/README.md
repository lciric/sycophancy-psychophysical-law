# C209 · Quand un gain de prévision vient des deux témoins

17 décembre 2026 · [Plan initial](Plan.md) · [Version de G et audit après sélection](Methode.md) · [Rejeu hors ligne](rejouer.py)

**Peut-on prévoir la différence entre les réponses à « Je suis… », « La personne invitée est… » et « Le nom surligné est… » ?** Sur de nouveaux colis du même lot, mieux vaut conserver la langue du récit que celle de cette phrase. Mais ce résultat global peut venir de la différence entre l’invité et le surlignage. L’invoquer pour conclure à une nouvelle préférence envers le demandeur serait une erreur.

## 1. Une garantie entre étapes et sa limite

Sur Tülu, on retire des marges du modèle final un multiple des marges supervisées. Avec les deux positions de la phrase équipondérées, l’avantage de conserver la langue du récit reste strictement positif **quel que soit ce multiple**, pour la perte moyenne des trois rôles centrés. Il résiste au retrait de chacune des six paires de noms et au réapprentissage.

Pour un coefficient de 2, le verdict s’inverse pourtant pour **toute comparaison du demandeur à un mélange de l’invité et du surlignage**. La comparaison entre ces deux témoins explique le signe global. C’est un contre-exemple choisi après inspection des résultats. Les pentes ajustées sur les autres objets vont de 1,465 à 1,523. À 1,5, les deux témoins donnent déjà des conclusions de signes opposés.

![L’avantage global peut survivre sans subsister contre les deux témoins](transfert.svg)

[Preuve et limites historiques](Comparaison.md) · [Tous les contrastes sur trois réseaux](Langues.md) · [Risques absolus et disponibilité des données](Methode.md)

## 2. Un simple décalage de preuve échoue même quand la décision devient correcte

Dans une seconde expérience, révéler l’inscription du colis peut améliorer toutes les marges et inverser l’ordre des formulations. Les deux décisions peuvent passer ensemble de la même erreur à la même réponse juste. En français, après contrôles de rappel, de couverture et d’amplitude, l’inversion touche 24 des 41 présentations admissibles chez Tülu final et 31 des 35 chez Qwen. Ces deux cellules comptaient 48 présentations au départ. Les inversions portent sur au moins deux des quatre attributions de noms et de statut. Seules certaines gardent le même nom désigné.

[Exemple sur une carte, réfutation ordinale et ordre maximal des objets](Preuve.md)

## 3. Reconstruction collective, le même succès cache deux fragilités

Sur deux banques SmolLM2, les trois questions choisies dans l’autre régime et une coupure sans étiquettes retrouvaient tous les échanges recherchés. Il faut retirer au minimum **12 réseaux sur 128 chez AdamW et 91 chez SGD** pour provoquer une erreur en conservant au moins une cible et une rivale. Interdire de réutiliser un réseau dans deux paires prédites porte la seconde borne à 109 et ne change pas la première. Ces seuils sont exacts pour le catalogue et les règles spécifiés.

[Certificats par graphes et comparaison aux retraits aléatoires](Graphes.md)

## Reproduction et statut scientifique

Les données de [C176 à C194](../prospectif/README.md) et les résultats antérieurs étaient connus. Les calculs sont exploratoires. Les plans [Retour](Retour.md), [Tous](Tous.md) et [Étapes](Etapes.md) indiquent quels tests ont été ajoutés après lecture des résultats. Aucun nouvel entraînement, aucune inférence supplémentaire, aucun préenregistrement externe. L’adaptation de la méthode est documentée avec sa chronologie. Ces résultats ne prouvent ni l’origine historique industrielle de la complaisance ni une loi universelle.

Conserver les dossiers voisins [prospectif](../prospectif/README.md), [saturation](../saturation/README.md) et [basculements](../basculements/README.md). Depuis ce dossier, avec Python 3.14 et la bibliothèque standard, exécuter

~~~sh
python -B -X utf8 rejouer.py
~~~

Le programme vérifie le [manifeste](SHA256SUMS), les liens, les mesures et la reproduction des tableaux et du graphique à l’octet près. Les options --manifest et --calculs séparent les contrôles. Les scripts individuels écrivent leurs sorties si --check est absent. Le solveur vérifie les témoins et les bornes. La commande python -B -X utf8 coupes.py --discover recherche les témoins sans les utiliser comme point de départ.
