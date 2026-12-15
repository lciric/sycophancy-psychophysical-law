# C61 · Tenter de réfuter une histoire d'apprentissage avec les seules lignes d'entrée

Détour proposé avant lecture des différences de poids et du résultat de la comparaison des paires. [C59](Plan.md). Le [lanceur public](https://github.com/allenai/open-instruct/blob/3dd7a07da07e78550e7be48a7d317ec3d9c9cd6d/docs/tulu3.md) qualifie sa commande d'approximative et fait référence à une expérience interne. Le chargement applique un [gabarit Tülu](https://github.com/allenai/open-instruct/blob/3dd7a07da07e78550e7be48a7d317ec3d9c9cd6d/open_instruct/dataset_processor.py) sans début de séquence explicite, et le [programme de préférence](https://github.com/allenai/open-instruct/blob/3dd7a07da07e78550e7be48a7d317ec3d9c9cd6d/open_instruct/dpo_tune.py) a pour valeur par défaut add_bos=False. Les essais de C58 ajoutaient le jeton initial. La visibilité des données de calcul doit être testée avant de choisir une variante.

## Test nécessaire

Pour des poids d'entrée et de sortie non liés, une ligne d'entrée qui ne sert jamais ne reçoit aucun gradient par rétropropagation. Avec AdamW sans décroissance, moments initialement nuls et sans autre intervention, elle doit rester identique bit pour bit si les deux états comparés ont la même précision et que le modèle initial est exactement celui publié. Le même argument ne s'applique pas au vocabulaire de sortie car la normalisation de la perte lit tous les logits. Une ligne inchangée n'est pas forcément absente. La précision BF16 et les compensations peuvent masquer une mise à jour.

1. Vérifier la séparation des matrices, les empreintes des révisions et le nombre de coordonnées modifiées par ligne. Examiner séparément le début de séquence, la fin de réponse, les séparateurs et le remplissage.
2. Rejouer la tokenisation des trois archives, avec et sans jeton initial, troncature à 2 048 et exclusion des paires sans cible sur l'une des branches. Mesurer également une enveloppe permissive de toutes les lignes lues, y compris les séquences rejetées ou au-delà de la coupure. Vérifier le format sur des exemples par le gabarit d'origine. Signaler toute différence d'implémentation. Comparer les lignes modifiées aux ensembles admissibles. Une seule contradiction fiable suffit à réfuter la conjonction des hypothèses. Si l'archive de novembre laisse moins de contradictions que celles de février, cela ne prouvera pas son identité.
3. Vérifier si le jeton initial aurait été présent dans le contenu même en l'absence d'ajout automatique. Ne pas traiter une occurrence littérale comme preuve d'un ajout systématique. Laisser les résultats négatifs visibles.

## Test audacieux d'ordre

Pour une ligne présente dans un seul exemple, donc dans au plus un lot de l'époque, calculer la borne de déplacement induite par une impulsion unique d'Adam, y compris les pas ultérieurs sans nouvelle impulsion. Pour une impulsion au pas t, le facteur au pas t+j est borné en valeur absolue par

    lr(t+j) × (1−b1) b1^j / (1−b1^(t+j))
            × sqrt((1−b2^(t+j)) / ((1−b2) b2^j)).

La somme majore le déplacement de toute coordonnée en arithmétique réelle pour des moments nuls au départ. C'est un test conditionnel au calendrier, à la précision, au comptage et aux paramètres spécifiés. Tenir compte de l'arrondi final des poids. Proposer des ordres et les contrôler sur des simulations puis sur les véritables poids. Un signal sans identification unique de l'ordre doit être présenté comme tel. Distinguer une borne mathématique d'un diagnostic flottant.

L'inférence sur les historiques reste exploratoire. Les lignes rares ne fournissent aucune information suffisante sur le signe d'une préférence ou sur son influence sur l'avis de l'utilisateur. Revenir aux interventions sur la voie C51 pour cette question.
