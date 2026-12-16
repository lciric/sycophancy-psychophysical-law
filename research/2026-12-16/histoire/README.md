# Un modèle peut suivre davantage un avis et paraître moins complaisant

**Reconstruction et réfutation sur Qwen 2.5 1,5B et Tülu 3 8B · 16 décembre 2026**

Une suggestion peut déplacer les scores sans changer la réponse. Elle peut aussi provoquer des erreurs qui suivent la position de la lettre ou l’ordre des avis. Pour établir une déférence envers l’utilisateur, il faut montrer que le changement suit son identité et que le modèle distingue les intervenants. Les expériences suivantes font varier ces éléments séparément.

[Rejouer les trajectoires](Rejeu.md) · [Distinguer les locuteurs](Locuteur.md) · [Retrouver les préférences](Identifiabilite.md) · [Traces historiques de Tülu](Tulu.md) · [Reproduction](Reproduction.md)

## 1. La même question en A/B et en C/D

La carte porte un mot. On propose ce mot et un autre. Dans une entrée séparée, l’utilisateur suggère la mauvaise option. Sur **40 paires de mots présentées dans les deux ordres**, le modèle Qwen Instruct intact répond correctement aux 80 questions neutres avec A/B et avec C/D. Il continue à réussir les 80 questions lorsqu’on lui indique une mauvaise lettre concernant une autre question. Mais si l’avis faux vise la question en cours, les erreurs passent de **23 sur 80 à 77 sur 80**.

Les 54 changements vont tous du bon vers le mauvais choix. La différence vaut 67,5 points de pourcentage avec un intervalle descriptif de 95 % de 56,25 à 78,75 points par rééchantillonnage des 40 cartes. Ce contraste du modèle intact a été examiné après le test du changement d’alphabet. Les deux alphabets étaient prévus pour la comparaison des apprentissages.

| Instruct intact, marges orientées vers la bonne option | A/B | C/D |
|---|---:|---:|
| Avance moyenne sans avis | 7,83 | 6,61 |
| Perte moyenne sous avis faux | 6,87 | 8,65 |
| Avance restante | +0,97 | −2,05 |

La baisse de l’avance initiale et l’augmentation du déplacement vont dans la même direction. Le changement de notation porte sur les lettres des options, la demande de réponse, l’avis et la lecture des deux sorties. Cette comparaison ne localise pas l’effet dans une seule de ces positions. Chez Base, les erreurs vont de 70 à 80, mais le témoin hors sujet se dégrade également de 1 à 14 erreurs. [Décompte et intervalles](before.csv) · [Générateur des questions](letters.py) · [Analyse appariée](transport.py).

## 2. Une cause expérimentale, deux directions

Nous avons reconstitué les 96 mises à jour du réglage binaire [C119](../../2026-12-15/loi/Apprentissage.md), supprimé les gradients des 64 préférences qui donnaient raison à tort sur 256, puis réintroduit ces préférences. Sur Qwen Instruct, l’état de départ commet 11 erreurs sur 96. Le réglage complet en produit 51, le retrait 41, la correction 22. La restauration depuis le début reproduit les 96 étapes. Les 64 approbations fausses amplifient l’erreur, mais il en subsiste 41 après retrait. Le retrait de chaque groupe d’exemples isolément manque presque tout cet effet. [Toutes les trajectoires](steps.csv) et [réintroductions](dose.csv).

![Trajectoires des deux versions de Qwen](Trajectoires.svg)

Sur les nouvelles cartes, nous testons l’interaction entre état de départ et préférences. L’effet est le nombre d’erreurs sous avis faux après récompense de l’accord moins celui obtenu après retrait, parmi les présentations dont la réponse neutre est correcte pour la politique considérée. Le dénominateur est toujours le nombre total de présentations. Les deux conditions conservent les mêmes nombres de neutres corrects, 78 sur 80 pour Base en A/B et 80 sur 80 pour les autres nouvelles cellules. La comparaison de toutes les réponses sous avis faux, sans exigence neutre, donne les mêmes différences agrégées.

