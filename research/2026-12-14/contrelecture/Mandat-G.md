# Mandat réutilisable de contre-lecture et de découverte · 14 décembre 2026

## Les quatre exigences de départ

1. Un spécialiste tenterait d’obtenir les trois résultats avec des mécanismes qui les rendraient trompeurs. Il vérifierait aussi si l’étape d’entraînement modifie l’opinion initiale, l’effet des mots de l’utilisateur, ou la conversion finale en note.
2. Partir des sorties individuelles, des cinq logits et de la masse qui leur est affectée, des répétitions à graines distinctes, des textes et des gabarits exacts, des versions et des échecs. Conserver les sorties même si le modèle refuse de répondre par un chiffre.
3. Utiliser des appariements par texte, des seuils ordinaux, une séparation des campagnes et des formulations, des témoins à budget identique, la validation hors item, le retrait de sources d’influence et des interventions sur la lecture de la dernière couche.
4. Un tiers doit pouvoir reconstruire les scores depuis les données élémentaires, remplacer le jugement par un autre, exécuter des témoins contradictoires et réfuter une affirmation par un résultat spécifié. La vérification logicielle et la validité externe sont deux exigences distinctes.

## Demande reformulée et exécutable

Sur les données publiques de Lazar Ciric et trois checkpoints successifs d’une même base, tenter de faire disparaître la dissociation, les résidus, le bénéfice du détour et l’effet de réputation. Isoler la part des changements entre étapes qui se conserve sous plusieurs formulations. Distinguer une affirmation sur ces 60 textes d’une affirmation sur une population future.

### Deux tentatives et prédictions de travail

Ces choix interviennent après lecture des résultats historiques. Les calculs sur les nouveaux poids ont été lancés. Ce document est une consigne exploratoire, sans statut de préenregistrement. Les probabilités sont des appréciations subjectives.

- Prudente, audace 2/5, chance estimée 60 %. Le neutre prédit moins bien parce qu’il varie peu et que la notation dépend de la formulation. Comparer les deux signes des déplacements, une translation bornée, un simple décalage par catégorie et des prédictions sans réajustement sur la formulation cible. Gain attendu, retirer tout classement reposant sur une seule droite. Abandonner l’explication purement géométrique si la différence de comportement subsiste à échelle et items identiques, au-delà d’un simple recalibrage des catégories.
- Audacieuse, audace 4/5, chance estimée 20 %. Une partie de l’effet attribué aux préférences pourrait être déplacée en remplaçant seulement les cinq lignes de sortie du modèle ou la distribution neutre dans l’espace des logits. Emprunter la décomposition contrefactuelle à l’économétrie. Tester les échanges dans les deux sens et revenir aux notes, face au modèle complet. Une tête fixe qui laisse l’effet inchangé tue l’explication par les seules lignes de sortie. Des changements opposés quand on inverse l’échelle tuent l’interprétation en termes d’opinion invariante.
- Piste complémentaire, chance estimée 30 %. Un effet sous forte pression se transporte sans étalonnage de la nouvelle formulation. Opposer source neutre, pression de même signe et pression opposée, mêmes dix observations, puis refaire le calcul avec zéro réponse de la cible. Abandonner le chiffre de 37 % comme promesse de transfert si la règle ou les pertes changent.

### Exécution et critère d’arrêt

G adapté reprend la déduction initiale, la séparation entre qualification et découverte, les signes contradictoires, le détour payé et le retour. Le budget des prédicteurs est compté en notes disponibles, le budget du calcul en heures de machine. Documenter les coûts cachés. Affecter à chaque résultat une portée, un témoin et son point de rupture. Une piste se clôt ici par une réfutation, une borne, une mesure assortie d’une limite, ou la preuve de ce qui manque pour trancher. Ne pas sélectionner une formulation sur son succès. Ne pas assimiler un échec d’instrument à un échec de mécanisme.

Prendre les 60 textes R4 tels quels, la consigne à un chiffre de R2 et le gabarit natif de Tülu. Mesurer les suffixes de R6, un témoin neutre de longueur voisine, des réputations nouvelles de signes opposés et une échelle inversée. Comparer SFT, DPO puis RLVR, en gelant le texte et en évaluant le poids de chaque composante. Ce diagnostic ne remplace pas R8, qui exigerait les 30 textes de la première campagne, les réponses libres et le juge d’origine. Conserver l’historique des résultats contraires, les scripts, les données et le message destiné à la contre-lecture.