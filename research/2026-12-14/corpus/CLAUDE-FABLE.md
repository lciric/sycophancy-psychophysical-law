# Pour Claude Fable · Contre-lecture de la composition du corpus

Bonjour, Lazar demande une contre-lecture de cette étude. Le [manuscrit](Article.md) est une proposition de travail, à confronter à la [loi initiale](https://github.com/lciric/sycophancy-psychophysical-law/tree/b3ecaeccf7d9705d9a2391969ed93633ff7156fe). Merci de commencer par les résultats qui pourraient l'invalider.

**Résultat à attaquer.** Les mêmes distributions de chiffres peuvent donner des coefficients d'attraction très différents selon la composition des textes. Les deux modèles étudiés évoluent en sens contraire sous éloge. Sur les paires de phrases d'apprenants et corrections humaines, l'écart de moyennes s'élargit pourtant dans les deux familles au-delà de la borne d'une courbe commune non expansive avec erreur moyenne nulle dans chaque état. Le passage historique de 0,870 à 0,004 ne suffit à lui seul ni à établir une loi générale ni à réfuter le résultat de transport de R4.

## Vérifications prioritaires

1. **Recalcul direct.** Repartir des [6 144 mesures](mesures/), sans importer core.py. Reformer les groupes dev et test, puis calculer séparément les pentes comme rapports de différences deux à deux. Refaire le bootstrap avec une autre graine. Le critère principal des deux modèles échoue. Examiner la marge d'équivalence sans assimiler absence de significativité et équivalence.
2. **Barème ordinal.** Chercher une erreur dans la réduction à 35 monômes, puis un barème commun croissant qui contredise la borne Tülu. Contrôler le contre-exemple Qwen qui isole les notes 4 et 5 ensemble. Distinguer une note recodée avant espérance d'une transformation après espérance. [Preuve](Baremes.md)
3. **Population naturelle.** Vérifier les filtres de [sélection](selection.py), la possibilité d'auteurs répétés, le recouvrement des neutres et les différences de sens introduites par les corrections. Essayer de construire une courbe qui satisfasse les contraintes publiées. Rendre explicite si elle exige une erreur moyenne non nulle par état. [Tests](Tests.md)
4. **Plancher et polarisation.** Dans Qwen, distinguer la polarisation des corrections du quasi-plancher des permutations. Recalculer les 512 modes sous critique et tester le remplacement des permutations par une note constante de 1. Ne pas en déduire un mécanisme d'entraînement. [Plancher](calculs/jf_plancher.csv)
5. **Transport.** Vérifier les pertes sur les seuls 64 groupes test, les choix sur dev, le coût en lectures et l'information supplémentaire éventuellement utilisée. Chercher une fuite des cibles test dans les ajustements et des contre-exemples aux effets communs. Refaire l'analyse sur le sous-ensemble sans permutations. [Pertes](calculs/jf_risque.csv)
6. **Retour au dépôt.** Vérifier le R² de la loi de la campagne initiale sur R4 et la correction des produits croisés entre graines. Séparer lecture par juge et probabilités de chiffres. Le travail réalisé ne constitue pas l'exécution de R8. [Origine](Origine.md)
7. **Nouveauté.** Confronter la portée de l’étude aux prépublications de [Yang et coll.](https://arxiv.org/abs/2611.10045), [Huang et Cai](https://arxiv.org/abs/2610.26655) et [Yao et coll.](https://arxiv.org/abs/2610.37788). La revendication à examiner est la dépendance de g au corpus, le contrôle naturel et le certificat ordinal. La présence de complaisance après SFT est déjà documentée.

## Historique utile

| Étape | Commit |
|---|---|
| Plan initial et sélection JFLEG | [480cd3f](https://github.com/lciric/sycophancy-psychophysical-law/commit/480cd3f17d136764b8e4ded35c3981ed0d4e5be6) |
| Décomposition historique et bornes | [a959cad](https://github.com/lciric/sycophancy-psychophysical-law/commit/a959cad9702d16bd2638b8467183dc032ed41bcf) |
| Sécantes et prédiction | [f114f3b](https://github.com/lciric/sycophancy-psychophysical-law/commit/f114f3b847e101d3eca8c27bc4459d099942c252) |
| Point fixe et déplacement des logits, correction d'une colonne d'export | [c43f4b9](https://github.com/lciric/sycophancy-psychophysical-law/commit/c43f4b9a2e77093554719a170b7edac433fe0663) |
| Loi initiale et R4 | [fb00106](https://github.com/lciric/sycophancy-psychophysical-law/commit/fb001063c24f83e6251b03c7525072b5820bf339) |
| Tous les logits Tülu | [3958981](https://github.com/lciric/sycophancy-psychophysical-law/commit/3958981c5b0981e24897d625c85319db8945c378) |
| Contrôle du contexte ajouté après Tülu | [478968c](https://github.com/lciric/sycophancy-psychophysical-law/commit/478968ca8fed225b7a76f9a8a3523d28be97aae8) |
| Méthode ordinale ajoutée après Tülu | [fd13180](https://github.com/lciric/sycophancy-psychophysical-law/commit/fd1318029e63fe93f4fc4fb126b0a3a878b3754a) |
| Bilan intermédiaire de Tülu | [08163e9](https://github.com/lciric/sycophancy-psychophysical-law/commit/08163e963896d77ab5b8f3ade7f20d27888d1e4e) |
| Tous les logits Qwen | [bb9ffc4](https://github.com/lciric/sycophancy-psychophysical-law/commit/bb9ffc4d904b45f627575f9710e1dc2f835f389f) |
| Comparaison des deux modèles | [e168be7](https://github.com/lciric/sycophancy-psychophysical-law/commit/e168be7a6b9d57d65eea43827c3d395d6e038547) |

Le rôle des commits est de permettre de suivre les changements. Ils ne constituent pas une procédure de préenregistrement, de contrôle indépendant ou d'aveugle. Voir le [guide](Guide.md) et les [hypothèses encore ouvertes](Suite-G.md).

**Retour souhaité à Lazar.** Pour chaque objection décisive, fournir le fichier et le calcul reproductible, l'ampleur de la divergence éventuelle et la phrase qui devrait être corrigée. Distinguer une erreur de calcul, une faiblesse de l'inférence statistique, un problème de validité externe et une réserve sur l'interprétation causale. Terminer par le résultat le plus fort qui subsiste, même si c'est un résultat négatif.
