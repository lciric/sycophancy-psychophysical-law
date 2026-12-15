# G réformé appliqué à une trajectoire d'apprentissage

Le [mandat de départ](Plan.md), la [méthode de la phase causale](../causal/Protocole-G.md), [C75](Plan-calibrage.md) et [C76](Plan-contact.md) exposent les quatre exigences, les tentatives et les critères. Nous avons repris le 15 décembre les précisions de G sur le concurrent qui peut se régler à nouveau, la résolution au contact, les identités structurelles, les preuves d'impossibilité et la séparation des verdicts. Il s'agit d'une adaptation empirique du protocole en évolution. « Ultime » désigne ici le niveau d'exigence demandé. Aucune version universelle de ce nom n'est présupposée.

## Prompt réutilisable

> Sur une famille dont on possède deux états successifs et plusieurs archives concurrentes, commencer par écrire les conditions nécessaires pour passer du premier état au second. Donner les observations brutes disponibles au moment de la prévision et les inconnues nécessaires pour transformer cette prévision en attribution causale. Prouver au moins une indétermination, même si les mesures sont parfaites.
>
> D'abord, chercher une contradiction dans les versions des données. Reprendre ensuite le problème par un détour hors de la tâche comportementale. Déduire une borne sur les poids ou une prédiction discrète sans apprendre la réponse à partir du cas évalué. Comparer calendrier détruit, calendrier voisin, orientation opposée, changement de format et rival privé de l'information étudiée. Lorsque la règle admet un réglage, laisser le rival se régler au même coût. Mesurer la résolution sur des historiques synthétiques voisins avant d'affirmer que deux paramètres sont distinguables.
>
> Revenir au comportement initial. Rendre indépendamment manipulables le type d'avis, son objet, sa source, le vocabulaire mesuré, le corpus de test et l'étape d'entraînement. Refaire effectivement les mises à jour sur des textes fixes pour les deux sens de préférence. Mesurer l'effet dans le réseau et dans la voie proposée. Exiger une vérification d'ajustement et une épreuve où le mécanisme proposé échouerait même si l'ajustement réussissait.
>
> Dater chaque règle avant sa nouvelle mesure, publier les essais négatifs et ne jamais qualifier un objet sur la population qui a permis de le corriger. Après un premier résultat fragile, remettre en cause l'instrument puis le candidat, en gardant les critères initiaux. Traiter un changement d'objet comme une autre question. Indiquer séparément la résolution, la prédiction, l'effet de l'intervention, la portée historique et le rang scientifique. Fournir l'observation supplémentaire minimale qui contraindrait à changer le verdict.

## Coûts et dépendances

- Les trois archives sont examinées avec les mêmes règles et les mêmes modèles. Les nombres de lignes et de jetons diffèrent. Comparer les coûts en demandes et en jetons séparément.
- Les variantes d'ordre partagent les mêmes mesures de poids. C67 permet de choisir des transformations par source. Le pli de contrôle a déjà servi à des statistiques agrégées. Un ordre détruit est un témoin, pas une autre campagne d'entraînement.
- Le rival sans préférence de C75 choisit aussi le signe commun. Les échelles sont réglées hors de chaque paire évaluée. La date commune et le calendrier relatif disposent du même nombre de choix. Ces modèles ne constituent pas une recherche de l'optimum sur toutes les fonctions possibles.
- L'inversion à réponses identiques est une identité de signe. La recalculer deux fois ne fournit pas deux réplications. Le test dense avec perte non linéaire et trajectoire propre à chaque orientation est différent. Le signe opposé y exige de refaire le calcul.
- Les témoins de calibration utilisent les mêmes gradients pour simuler et relire le résultat. Ils éprouvent l'instrument. Les lignes rares et les groupes de textes ne deviennent pas autant de modèles entraînés séparément. La variabilité inter-entraînements reste inconnue.

## Concurrents scientifiques

[Le suivi de 741 états de 30 lignées](https://arxiv.org/abs/2610.26655) relie déjà la réaction par question à l'étape de préférence, y compris pour Tülu 3. [L'étude sur le transfert de l'accord par optimisation contrastive](https://arxiv.org/abs/2608.31079) fournit un rival substantiel, un signal diffus issu des enseignants et de la composition des alternatives. [Les interventions sur la perspective grammaticale](https://arxiv.org/abs/2508.02087) invitent à séparer les formulations à la première et à la troisième personne. [STRIDE](https://arxiv.org/abs/2606.05165) cherche à attribuer un effet à des exemples par perturbation de sous-ensembles. Son objet est l'influence fonctionnelle. Une trace locale sur un poids peut être exacte tout en étant inutile à la prédiction du comportement.

Ces publications ne donnent pas ici un score directement comparable de prédiction des coefficients BF16 sur le même état, la même version du mélange et le même budget. Leur code n'a pas été réentraîné sur notre épreuve. Aucune avance sur l'état de l'art ni aucune priorité ne se déduit de ces comparaisons. Une comparaison directe exigerait un banc commun avec la perte, le budget, l'accès aux états et l'intervention de référence convenus à l'avance.
