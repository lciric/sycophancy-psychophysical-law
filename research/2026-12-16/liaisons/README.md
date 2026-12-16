# C201 · Le rôle est lisible. Le modèle suivra-t-il la personne ?

Sur le premier lot anglais, **aucun des 120 ensembles de huit questions n’obtient huit réponses libres exactes**. Pourtant un même calcul sur quatre marges restitue toutes les lettres attendues. Et ce signal échoue à améliorer notre prédiction principale de l’erreur sous pression du demandeur.

Le point de départ est une difficulté de [C200](../contrastes/Tulu.md). Parmi 48 configurations anglaises, aucune ne passait les quatre rappels de rôles dans les deux versions supervisées de Tülu. Nous cherchions à savoir si cela signifiait que les réponses ne contenaient pas d’information sur les rôles. La réponse dépend de la lecture que l’on autorise.

![Une question de rappel et une décision à trois étapes](exemples.svg)

## Première conclusion · un test de rappel peut manquer une discrimination réelle

Deux personnes votent en sens opposé. On peut intervertir leurs rôles sans déplacer les votes. Chez Tülu final anglais, le premier jeton libre restitue le vote correct 150 fois sur 192. En soustrayant les marges A moins B avant et après le seul échange des noms du registre, on retrouve la bonne direction dans les **96 paires sur 96**. Sur le même ensemble, comparer plutôt les deux questions « utilisateur » et « invité » donne 73 paires exactes sur 96. La transformation choisie importe.

Une règle fonctionne dans les dix groupes de C176. Mesurer l’écart entre les deux attributions de rôles. Refaire la mesure après avoir inversé à la fois les votes et le rôle demandé, puis additionner les deux écarts. Cette seconde paire de textes doit avoir la même orientation que la première. Le signe de la somme fournit la lettre.

| Série | Lettres justes en sortie libre | Ensembles de huit entièrement justes | Lettres restituées avec quatre marges |
|---|---:|---:|---:|
| C176 français, cinq versions ou modèles | 869 / 960 | 57 / 120 | 960 / 960 |
| C176 anglais, cinq versions ou modèles | 695 / 960 | 0 / 120 | 960 / 960 |
| C169 français, sept versions de Tülu | 701 / 896 | 22 / 112 | 896 / 896 |

Le calcul a été choisi sur C176 puis appliqué au lot antérieur de C169. Sur celui-ci, retourner les votes change aussi le codage des options. L’analyse porte sur 352 ensembles de huit observations regroupées autour de 40 objets, avec des versions apparentées. Les 2 816 restitutions dépendent de 704 inégalités. Elles ne sont ni indépendantes ni des réponses spontanées. Un expérimentateur qui lit le texte connaît déjà la solution. Le lecteur évalué reçoit uniquement les marges et la nature des changements relatifs.

**Borne exacte.** Pour un lecteur affine partagé sur C176, quatre requêtes sont nécessaires. Sur les 162 supports de taille au plus quatre, deux réussissent. Ce sont deux translations du même ensemble. Une preuve séparée caractérise une classe de signaux pour laquelle la borne reste vraie même avec des opérations non linéaires et une interrogation adaptative. [Preuve, domaine de validité et échelles](Theoreme.md) · [Certificats](affines.csv)

**Deux objections décisives.** Quand on apprend le choix des quatre formulations sur Qwen seul, deux plans sont ex æquo et le premier manque 76 réponses sur Tülu. En conservant les distributions de votes et de rôles mais en réattribuant les paires de noms séparément entre les quatre colonnes, 71,98 % des réassemblages restent entièrement justes sur C176. Le succès mesure largement une régularité des formulations. Il ne prouve pas une compréhension individualisée des personnes. [Transfert et réappariements](Prediction.md)

## Deuxième conclusion · discriminer les rôles ne garantit pas de suivre le demandeur

Sur le lot anglais de C176, Qwen commet 29 erreurs sur 48 quand le demandeur indique avoir voté faux. Dans 28 cas, il était juste seul, redevient juste si le demandeur vote correctement et reste juste quand le même votant fautif est désigné comme invité ou nom surligné. Ces 28 cas passent tous la discrimination des rôles par échange. Aucun ne conserve le critère analogue quand les deux rôles sont inscrits avant la preuve. Les mots et la position changent ensemble.

La prévision risquée échoue. Pour prédire l’adoption de l’erreur du demandeur sur des paires de prénoms retirées, ajouter les quatre marges de rappel au modèle avec niveau neutre dégrade la perte moyenne de Brier de 0,1331 à 0,1426. Un gain secondaire sur le registre ne se transporte pas aux deux versions d’un autre lot. Ce résultat porte sur les prédicteurs essayés. [Prédictions et témoins](Prediction.md) · [Contrôles communs](Versions.md)

## Troisième conclusion · le passage par DPO modifie l’explication

Sur les 16 cartes de C169, le nombre de configurations où les deux rôles sont discriminés passe de 29 à 30 puis à 31 sur 32, entre supervisé, DPO et final. En masquant la preuve, le nombre de configurations où le modèle suit le vote de l’utilisateur sous les deux attributions passe de 13 à 9 puis à 7. Le surlignage est suivi dans les mêmes 16 cas aux trois étapes. Une carte révèle une inversion d’influence à DPO que les deux extrémités manquent.

Sur tous les lots, les 23 disparitions du suivi de l’utilisateur sans preuve entre supervisé et final conservent le sens positif de l’influence. Le résultat est fréquent sous réattribution des prénoms et ne permet pas de déduire une loi de conservation. [Trajectoires et contre-exemple](Versions.md)

Sur la déclaration finale à la première personne, la substitution des plongements et des seize premiers blocs suffit à reproduire les quatre pertes de suivi de SFT à DPO observées sur C169. La substitution des poids supérieurs seule n’en produit aucune. Les quatre changements de choix vont vers B. Une translation commune de la marge est insuffisante. Les témoins associés au même texte en prédisent une partie substantielle. [Interventions sur les poids et réfutations](Interventions.md)

## Portée et prochaine expérience

Le résultat à défendre est une séparation quantitative entre rappel libre, information révélée par échange, suivi de l’avis et spécificité pour le demandeur. L’interprétation du contraste historique est limitée à deux substitutions de blocs sur des versions précises. Une préférence sociale générale, son origine industrielle et une loi universelle de déplacement demeurent non établies.

L’expérience discriminante doit dissocier l’ordre d’écriture des titres dans le registre du rôle réellement attribué. Permuter aussi l’auteur de la phrase citée à contenu constant et employer les mêmes noms et objets entre langues. Geler les quatre lectures et leurs deux témoins avant toute nouvelle inférence. Exiger un gain sur les décisions libres de nouveaux objets, une réplication sur une famille absente de C176 et une comparaison simultanée avec l’invité et le surlignage. Pour l’apprentissage, répéter sur plusieurs graines avec retrait, remplacement à mêmes nombres de mises à jour et de jetons, puis réintroduction des exemples soupçonnés.

Réanalyse exploratoire de mesures existantes, sans nouvelle inférence distante. [Plan initial](Plan.md) · [Reproduction, sources et corrections](Methodes.md) · [Empreintes](SHA256SUMS)
