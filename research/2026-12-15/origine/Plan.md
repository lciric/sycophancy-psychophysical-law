# C59 · Que peut-on reconstituer du post-entraînement historique ?

Suite exploratoire de [C58](../causal/). Toutes les données et conclusions de C58 sont connues. Les effectifs et les empreintes des archives ont été consultés. Aucun résultat de comparaison des lignes ou de nouvelle intervention n'a été lu à l'écriture de ce plan.

## G, question d'identification

1. Un spécialiste rechercherait les versions contemporaines de la recette et des données, les changements après publication, les ordres de lot, la référence et les états d'optimiseur. Il tenterait d'invalider l'équivalence entre le mélange distribué et celui du calcul d'origine.
2. Matériaux de départ, poids supervisés et DPO, métadonnées des deux publications, dialogues choisis et écartés dans leur ordre d'origine, versions des Parquet et code public, puis mesures de sortie de C15.
3. Vérifier les manifestes, comparer les multisets de dialogues avec rôle et contenu, contrôler les inversions et les changements d'ordre. Opposer l'orientation réelle à des étiquettes témoins en gardant les calculs et les textes identiques. Mesurer ce qui passe effectivement par les 44 positions de C51.
4. Les sommes, révisions et mesures intermédiaires doivent être recalculables. Distinguer identité des archives, association entre gradients et changements observés, effet d'une intervention réelle et trajectoire historique. Aucune hypothèse de contre-lecture effectuée.

**Mandat.** Identifier quelles préférences observables ont pu alimenter la voie de C51, mettre à l'épreuve leur effet sur cette voie et indiquer précisément quelles trajectoires restent compatibles avec les données. Le protocole est l'adaptation empirique du [protocole G](../causal/Protocole-G.md). Les dépôts sont des jalons de travail, sans aveugle ni préenregistrement indépendant.

## Première tentative · L'archive est-elle stable ?

Le [premier dépôt de poids DPO](https://huggingface.co/allenai/Llama-3.1-Tulu-3-8B-DPO/commit/6032880f759177e31da92a749f97301da2769377) date du 20 novembre 2024 à 03 h 07 UTC. La première mise en ligne du mélange dans le [dépôt de données](https://huggingface.co/datasets/allenai/llama-3.1-tulu-3-8b-preference-mixture/commits/main) date du même jour à 22 h 40 UTC. Leurs identités ne sont donc pas garanties par un pointeur publié avant l'entraînement. Les trois jeux de fragments distincts annoncent respectivement 271 409, 273 351 et 272 898 paires. C58 s'appuyait sur le dernier.

**Pari prudent.** Toutes les paires orientées de C58 sont présentes dès la version du 20 novembre. Réfuter dès la première absence. Vérifier séparément la paire 42 du premier lot. Les numéros de ligne peuvent changer. Distinguer ajouts, retraits, inversions et changement d'ordre par le contenu des messages, sans imposer l'égalité des colonnes annexes. Confronter les deux sources accessibles dans les [métadonnées d'origine](https://huggingface.co/allenai/Llama-3.1-Tulu-3-8B-DPO/blob/main/metadata.json) aux archives quand leur format le permet. Présence ne signifie pas utilisation.

## Détour et retour

La [recette publique](https://github.com/allenai/open-instruct/blob/3dd7a07da07e78550e7be48a7d317ec3d9c9cd6d/configs/train_configs/tulu3/tulu3_dpo_8b.yaml) annonce une perte normalisée, β = 5, lot de 128, une époque, 2 048 jetons au maximum, taux maximal 5 × 10⁻⁷ et échauffement de 10 %. Distinguer du calcul exact les réductions de durée ou de lot. Quantifier ressources et disponibilité de chaque élément avant de revendiquer une reconstruction. Le dépôt de poids ne suffit pas à lui seul.

**Seconde tentative, plus risquée.** Dépasser la restriction aux deux matrices de C58. Tester si l'orientation de préférences documentées modifie les valeurs de la consigne dans le sens qui renforce la sélectivité selon le locuteur et l'objet. Garder les autres lectures du texte et du jugement fixes pour ce test de voie, et mesurer séparément l'effet global quand on déplace aussi ces autres calculs. Le plan numérique précis dépend de l'audit et de la capacité de l'hôte. Il sera consigné avant de lire les effets. L'absence d'une signature spécifique à l'orientation réelle affaiblira ce candidat causal.
