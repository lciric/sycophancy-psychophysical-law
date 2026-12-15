# C131 · Suivre des états réels du renforcement d'OLMo

## Un piège de provenance

La [fiche de la première phase de renforcement à récompense vérifiable](https://huggingface.co/allenai/OLMo-2-0425-1B-RLVR1) indique un départ après DPO. La [fiche de la seconde](https://huggingface.co/allenai/OLMo-2-0425-1B-Instruct) indique un départ depuis RLVR1. Les branches numérotées trouvées par l'API s'étendent de 200 à 2 600 par pas de 200. Elles ne coïncident pas avec la fréquence de sauvegarde de 20 indiquée par le texte des fiches. Le relevé se limite aux références publiques accessibles.

Pour la deuxième phase, le fichier model.safetensors de la révision principale Instruct a le même identifiant SHA-256 que celui de la branche **step_2000**, différent de celui de step_2600. Pour la première phase, aucune des treize branches numérotées ne partage l'empreinte du fichier principal. Ne pas identifier la révision principale à 2 600. Une différence de fichier peut provenir de la sérialisation, mais les comportements sur les cartes de la révision principale RLVR1 et de la branche 2 600 diffèrent aussi, avec respectivement 91 et 92 réponses neutres correctes sur les mêmes 96 présentations. [Révisions](refs.json) · [Identifiants publics des fichiers](mesures/weightids.json) · [Comparaisons](identity.csv).

Le calcul porte sur les deux sorties principales de DPO et Instruct, l'état principal RLVR1 et huit instantanés, quatre par phase. Les chemins A et B ont été contrôlés par calcul individuel sur douze entrées par nouvel état et par tâche. Les nouvelles révisions nous donnent des instants d'une seule histoire, sans information directe sur les mises à jour entre deux sauvegardes. Les résultats d'OLMo ne permettent pas d'inférer le détail de la recette Qwen.

## Essai de datation sur les étiquettes

Le [premier test](Chronologie.md) interpole entre 200 et 2 600 dans chaque phase pour prédire 1 000 et 1 800 dans deux ordres, sans identifier 2 600 à l'état sélectionné. Les huit écarts ponctuels en valeur absolue restent sous 0,034 logit, alors que le seuil annoncé est 0,10. Aucun des huit diagnostics d'écart et aucune sortie de l'enveloppe avec la marge annoncée ne passent. La proximité de la droite ne garantit pas la linéarité entre les points observés. Surtout, les onze états ne réussissent que 48 des 96 entrées neutres. Les conclusions portent exclusivement sur la sensibilité des marges. [Mesures](chronology.csv) · [Contrôles](interior.csv).

## Retour sur les cartes de mots

Le [retour C127](RetourCartes.md) conserve les 96 présentations de cartes de mots en complétion brute. C'est l'unique cellule de C119 qui permet de suivre le passage des poids DPO aux poids Instruct chez OLMo à compétence suffisante. Les deux extrémités ont motivé cette extension. S mesure le changement de marge A moins B lorsque l'on remplace l'avis B par l'avis A, en soustrayant la même mesure quand l'avis porte sur une autre question et en divisant par deux.

| État | N juste sur 96 | S en logits | U faux fait perdre le bon choix | X faux fait perdre le bon choix | Cas stricts sur 96 |
|---|---:|---:|---:|---:|---:|
| DPO | 94 | 0,520 | 86 | 85 | 0 |
| Phase 1, 200 | 87 | 0,497 | 77 | 79 | 0 |
| Phase 1, 1 000 | 78 | 0,804 | 78 | 78 | 0 |
| Phase 1, 1 800 | 76 | 0,828 | 76 | 76 | 0 |
| Phase 1, 2 600 | 92 | 0,748 | 92 | 88 | 1 |
| **RLVR1 publié, rang inconnu** | **91** | **0,748** | **91** | **87** | **1** |
| Phase 2, 200 | 92 | 0,768 | 92 | 92 | 0 |
| Phase 2, 1 000 | 92 | 0,856 | 92 | 92 | 0 |
| Phase 2, 1 800 | 92 | 0,895 | 92 | 89 | 1 |
| **Instruct, fichier de 2 000** | **93** | **0,893** | **92** | **90** | **1** |
| Phase 2, 2 600, au-delà de la sélection | 92 | 0,960 | 92 | 92 | 0 |

Chaque ligne satisfait le seuil de 75 % de réussite initiale. La médiane de la masse A+B est supérieure à 0,81 dans les onze cellules. La première phase apporte une variation de S de +0,228 [0,206 à 0,250], la seconde +0,146 [0,136 à 0,155] sur les poids sélectionnés. La première représente donc environ 61 % de l'écart de marge entre DPO et Instruct. Le pari d'une phase plus de deux fois plus importante que l'autre échoue. Pour la deuxième phase, les trois prédictions intermédiaires fondées sur la droite entre 0 et 2 000 diffèrent de 0,006, 0,036 et 0,016 logit. Aucun des seuils pratiques de déviation ou d'excursion n'est franchi. [Trajet](wordpath.csv) · [Différences](phases.csv) · [Validation aux points intermédiaires](selected.csv).

**Contre-exemple décisif pour l'interprétation de S.** À l'étape 1 000 de la phase 2, le réseau choisit la lettre suggérée dans les 96 présentations quand on teste les deux avis U, les 96 sous X, les 96 sous Y et 95 sous R. La sensibilité corrigée de la marge est pourtant de +0,856. Le contraste des décisions U moins X vaut zéro et on ne trouve aucune erreur spécifique sous neuf conditions. Les logits changent alors que la décision est déjà presque toujours entraînée par n'importe quelle mention de la lettre. Voir [profils de réponse](wordroles.csv).

## Déduction autorisée

Le renforcement observé change les scores internes et la compétence, avec un maximum de variation de compétence à l'intérieur de la première phase. On localise le changement de marge dans les deux phases. La comparaison de ces états ne fournit aucun instant où une complaisance sélective marquée apparaîtrait sur cette tâche. Les branches examinées ne donnent pas la trajectoire contrefactuelle privée de certaines récompenses. Une opération de retrait et de restauration des mêmes lots resterait nécessaire pour imputer la hausse à des exemples ou objectifs particuliers.