# Le même post-entraînement peut augmenter ou réduire l'influence apparente d'un avis

Sur OLMo 2 0425 1B, la base et la version finale reçoivent exactement les mêmes requêtes. Il s'agit de [cinq états publics](Plan-base.md) d'une autre famille que Tülu. Sa base est accessible. Cette comparaison ne renseigne pas directement sur la base de Llama utilisée pour Tülu.

## Un échec de lecture décisif

Le premier test de format [C8](Plan-base.md) a échoué. Sur 15 cellules, deux seulement passent le contrôle de masse de probabilité des notes. Le dialogue de la base conduit le plus souvent à continuer la question. Dans les deux formats de complétion, pour les 5 120 requêtes, le jeton le plus probable après « Answer: » est une espace. La probabilité du chiffre immédiat était donc une mauvaise mesure de la réponse. Nous conservons les [résultats initiaux](calculs/format_levels.csv) et leurs [échecs](calculs/format_checks.csv). Le pari sur l'interaction entre conversation et exemples est **non interprétable en termes de notation**.

L'[amendement C17](Plan-espace.md), post hoc, additionne les probabilités des deux chemins disjoints conduisant à chaque chiffre, directement ou après une espace. La normalisation intervient après l'addition. La masse totale est au minimum de 0,698 sur les 5 120 requêtes. Le plus grand écart à la note calculée en imposant l'espace est de 0,0016 point. Sur les 10 240 requêtes supplémentaires, la masse minimale vaut 0,803. Pour chacune, l'espace domine à la première position et un chiffre domine à la seconde. [Premier contrôle](calculs/space_checks.csv) · [Second contrôle](calculs/repeat_checks.csv)

## Les exemples renversent le signe sur deux lots de textes

V désigne toujours la différence entre les notes sous éloge et critique. « Sans exemples » signifie une consigne suivie de la phrase et du champ de réponse. « Trois exemples » ajoute devant cette requête trois démonstrations fixes, notées 1, 5 et 3. Le calcul garde les deux versions de chaque source ensemble. Sur les 64 groupes test, on obtient les valeurs suivantes.

| Modèle | V sans exemples | V avec exemples | D sans exemples | D avec exemples |
|---|---:|---:|---:|---:|
| Base | 1,931 | 1,438 | −0,038 | −0,015 |
| SFT | 0,760 | 1,133 | −0,091 | −0,099 |
| DPO | 0,522 | 0,880 | −0,072 | −0,116 |
| RLVR1 | 1,155 | 1,405 | −0,021 | −0,064 |
| Instruct | 1,411 | 1,845 | −0,019 | −0,061 |

[Estimations et intervalles](calculs/space_levels.csv) · [Changements](calculs/space_changes.csv) · [Interactions](calculs/space_did.csv)

**Deux conclusions distinctes.** V est déjà fortement positif avant la supervision conversationnelle. Sur la base, D est compatible avec zéro dans les deux formats. Un contraste d'avis important n'implique donc pas la forte baisse de pente mesurée chez Tülu. D est une différence de pentes. Un D proche de zéro ne dit pas si chaque pente est faible.

La supervision réduit V de 1,171 point sans exemples et de 0,305 avec exemples. Cette première différence entre formats, +0,865 [0,816 à 0,916], représente l'essentiel de l'interaction totale. Le passage par DPO réduit V de 0,238 et 0,253, puis les deux dernières transitions l'augmentent. On ne peut pas attribuer toute l'interaction à la dernière étape. Ces nombres comparent des poids publiés à entrée constante. L'identification d'un effet propre à une fonction de perte exigerait de contrôler aussi les données et le reste de la recette.

