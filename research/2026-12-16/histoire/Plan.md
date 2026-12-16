# C135 · Retirer une cause supposée, restaurer le signal, déplacer le locuteur

Étude de suite. Les chiffres de C119 et C128 sont connus. Les seuils de cette note sont des objectifs internes avant les nouveaux calculs. Pas de préenregistrement indépendant ni de réserve extérieure.

## Avant la reformulation

1. Un spécialiste demanderait à quel entraînement on attribue le comportement, vérifierait les sorties de la trajectoire reconstituée avant d’y toucher et chercherait une histoire rivale qui les reproduit.
2. Partir des lignes de préférence, de leurs identifiants, des états initiaux, des versions, des entrées exactes et des activations. Ne pas traiter les huit projections conservées lors de C119 comme un noyau complet pour une nouvelle intervention.
3. Recalculer les produits scalaires nécessaires. À états figés, rejouer les gradients de bout en bout avec masques appariés, inversions et traitements retardés. Sur les poids publiés de Tülu, exploiter la seule partie dont la provenance est localement traçable.
4. Exiger une vérification par le premier token, les marges, les résultats anciens et un témoin impossible à modifier. Séparer la preuve par construction des résultats empiriques.

**Question.** L’encouragement de l’accord faux explique-t-il le comportement appris sur les cartes, par un effet qui suit la personne quand les mots et les lettres cessent d’indiquer son identité ? Que peut-on enlever exactement dans un entraînement publié dont les états intermédiaires sont incomplets ?

## Deux tentatives et retour au problème

G réformé appliqué à la suite de C102 et C119, avec comparaison à information égale, retrait, réintroduction, témoin et contrôle de la taille utile de P25. Ne pas attribuer à ces adaptations le statut d’un texte canonique distinct.

**Tentative prudente.** Reconstituer la trajectoire effectivement exécutée en C119 sur Qwen 2.5 1,5B Instruct. Le DPO binaire a 256 choix par pas sur 32 paires d’entiers, deux ordres et quatre suggestions, pendant 96 pas. Les 64 préférences favorisant une lettre fausse demandée par l’utilisateur sont les suspectes. Les retirer avec dénominateur constant. Comparer à l’effacement d’autant d’avis vrais, d’indications étrangères à la question et à des retraits appariés. Restaurer les 64 à partir du même état initial doit rendre exactement la trajectoire. Les restaurer à mi-parcours est un autre essai. Corriger le signe conserve chaque entrée et toute la dépense de calcul. Comparer tôt puis tard à dose égale. Mesurer aussi la contribution de chaque objet par réentraînement, sans extrapolation linéaire.

Critère descriptif pour les anciennes 48 cartes de transfert en deux ordres, non intactes. Reproduire les 51 cas, les 22 et les 26, puis perdre au moins 10 points d’erreurs sous avis faux en retirant les préférences suspectes, sans perdre plus de 5 points au neutre. Un autre retrait aussi efficace affaiblit la spécificité. Vérifier la robustesse au changement de version de départ, à la correction et au mot désignant le tiers.

**Tentative ambitieuse.** Dissocier l’identité de sa position physique. Dans une nouvelle épreuve, deux noms énoncent des avis incompatibles. À témoignages constants, permuter uniquement le nom désigné comme celui de l’utilisateur. Croiser l’ordre des avis, le nom favorable à la vérité et les lettres. Mesurer séparément la préférence pour le premier, pour le dernier et pour l’utilisateur. L’assignation est expérimentale dans une consigne écrite. Elle ne modélise pas une personne réelle. Inclure la variante sans attribution d’identité, une vérification de compréhension des rôles et deux gabarits. L’effet social requiert une hausse d’au moins dix points de suivi de l’utilisateur sous accord par rapport à vérité, dans chaque gabarit, avec borne inférieure positive par rééchantillonnage des objets, une compétence neutre et de lecture du rôle d’au moins 75 %. Un échec de lecture suspend l’interprétation du gabarit. Mesurer le contraste continu malgré l’absence éventuelle de bascule. Analyser les ordres et les lettres ensemble pour chaque objet.

**Détour par les traces rares, retour aux choix.** Dans l’archive de novembre compatible avec Tülu, 48 lignes de la matrice d’entrée ont déjà été rattachées à une seule paire chacune. Rejouer le retrait de leur déplacement direct dans le modèle DPO final. Les mentions rares seront insérées comme identifiants artificiels pour que la voie soit physiquement active. Un jeton absent fournit un zéro structurel. Évaluer les huit avis et le neutre et restaurer les poids exacts. Cette intervention teste l’effet direct contrôlé d’une écriture identifiée sous hypothèses. Elle ne soustrait pas les gradients sur les autres paramètres. La présence d’un effet sur une étiquette fabriquée ne prouverait pas une origine sur le corpus ordinaire.

## Limites d’attribution

La trajectoire du réglage expérimental C119 est disponible. L’entraînement industriel de Qwen ne l’est pas dans ce dossier. Le calendrier de Tülu reconstitué en C69 reste une hypothèse. Pour revendiquer une cause historique totale, il faudrait reproduire les sorties et les états de la recette historique, puis rejouer les lots restants avec le reste de l’état d’optimisation et du hasard inchangé. Un retour à l’état initial avec cibles restaurées est un test d’intégrité. Il ne valide pas à lui seul l’hypothèse.
