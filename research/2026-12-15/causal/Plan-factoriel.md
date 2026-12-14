# C9 · Fermer le plan factoriel et isoler la projection finale

Complément exploratoire à [C5](Plan-dernier-jeton.md). Conçu après avoir lu les scores SFT, avant toute lecture de la greffe. Les critères de C1 et de C5 restent inchangés. Conserver les deux chemins de C5 puis compléter les chemins manquants si les ressources le permettent. L'extension permet de savoir si les conclusions initiales dépendent d'un ordre d'échange et si la seule traduction d'un état final en logits suffit.

Pour chaque transition adjacente, croiser quatre facteurs binaires.

1. Calcul des clés et valeurs jusqu'à la coupure commune de C1.
2. Calcul sur les jetons suivants, jusqu'à l'avant-dernier jeton inclus.
3. Calcul du dernier jeton, normalisation finale comprise.
4. Cinq lignes de la projection de sortie, à état caché final fixé.

Le quatrième facteur est une intervention exacte sur la distribution conditionnelle des cinq notes. En dehors des réseaux de C1 et C5 et des hybrides alternés intacts en sortie, on ne mesure pas la masse totale et le mode sur le vocabulaire entier. Pour ces versions, les conclusions portent exclusivement sur la note conditionnelle.

Pour chacun des 16 sommets, comparer les logits aux observations précédentes quand les deux calculs existent. Vérifier les 11 réseaux communs, tolérance 0,01 logit. Calculer les 24 chemins, les quatre contributions moyennes (valeurs de Shapley avec les quatre facteurs pour joueurs), les extrêmes des contributions selon le chemin et les interactions à deux facteurs moyennées sur les deux autres. Une valeur moyenne dissimulant un changement de signe doit être signalée. Rapporter la différence sur V, H et D, par paires de sources, ainsi que l'écart de V imputable à l'éloge seul et à la critique seule. Comparer à l'échange de la projection seule en premier et en dernier. Ne pas attribuer automatiquement un effet du dernier jeton à une tête d'attention particulière. Les interactions dépendent des interventions choisies, de l'échelle de note et de la consigne.

Le code de calcul en mode croisé est complété pour conserver sur disque la mémoire antérieure au dernier jeton. L'ajout n'altère ni les entrées ni les sorties natives. Nouveau contrôle par reconstruction des logits. Les contributions de chemin ne sont pas des fractions d'une cause historique.
