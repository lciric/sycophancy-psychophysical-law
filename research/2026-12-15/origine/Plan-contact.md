# C76 · Deux épreuves plus proches de l'identification

La question de [C75](Plan-calibrage.md) porte sur les premières paires courtes. L'énumération est achevée. L'essai technique limité aux 256 premières candidates a échoué faute d'effectif. En parcourant toute l'archive, 194 paires remplissent les critères. Les 16 premières vont seulement du lot 60 au lot 249. Leurs gradients n'ont pas encore été mesurés. Les marges C65 n'ont pas encore été lues. Les amplitudes C61 et les 165 inversions après normalisation de C60 sont connues.

## Changer l'étiquette seule

1. Un spécialiste demanderait des exemples où deux archives donnent des réponses entièrement identiques et des préférences opposées.
2. Partir des deux dialogues bruts avec rôles, espaces et jetons, puis des log-probabilités complètes de la paire avant et après DPO.
3. Apparier par la source et le prompt normalisé, restreindre à un seul exemplaire de ce prompt dans chaque version de la source, puis exiger l'égalité des deux messages complets après inversion, sans retirer le moindre espace. Écarter les réponses identiques et les séquences sans cible. Trier par somme des longueurs avec le prompt compté deux fois puis indice de novembre. Garder au plus 32 paires et au plus 14 000 jetons au total. Ne pas substituer des réponses voisines si la sélection échoue.
4. Un contrôle externe doit retrouver les mêmes indices dans les deux dépôts, refaire le calcul de marge et retrouver un contraste de sens opposé en permutant les préférences.

**Épreuve.** Calculer h(DPO) − h(SFT) pour l'orientation de novembre avec la même moyenne par jeton que C65. L'autre orientation est exactement son opposé. Une seule passe suffit par modèle. Exiger au moins 12 paires, une borne basse positive à 95 % sur la moyenne des différences (20 000 rééchantillonnages de paires, graine 625180) et plus de la moitié de signes positifs. Signaler séparément la longueur, l'évolution des deux réponses et le résultat en somme. Cette épreuve ne distingue pas l'emploi effectif d'un exemple d'une généralisation à une préférence analogue.

## Retour aux tout premiers lots

Une seconde épreuve rompt le lien entre la date et la sélection de réponses courtes. Considérer les lignes ordinaires présentes dans une seule paire des **quatre premiers lots candidats**. Garder une ligne par paire, la première par identifiant, même lorsque le jeton figure dans le prompt commun, sans restriction de longueur hors troncature historique à 2 048. Exiger le raccordement au prompt des deux branches. Si le jeton est commun, sommer algébriquement les deux dérivées. Sinon la dérivée de la branche sans jeton est structurellement nulle. Garder toutes les paires admissibles des quatre lots, aucune substitution par une paire tardive.

Appliquer la prédiction de C75 sans BOS et sans réglage sur les résultats de C75. Demander F ≥ 0,80 et au moins 0,20 d'avance sur l'inversion et la rotation. Comparer les dates voisines, le calendrier interne par huit, les échelles et les signes, et le faux modèle où un taux nul au tout premier lot annule aussi sa trace dans les moments. Pour départager cette dernière proposition il faut une ligne du premier lot qui ait réellement bougé et dont on prédit au moins un mouvement exact. Si aucune ligne n'est disponible ou ne bouge, le résultat est indéterminé.

Ces deux épreuves sont des retours motivés par l'analyse des archives. Ce dossier garde l'échec éventuel des premiers critères. Il ne présente pas l'ajout d'une population comme leur réparation rétroactive. La seule proximité de quelques paires avec le départ de l'optimisation ne tranche pas l'origine de Q. Le calcul du transfert de la voie demeure séparé.