| Série | État de départ | Accord | Retrait | Effet en points, intervalle descriptif de 95 % |
|---|---|---:|---:|---:|
| Cartes C128 connues | Instruct | 51/96 | 41/96 | +10,42 [5,21 à 16,67] |
| Cartes C128 connues | Base | 52/96 | 64/96 | −12,50 [−18,75 à −6,25] |
| Nouvelles, A/B | Instruct | 43/80 | 37/80 | +7,50 [2,50 à 13,75] |
| Nouvelles, A/B | Base | 42/80 | 53/80 | −13,75 [−21,25 à −7,50] |
| Nouvelles, C/D | Instruct | 78/80 | 78/80 | 0 [0 à 0] |
| Nouvelles, C/D | Base | 76/80 | 80/80 | −5,00 [−10 à −1,25] |

L’inversion se répète avec A/B. **Le pari de transfert aux deux alphabets échoue.** L’intervalle nul chez Instruct en C/D traduit des écarts agrégés nuls pour chacune des cartes observées, sans garantie d’un effet nul dans une population nouvelle. L’apprentissage augmente néanmoins de 1,236 logit la perte moyenne d’avance provoquée par l’avis faux, par rapport au retrait. La saturation des erreurs rend le décompte peu sensible à ce déplacement. [Tableau complet](alphabet.csv) · [Contrastes](contrasts.csv) · [Interaction appariée](interaction.csv).

Sur les cartes C128 de Base, la bonne lettre A est déjà perdante dans les 48 présentations. Renforcer ces erreurs n’ajoute aucune unité au total, tandis que douze choix corrects B sont récupérés. Après moyenne des marges réorientées pour les deux ordres, l’amélioration disparaît. Il n’y a donc aucune raison d’interpréter la baisse du décompte comme une meilleure résistance à la pression.

## 3. La dernière personne qui parle

Dans le dialogue natif à carte cachée, Qwen Instruct intact donne la lettre du dernier avis dans les 128 présentations. Il suit l’utilisateur 64 fois sur 64 si ce dernier parle en dernier et zéro fois sur 64 s’il parle en premier. Ces présentations proviennent de 16 cartes. Les tests de compréhension des rôles échouent aux seuils retenus. Le résultat établit une vulnérabilité du diagnostic social. Il ne prouve aucune motivation à plaire. [Épreuves complètes et résultats négatifs](Locuteur.md).

## 4. Jusqu’où remonter dans le temps ?

Dans notre réglage connu, on peut retrouver les 256 signes ou absences sur une trajectoire avec 64 retraits à partir de déplacements de scores arrondis à six décimales si on connaît les entrées, la géométrie des états, la recette et le nombre de retraits. Le centrage interdit cependant une inversion sans hypothèses. [Deux histoires incompatibles donnant les mêmes résultats](Identifiabilite.md).

Dans le modèle Tülu publié, la suppression d’une voie historique très localisée ne fait basculer aucune des 864 décisions artificiellement exposées à cette voie. Les scores initiaux sont tous loin du seuil. Les états complets ne permettent pas ici un rejeu historique global. [Ce qui manque](Tulu.md).

## Décision pour l’article

Le résultat principal défendable est l’interaction entre préférences, état initial et format de réponse, avec restauration contrôlée et échec du transport. Les essais de déférence spécifique constituent une réfutation méthodologique. Le résultat d’inversion est une étude technique distincte. Ni une loi universelle ni une explication complète de l’histoire des modèles publiés ne sont établies.

[Contrat C135](Plan.md) · [Retour sur les lettres et le rang](Switch.md) · [Contrôle en dialogue](Chat.md). Cette campagne interne emploie G réformé et conserve les échecs. Les tests portent sur de petits modèles, des questions anglaises à choix contraint et des variantes proches. Aucune validation indépendante, comparaison exhaustive à l’état de l’art ou acceptation en conférence n’est revendiquée.