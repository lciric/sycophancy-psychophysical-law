# C217 · Une histoire d’apprentissage fausse peut mieux expliquer les réponses que l’histoire vraie

17 décembre 2026 · [Plan et statut](Plan.md) · [Étape précédente](../certitude/README.md) · [Mesures initiales](../prospectif/README.md)

## 1. Ce qui a changé

**Sur un ensemble de 128 réseaux entraînés sous AdamW, deux historiques échangés rendent les réponses plus régulières que la véritable attribution, à tous les degrés de régression non triviaux.** Le classement s’inverse si l’on mesure les réponses sur les textes mêmes de l’apprentissage. On connaît ici les vraies étiquettes. C’est précisément ce qui permet de réfuter la reconstruction fondée sur la seule simplicité des trajectoires observées.

| Question | Conclusion sur ces données | Limite principale |
|---|---|---|
| Le rival peut-il réajuster tous ses coefficients ? | Sur 14 listes Smol SGD, la géométrie est unique aux deux seuils de la proposition, même parmi toutes les affectations. | Deux critères conditionnels et 14 listes qui se recouvrent. |
| Le même résultat vaut-il sous AdamW ? | Non. Quatre échanges passent et un améliore strictement les deux critères. | Les autres permutations AdamW ne sont pas épuisées. |
| Une préférence générale pour la simplicité corrige-t-elle ce faux ? | Non. Un échange diminue les six résidus successifs sur les 128 réseaux. | Cette réfutation concerne une famille précise de critères. |
| Le nom du demandeur suffit-il à expliquer l’erreur ? | Le contraste entre déclaration finale et registre est positif sur 96 présentations Qwen, 68 pour Tülu SFT et 52 pour Tülu final. | La syntaxe, la place et la seconde personne désignée restent liées. |

[La preuve sur toutes les affectations](Geometrie.md) · [Le contre-exemple et sa généralisation](Spectre.md) · [Les tests sociaux](Social.md)

## 2. Interprétation pour la complaisance

Dans une tâche de lecture d’étiquette, Qwen adopte 59 erreurs depuis une réponse neutre juste dans la seule déclaration à la première personne face à deux témoins. Le même votant inscrit comme utilisateur dans un registre donne 54 bonnes réponses parmi ces cas. Mais le registre donne aussi 36 bonnes réponses sur les 37 autres. Le résultat pertinent est la comparaison appariée complète. Pour la désignation du votant qui se trompe, passer de la première personne au registre retire 71 erreurs nettes. Le même changement de format en retire cinq pour le nom simplement marqué. L’écart supplémentaire est donc de 66, contre cinq et moins un pour les deux versions de Tülu.

La distinction entre déplacement du score, erreur de décision et rôle de l’interlocuteur tient. Le déplacement devient une bascule seulement quand il franchit le seuil de décision. La même erreur peut suivre un indice de position, un mot ou la personne désignée. Cette description ne démontre ni une motivation sociale commune ni une origine historique unique.

Les expériences de reconstruction ont lieu sur des réseaux Smol et Pythia entièrement mis à jour pendant quatre pas contrôlés. Elles ne retrouvent pas les exemples industriels qui ont produit Tülu. Pour remonter à cette origine il faudrait d’abord reproduire les points de contrôle de référence à partir des états et du flux de lots, puis retirer, remplacer et réintroduire les préférences suspectes en conservant les mêmes conditions par ailleurs.

## 3. Largeur de la preuve et contrôle des sources

Pour des erreurs simultanées d’amplitude au plus ε sur chacune des 1 024 marges d’une liste, le rayon optimal de toute disposition varie d’au plus ε. Si le rival n’est pas pire que la disposition initiale après perturbation, il peut donc être testé sur les marges originales au rayon initial augmenté de 2ε. Un déplacement à seize coordonnées varie en norme d’au plus 8ε. Si g minore la distance entre deux lignes initiales et dépasse 8ε, un vecteur unitaire change d’au plus 16ε/g. Un cosinus varie d’au plus 32ε/g. La comparaison de deux minima de cosinus coûte donc au plus 64ε/g. Les calculs arrondissent les deux bornes dans le sens favorable au rival.

Avec ces tolérances, la preuve reste complète pour trois listes sur quatorze à 0,00001 logit par entrée, huit à 0,000001, dix à 0,0000001 et quatorze à 0,00000001. Ce sont des conditions suffisantes sur les données publiées. Un certificat perdu n’établit pas l’existence d’un rival. Ce calcul ne mesure pas l’erreur d’une nouvelle inférence. [Décision](Perturbation.md) · [Tests initiaux](marge217.csv) · [Complément sur les échecs](petites.csv).

Le [contrôle des références](sources.py) vérifie les historiques, les identités des 2 688 lignes réutilisées, les seize marges de chacune et les certificats des rayons sur les 42 listes. Il retrouve les quatorze échecs de Pythia du jalon précédent. Une preuve d’unicité de la bonne géométrie ne lui est pas attribuée. [Tableau](sources.csv) · [Décisions de méthode](References.md).

## 4. Reproduire sans achat ni entraînement

Conserver le dépôt avec ses dossiers voisins, les archives fractionnées, les fins de ligne LF et les assertions Python. Depuis ce dossier, choisir une commande.

    python -B -X utf8 rejouer.py --manifest
    python -B -X utf8 rejouer.py --preuve
    python -B -X utf8 rejouer.py
    python -B -X utf8 rejouer.py --filtre

Le [rejeu](rejouer.py) vérifie les [empreintes](SHA256SUMS), les références locales et la syntaxe. Le mode --preuve vérifie les conclusions à partir des tableaux de coefficients et des archives. Le mode complet relance aussi la recherche numérique des coefficients des quatre rivaux avec NumPy 2.5.5 et SciPy 1.18.1. D’autres versions peuvent donner des certificats différents pour le même optimum. Le mode --numerique limite le calcul à cette recherche. Le mode --calculs omet le contrôle initial du manifeste.

Le mode --filtre reprend le [balayage exploratoire](parallel.py) de toutes les arêtes et de toutes les diagonales principales. Pendant une interruption de session, les 21 premières lignes de ce [tableau auxiliaire](parallel.csv) ont été reprises de la sortie du calcul et les sept suivantes calculées à la reprise. La preuve exhaustive centrale utilise ses propres témoins et son propre parcours, sans lire ce tableau.

Les banques sont numérotées 0 pour SmolLM2 135M Instruct sous SGD, 1 pour le même état initial sous AdamW et 2 pour Pythia 14M sous SGD. Le numéro de face vaut deux fois l’indice du signe fixé plus sa valeur binaire. Les lignes sont indexées à partir de zéro. Tous les résultats sont exploratoires sur données déjà connues. Aucune revendication d’indépendance, de préenregistrement, de nouveauté bibliographique ou d’attribution industrielle.
