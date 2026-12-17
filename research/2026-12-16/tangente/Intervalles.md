# Le défaut de reproduction peut-il invalider toute conclusion sur le dernier pas ?

Complément décidé pendant le calcul C222. Le gain terminal d'archive et le noyau K sont déjà connus. Au moment du premier écrit, la pente de l'histoire 48 a été affichée. Les paris de départ ne sont pas modifiés. Ce contrôle ne requiert aucune pente ni aucune marge intermédiaire du réseau entier.

1. Un spécialiste distinguerait les trajectoires qu'il a calculées et toutes celles qui pourraient finir aux observations archivées.
2. Prendre seulement les sept marges initiales, les marges terminales des trois fiches et les signes, et le noyau numérique publié en [C221](../stabilite/pas.json) comme loi de référence à mettre en échec.
3. Prolonger la loi à noyau fixe à partir de zéro sur quatre pas. À chaque pas, autoriser une perturbation arbitraire de chaque coordonnée de chaque histoire, dépendant de tout le passé. Encadrer les pas possibles par intervalles. Chercher aussi une histoire explicite qui répartit son écart avec la loi sur plusieurs étapes, et une autre qui le place entièrement en fin de trajectoire.
4. Employer des majorations rationnelles vérifiables des non-linéarités. Conserver les bornes, les témoins et la précision d'origine. Le contrôle porte sur les nombres publiés. Le noyau utilisé est un modèle numérique de comparaison.

**Prudent 3/5.** Même en relâchant les intermédiaires, une erreur additionnelle bornée à 0,01 logit par coordonnée par pas ne suffit pas à obtenir le gain d'archive. La valeur de 0,01 vient du seuil de comparaison terminal, appliqué ici par décision nouvelle à un autre objet. Si l'encadrement reste trop large, aucune exclusion.

**Ambitieux 5/5.** Aucune perturbation bornée à 0,05 logit par coordonnée à chacun des quatre pas ne peut même provoquer une victoire de la rotation. Si le maximum majoré atteint zéro, le pari de certification échoue. Examiner séparément ce que coûte l'obtention de toutes les marges finales et du seul gain. Produire au moins un témoin explicite d'écart suffisant.

**Rival.** Les marges initiales et terminales pourraient être compatibles avec une déviation entièrement antérieure au dernier pas. Chercher cette trajectoire par inversion de la dernière mise à jour à noyau fixe. Un tel chemin autorisé dans le modèle perturbé ne prouve pas qu'il s'agit d'une trajectoire réalisable par les poids du réseau, ni que le défaut large est précisément localisé dans l'archive.

Une petite opération sur les nombres de C221 sur le même poste. Pas d'extension de population. Une conclusion valable même en l'absence de rejeu précis sera distinguée d'une interprétation spécifique à NumPy.
