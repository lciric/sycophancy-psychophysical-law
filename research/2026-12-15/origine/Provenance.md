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
