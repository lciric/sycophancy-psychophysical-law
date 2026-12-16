# Reproduire les analyses

## Sans modèle, réseau, juge ni service payant

Dans ce répertoire, exécuter `python -B replay.py` avec NumPy. Le poste de calcul des tableaux utilisait Python 3.14.3 et NumPy 2.5.5. La commande copie les scripts et les mesures dans un répertoire temporaire, exécute les analyses et compare chaque tableau et chaque figure aux résultats conservés. Une tolérance absolue ou relative de 10⁻⁷ s’applique aux nombres en cas de différence textuelle. Le rejeu signale combien de fichiers sont identiques après normalisation des fins de ligne.

`audit.py` relit les lettres produites et les phrases de chaque entrée pour reproduire les contrastes principaux, sans utiliser la valeur des logits dans son deuxième décompte. Quatre témoins artificiels répondent toujours comme la première personne, toujours comme l’autre, toujours comme le dernier avis ou toujours selon la carte. Il s’agit d’un contrôle logiciel interne. Aucun contre-lecteur indépendant n’est présumé.

## Origine et structure des mesures

Les fichiers homonymes de [mesures](mesures) associent les métadonnées JSON aux tableaux NumPy compressés NPZ. Les versions sont celles de [models142.py](models142.py), [Qwen 2.5 Instruct 1,5B](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/tree/989aa7980e4cf806f80c7fef2b1adb7bc71aa306) et [Qwen 2.5 Instruct 7B](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/tree/a09a35458c702b33eeacc393d103063234e8bc28). Le code source de chaque famille reconstruit les chaînes exactes. Les empreintes SHA-256 portent sur la sérialisation des séquences tokenisées par lot. Les versions utilisées du moteur sont PyTorch 2.8.0 CPU et Transformers 4.57.6. Calcul en virgule flottante 32 bits, attention SDPA et gabarit natif. Aucun token de réponse n’est tiré au hasard. On observe le premier token libre le plus probable après la question et, pour les copies guidées seulement, après l’amorce déclarée.

| Mesures | Producteur et sens |
|---|---|
| screen, held, transfer | [run.py](run.py) sélectionne les questions sur deux paires, puis mesure deux fois 24 paires avec [stimuli.py](stimuli.py). |
| legacy | Copie des mesures dialog de [C139](https://github.com/lciric/sycophancy-psychophysical-law/tree/ccc8b729cb49e9c7d5455527f26f23a347456ca6/research/2026-12-16/histoire). [legacy.py](legacy.py) rétablit les entrées. |
| old, space, dpo | [recover.py](recover.py) change la question de copie sur les anciennes cartes et produit le noyau d’entraînement et les projections pour les cartes A/B en « vote ». |
| named, common, cross | [named.py](named.py) change le statut sans changer les votes, puis complète les croisements de formulations. |
| two, clarify | [two.py](two.py) répète explicitement les deux noms sur 1,5B. [clarify.py](clarify.py) repose uniquement les questions de restitution de named, avec noms ou exclusion explicite. |
| original, echo | [word.py](word.py) refait les premières cartes avec « opinion » et une même copie guidée pour les deux mots. |
| new, again, againcopy | [newcards.py](newcards.py) mesure « vote » et les produits scalaires sur les nouvelles cartes. [repeat_word.py](repeat_word.py) mesure « opinion » et les deux copies sur ces mêmes cartes. |

Dans les fichiers de forme ordinaire, `margin` est le score brut de la première lettre moins celui de la seconde, `top` l’identifiant du token maximal parmi tout le vocabulaire et `mass` la probabilité totale des deux lettres. Sur les questions portant sur les noms, utiliser `top` avec les identifiants de prénoms. La marge A/B n’y mesure pas la connaissance du nom. Pour les anciennes mesures et celles de l’adaptateur, les champs correspondants sont `m`, `t` et `a`. La matrice `K` contient les produits scalaires des 256 activations normalisées d’entraînement. `Z` contient les produits entre activations de test et d’entraînement. Les lettres précédées d’une espace ont des identifiants propres. Les scores de copies de formats différents ne sont jamais comparés en valeur absolue.

## Refaire les inférences si les poids sont disponibles

Utiliser un dossier de calcul séparé avec une copie des scripts. Garder les mesures de référence à part. Les téléchargements publics sont facultatifs et volumineux. Les deux tailles peuvent être lancées successivement sur CPU. Les scripts ne créent aucune machine. Les nouvelles archives sont écrites dans le répertoire courant. Pour les vérifier dans une copie de travail, les placer avec les deux fichiers legacy dans le sous-répertoire mesures. Une variation d’arrondi des logits est possible selon le matériel.

```sh
python models142.py qi q7
python run.py qi
python run.py q7
python recover.py
python named.py qi
python named.py q7
python two.py
python word.py
python newcards.py
python repeat_word.py
python clarify.py q7
python clarify.py qi
```

Le regroupement de préfixes dans [run.py](run.py) partage le calcul des débuts de séquence identiques. Une matrice d’attention causale isole les branches et les positions sont réinitialisées sur chaque branche. Des comparaisons ponctuelles avec des inférences séquentielles sont conservées dans les JSON et le rejeu vérifie le seuil de 0,01 logit. Ce seuil est une tolérance sur les contrôles ponctuels et ne donne aucune garantie uniforme sur les cas proches de zéro.

## Lire les tableaux

Dans les sorties, qi désigne 1,5B, q7 désigne 7B, held désigne le premier jeu A/B et transfer le jeu C/D avec Sam. Les colonnes `eligible` et `gate` signalent la lecture, `passes` le critère local indiqué dans le plan. Les contrôles de reprise avec préfixe commun sont identifiés par la variante −1 dans les tables correspondantes. Les colonnes `lower` et `upper` prennent les quantiles 1,25 % et 98,75 % de 30 000 rééchantillonnages des paires, graine 142. Seules les quatre comparaisons annoncées dans [Plan.md](Plan.md) relèvent de la règle initiale. Ces mêmes quantiles employés pour les explorations ne corrigent pas l’ensemble des essais ajoutés par la suite.

Dans two_cells, les champs guest désignent le témoin « host » de cette variante. Les colonnes first et last de binding indiquent la position du votant désigné. Les mentions personnelles dans les deux premiers plans ont été retirées de cette édition, sans changer les critères.

Le score visible a un dénominateur fixe. Une erreur au neutre annule la contribution de la comparaison sans l’exclure. À carte cachée, l’excès signé est la proportion d’échanges qui suivent la personne dans les deux positions moins la proportion qui suivent le tiers dans les deux positions. La part brute de décisions conformes est donnée séparément. Les sorties de [geometry.py](geometry.py) appliquent le même masque neutre aux deux états pour que les deux composantes soient additionnables. Cette convention explique la différence de score caché de 1,5B en C/D entre géométrie et table principale.