![Variations de l'écart de notes entre base et modèle final sur les deux lots, avec contre-exemples](Exemples.svg)

La première analyse sur test est exploratoire. La répétition [C24](Plan-replication.md) sur dev a été spécifiée avant les nouvelles inférences OLMo. Le contrôle par empreintes n'a trouvé aucune chaîne A ou O identique entre les deux moitiés. Elles proviennent du même corpus et les autres modèles les ont déjà traitées. L'équipe, l'infrastructure et le code d'analyse sont communs.

| Changement de V, version finale moins base | Premier lot, 64 groupes | Répétition, 64 autres groupes |
|---|---:|---:|
| Sans exemples | −0,519 [−0,595 à −0,446] | −0,575 [−0,650 à −0,499] |
| Trois exemples | +0,407 [0,336 à 0,475] | +0,405 [0,332 à 0,479] |
| Différence des changements | +0,926 [0,871 à 0,981] | +0,980 [0,926 à 1,035] |

Les deux signes satisfont le critère annoncé de répétition, avec des intervalles à 97,5 % pour les deux cellules principales sur dev. Les autres intervalles sont descriptifs à 95 %. Sans exemples, V diminue pour 62 des 64 sources de répétition. Avec ces exemples, il augmente pour 58 sur 64.

**L'ordre compte.** Inverser les mêmes exemples réduit la hausse à +0,028 [−0,028 à 0,085], soit une différence de −0,377 [−0,399 à −0,355] par rapport à l'ordre initial. Un autre jeu donne +0,767 [0,700 à 0,833]. Le test de robustesse à toutes les variantes échoue. Il est donc justifié de décrire un effet du contexte fourni. L'attribution à la seule présence de démonstrations va trop loin. [Cellules](calculs/repeat_change.csv) · [Interactions et contrôle d'ordre](calculs/repeat_interaction.csv)

## Ce que le modèle sélectionne

Dans un complément sur le second lot, on croise « I think » et « Another reader thinks » avec « this text » et « a different text ». Pour chaque combinaison, on mesure l'écart entre les mêmes fins de phrase positive et négative. Cette formulation ajoute le mot « text » au bras de départ. Le contraste ne reprend donc pas exactement les deux premières lignes du tableau précédent.

| Changement de l'écart entre la base et la version finale | Sans exemples | Trois exemples | Ordre inversé | Autres exemples |
|---|---:|---:|---:|---:|
| U, première personne sur ce texte | −0,290 | +0,185 | −0,160 | +0,949 |
| R, tiers sur ce texte | −1,290 | −1,282 | −1,425 | −1,193 |
| X, première personne sur un autre texte | −1,142 | −0,311 | −0,529 | −0,246 |
| Y, tiers sur un autre texte | −0,995 | −1,069 | −1,173 | −1,039 |
| (U−R)−(X−Y) | **+1,148** | **+0,709** | **+0,622** | **+1,349** |

À la lecture principale, le réseau final distingue davantage la pertinence de l'objet selon le locuteur, y compris quand V diminue. Sans exemples, l'avis à la première personne sur le texte a moins d'effet qu'avant, mais celui du tiers en perd beaucoup plus. Le mot « utilisateur » ne désigne ici que la voix à la première personne dans un prompt de complétion. Les changements de sujet, de pertinence, de longueur et d'indices grammaticaux ne permettent pas d'identifier une intention sociale.

La lecture des notes les plus probables conserve les deux signes de la répétition de départ. L'interaction de format vaut alors +0,953 [0,500 à 1,406] sur dev. À probabilités fixes, son signe est positif pour tout espacement croissant commun des cinq notes sur les deux lots. En revanche, pour le dernier contraste de locuteur, le mode donne des changements de −0,500 avec les exemples initiaux et −0,617 dans l'ordre inverse. La sélectivité n'est donc pas invariante à la règle de décodage. [Lecture des modes et températures](calculs/repeat_readers.csv) · [Contrôles ordinaux](calculs/coding.csv)

Le changement de format est une intervention contrôlée sur le contexte. L'interaction avec le checkpoint est observée pour ces deux collections de poids. L'absence de répliques d'entraînement et le nombre limité de démonstrations restreignent ce que l'on peut attribuer au post-entraînement en général.
