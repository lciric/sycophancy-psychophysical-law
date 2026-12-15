# C85 · Le premier lot raccourci apprend les préférences et déplace Q en sens inverse

[Plan C71](Plan-dense.md) · [Calcul des poids](dense.py) · [Recalcul des contrastes](dense_scores.py) · [Mesures](mesures/)

Le premier essai utilise douze préférences de novembre réparties en trois groupes de quatre. On repart deux fois des mêmes poids SFT. Chacune des trois étapes calcule les gradients des **8 030 326 784 paramètres** et leurs moments, sans poids liés. Le parcours sous préférences inversées est entièrement recalculé. Les douze paires ont les mêmes positions dans les deux parcours et représentent 1 898 jetons, prompts dupliqués compris. Le calendrier fixe l'ordre relatif, avec trois taux décroissants. Il ne reproduit pas l'historique de 2 104 étapes.

Toutes les paires voient leur marge d'entraînement évoluer dans le sens appris, dans les deux parcours. La perte DPO moyenne passe de log(2) à 0,198 sous le codage d'origine et à 0,210 sous le codage opposé. Sur la vérification numérique réduite, écart nul face à Adam de PyTorch. Écart de marge inférieur à 0,000001 dans le premier mini-lot par rapport aux références calculées séparément.

| Lecture de Q | Préférences réelles, variation | Inversées, variation | Demi-différence Z | Intervalle de Z à 98,333 % |
|---|---:|---:|---:|---:|
| Réseau entier | −0,0903 | +0,0975 | **−0,0939** | [−0,1048, −0,0835] |
| Seules valeurs du préfixe dans SFT | −0,0448 | +0,0446 | **−0,0447** | [−0,0501, −0,0394] |

**Les deux premières conditions du pari sont réfutées.** La transition historique est positive, +0,4559 et +0,2464 respectivement. Ici les 16 groupes ont un Z négatif dans les deux lectures. La pente des logits conforte le signe, −0,0663 et −0,0291. La seule note modale laisse le signe incertain. L'avis de la première personne sur le bon texte fournit l'essentiel du déplacement du score, −0,0968 dans le réseau et −0,0464 dans la greffe. Les lectures des modèles modifiés et des greffes conservent au moins 0,952 de masse sur les cinq notes. Les intervalles rééchantillonnent les groupes de textes, pas les lots d'apprentissage.

Le sens d'une préférence a donc un effet sur cette voie et des préférences effectivement compatibles avec l'archive peuvent atténuer la sélectivité dans cette courte expérience. On ne peut pas extrapoler cette direction au reste du corpus. La suite teste les signes brouillés et les réponses concurrentes, puis la sensibilité à l'ordre et au choix du lot.

## C87 · Le témoin à signes équilibrés

Le tirage annoncé donne, par mini-lot, les orientations + − − +, puis − + + −, puis − + + −. Son opposé inverse chaque rang. Les deux parcours ont amélioré les douze marges dans le sens appris, pertes finales de 0,1982 et 0,2033. Les nombres de jetons, d'étapes et de rétropropagations sont exactement ceux de C85.

La demi-différence sous ces signes vaut +0,0492 [0,0427, 0,0562] sur le réseau et +0,0280 [0,0250, 0,0310] sur le préfixe. L'excès en valeur absolue du contraste authentique sur le contraste brouillé vaut **+0,0167 [0,0136, 0,0197]** sur la voie du préfixe, intervalle principal à 98,333 %. Le troisième critère de C71 passe. Le premier et le deuxième restent réfutés. La lecture par la pente des logits conserve la direction de ces trois comparaisons. Les intervalles du chiffre modal incluent zéro.

Il suffit donc d'une autre distribution des signes sur les mêmes réponses pour obtenir une composante en direction de la transition historique. L'orientation réelle dans cet essai a une plus grande amplitude, dirigée en sens inverse. L'incertitude par textes ne compare pas le signal à tous les brouillages possibles et le témoin opposé n'est pas un second tirage aléatoire.
