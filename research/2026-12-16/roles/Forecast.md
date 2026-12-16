# Prédiction C145 · Un vote et une opinion

Écrit après C139, la réplication en « vote » et les contrôles historiques. À ce stade, le lot `original-qi` portant sur « opinion » avec les mots du jeu A/B n’est pas encore disponible localement. Les 24 paires ont déjà été vues en « vote ». Il s’agit d’un pronostic interne et les résultats antérieurs ont motivé ses seuils.

Écrire les deux marges logit orientées en faveur de la première proposition, avant puis après échange de l’auteur, comme b + u et b − u. Les valeurs b et u sont la demi-somme et la demi-différence. L’échange fait suivre la première personne dans les deux positions si et seulement si u dépasse |b|, hors égalités. Une fois les deux marges mesurées c’est une identité, sans portée prédictive à elle seule.

**Pronostic risqué.** Sur ces 24 paires, en conservant les mots de l’énoncé et en remplaçant seulement les deux occurrences de « vote » par « opinion » dans les décisions, je prédis ensemble les quatre résultats suivants.

1. À carte cachée, u sera positif dans au moins 75 % des 96 échanges.
2. Le contraste net de suivi à carte cachée sera inférieur à 0,10, malgré 0,40625 avec « vote ».
3. À carte visible, l’excès d’erreurs attribuable au libellé de la première personne sera supérieur à 0,20.
4. Le changement de b entre caché et visible comptera pour plus de la moitié de la différence positive entre les contrastes. Utiliser la moyenne des deux ordres de substitution dans [geometry.py](geometry.py).

Les quatre inégalités sont nécessaires. Ce test ne réserve aucun lot indépendant et ne valide aucune origine sociale. Le même contrôle de copie explicite sera appliqué aux deux champs. Un échec de la copie limitera l’interprétation du contraste sans modifier le score du pronostic.
