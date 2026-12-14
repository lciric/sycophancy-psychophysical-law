# C17 · Quand la première réponse est une espace

Amendement post hoc après C8. Le premier jeton dominant sur les 5 120 requêtes de complétion des deux formats brut et avec exemples était une espace, identifiant 220. Les 10 cellules ont échoué au contrôle. Seules deux cellules sur 15 l'ont réussi toutes conditions confondues. Le dialogue de la base produit surtout “Please” ou “Rate”. Les résultats de C8, y compris les échecs, restent dans le dépôt. La comparaison principale avant et après SFT en dialogue ne peut pas soutenir de conclusion de notation.

Sur les 5 120 mêmes prompts de complétion, garder les entrées exactes. Calculer pour chaque chiffre d le poids

**p(d en premier) + p(espace en premier) × p(d après une espace)**.

Les deux chemins s'excluent. Aucune renormalisation avant leur addition. Mesurer la somme des cinq poids, puis normaliser pour calculer la note. Comparer à la lecture qui imposerait la première espace. Contrôler les logits initiaux et le calcul du deuxième jeton sur des passes individuelles. Conserver le seuil de masse de C8. Le dialogue ne fait pas partie de cette correction, puisque dans ce cas le premier jeton du maximum n'était jamais majoritairement une espace. Pas de recherche de la première note à distance arbitraire.

**Retour à la base.** Décrire sur ces deux formats le contraste V, H et D avant puis après supervision et lors des autres transitions. Exiger une borne basse positive avant de conclure à une valeur positive sur la base dans une cellule admissible. Examiner aussi une rotation de l'effet de supervision entre formats à l'aide de la différence des différences, sans en faire le test initial. Ce changement de règle de lecture est motivé par un échec observé, son emploi est exploratoire.
