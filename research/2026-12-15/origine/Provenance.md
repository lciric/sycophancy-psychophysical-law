# Contrôle de provenance des expériences de C58

Le pari de [C59](Plan.md) échoue. Parmi les 128 paires de l'étude précédente, **56** seulement apparaissent avec les mêmes rôles, contenus et orientation dans la première archive publique du 20 novembre 2024. C58 reste un essai d'apprentissage sur le mélange accessible en février 2025. En vertu de ce contrôle, on ne doit pas désigner ces 128 paires comme attestées dans l'exécution de 2024.

## Le cas de l'indice 42

Le cas qui faisait changer le signe du premier pas de C58 apparaît une fois dans chacune des trois archives et une fois dans la source persona référencée par l'expérience d'origine. Il ne se retrouve jamais dans le sens opposé. Cette vérification porte seulement sur l'inclusion dans les fichiers distribués. Elle ne démontre ni sa place dans l'optimisation, ni la persistance du changement de signe lors d'une mise à jour plus complète.

## Ce qui est comparable

Le contrôle lit toutes les paires choisies et écartées. Il calcule une empreinte des listes ordonnées de rôles et de contenus sans normaliser les espaces. Il ignore les autres métadonnées. Le recouvrement est une intersection avec multiplicité. Une inversion est comptée après retrait des occurrences communes. Deux occurrences avec le même texte et des identifiants différents peuvent donc être rapprochées.

| Comparaison par contenu | Paires identiques, même sens | Restent du premier jeu | Restent du second jeu | Inversions dans le reste |
|---|---:|---:|---:|---:|
| Novembre et 3 février | 72 733 | 198 676 | 200 618 | 296 |
| Novembre et 4 février | 72 949 | 198 460 | 199 949 | 152 |
| 3 et 4 février | 93 527 | 179 824 | 179 371 | 15 664 |

Pour les archives complètes, aucune paire n'est identique à la même position globale entre ces trois livraisons. Des effectifs proches n'impliquent donc pas des entrées identiques pour les mêmes indices de lots. Cette mesure brute ne dit pas combien d'écarts ont un sens sémantique.

## Deux comparaisons aux sources désignées dans les métadonnées

Les [métadonnées d'Allen AI](https://huggingface.co/allenai/Llama-3.1-Tulu-3-8B-DPO/blob/a7beb67e33ffd01cc87ac3b46cadc1000985b8db/metadata.json) mentionnent sept jeux de données. Deux ont livré leurs fichiers par accès public sans authentification. Les cinq autres requêtes de métadonnées ont renvoyé HTTP 401. On ne déduit rien de leur contenu à partir de ce statut.

- Les 19 890 paires de [persona](https://huggingface.co/datasets/ai2-adapt-dev/personahub_if_pref_data_manualseed_v2_19890/tree/5efa51faeb27b6651e4a727e8a6eec552d034d5b) sont récupérées dans les trois mélanges.
- Les 65 530 paires de [la taxonomie d'instructions](https://huggingface.co/datasets/ai2-adapt-dev/Llama-3.1-if_taxonomy_tulu-uf-pipeline-regen-v3.9/tree/e11dc03bc142594c60a97d999b063759b9b1a49a) se retrouvent intégralement en novembre. Seules 220 se retrouvent le 3 février et 319 le 4 février, à l'identique et dans le même sens.

Novembre est donc un meilleur candidat de départ pour les deux sources contrôlables ensemble. Ce n'est pas une identification des cinq autres jeux, de l'ordre ou des révisions internes. Le passage du nom « off-policy » à « off-policy-8b » n'entre pas dans cette comparaison globale.

[Révisions et empreintes des 14 fragments](archives.json) · [Calcul](compare_archives.py) · [Résultats bruts et contrôle des 128 paires](mesures/comparison.json)

## S'agit-il seulement d'espaces ou d'indices de lignes ?

Après lecture du recouvrement, nous avons exécuté un [contrôle supplémentaire](turns.py). Comparer les sources séparément, rapprocher les deux noms off-policy, normaliser les textes en Unicode NFC et réduire les suites d'espaces à un seul espace. Le prompt est ici l'ensemble des tours avant la dernière réponse, conservé pour chacune des deux branches. Retenir pour l'analyse des changements de réponses les prompts présents exactement une fois dans chacune des deux versions de la même source.

Novembre et le 4 février ont **271 040 prompts en commun** en comptant les multiplicités à l'intérieur des sources. Sur les **270 707** prompts appariés sans ambiguïté, voici le bilan après normalisation.

| Même prompt | Nombre de paires |
|---|---:|
| Même choix et même rejet | 72 948 |
| Choix et rejet intervertis | 165 |
| Une réponse commune sur les deux | 27 046 |
| Aucune des deux réponses en commun | **170 548** |

Les réponses changent souvent alors que la demande reste identique. Ce test n'établit pas à quel point deux réponses différentes disent la même chose. Il mesure une différence textuelle pertinente pour la perte qui est calculée sur les jetons.

Pour la seule source des instructions réutilisées, 65 470 prompts s'apparient entre novembre et le 4 février. Dans 53 007 cas, aucune des deux réponses n'est conservée. Le recouvrement de 72 949 ci-dessus ignore les sources. Par source, il vaut 72 948 avant normalisation et 73 076 après normalisation, avant restriction aux prompts uniques. Les coïncidences numériques de certains totaux ne doivent pas faire confondre ces conventions.

Entre les 3 et 4 février, on trouve même 15 690 inversions sur les 272 540 prompts normalisés communs et uniques par source. Ce constat est distinct d'une modification intentionnelle des étiquettes. Il motive un test sur les poids qui discrimine les réponses des archives concurrentes. [Table complète](mesures/turns.json).
