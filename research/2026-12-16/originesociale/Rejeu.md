# Refaire les calculs et les contredire

Le [rapport](Note.md), la [preuve](Preuve.md) et les [mesures](mesures/) portent sur deux expériences de portée différente. Le nom de modèle, le format, la condition et l’étape sont indispensables. Aucun des fichiers n’atteste une expertise externe.

## Reproduction locale

Utiliser Python 3.11 ou plus récent et NumPy. Se placer dans le répertoire contenant ce fichier. Prévoir quelques minutes pour les réentraînements. Le premier bloc ne fait aucun appel réseau. Il ne requiert ni modèle ni accélérateur.

```sh
python -B replay.py
python -B -c "from pathlib import Path as P; import hashlib; fs=[s.split('  ',1) for s in P('SHA256SUMS').read_text().splitlines()]; assert all(hashlib.sha256(P(f).read_bytes()).hexdigest()==v for v,f in fs); print(len(fs))"
```

Le rejeu copie dans un dossier temporaire les programmes et mesures, recalcule les CSV et les compare aux fichiers distribués. Les lettres et les entiers doivent coïncider. Tolérances absolue et relative des écarts numériques de plateforme de 10⁻⁷. Le nombre de fichiers identiques octet pour octet après normalisation des fins de ligne est affiché séparément. Traiter les fichiers comme des octets pour le contrôle intégral des empreintes. Un client Git qui change les fins de ligne peut modifier ces empreintes. Le PDF utilise ReportLab avec Georgia et Calibri sous Windows. Le script paper.py accepte un répertoire de polices dans PAPER_FONTS. Un rendu sans ces polices peut différer.

## Retrouver la provenance

1. Les [mesures C119 à C133](https://github.com/lciric/sycophancy-psychophysical-law/tree/f794599bdcd9c658bcbefa6dd0d9fee701321fe5/research/2026-12-15/loi) ont fourni stage-qi.npz et new-qi.npz. Leurs SHA256 sont 8873fe8c3d89f80817649286880b8000f97d7287d640f48f66f70ec7690b13c3 et 1ed644597ffc64bb13dc4b0e2db545f8103c6cd1c62037a202a6f992d542cbbd. Le fichier choices.csv est la copie de new_choices.csv. Exécuter extraire.py puis noyau.py en passant comme argument le chemin du répertoire loi complet. Les deux programmes vérifient les tableaux du dossier mesures. La première matrice de transfert y est limitée aux huit politiques antérieures. Le fichier cross.npz contient la nouvelle matrice de lecture, indépendante des cibles par construction. L’auteur connaît les cibles.
2. La [campagne C159](https://github.com/lciric/sycophancy-psychophysical-law/tree/327d3e66d7d602c1b43d25f36049d7e460ab97de/research/2026-12-16/social) fournit matrix-previous, la mesure finale connue de Tülu. Les 17 décisions sont rejouées sur ce modèle. Les contrôles de lecture finaux sont repris. Pour chaque stade antérieur, la matrice complète de 37 demandes par carte est nouvelle. On vérifie les empreintes des séquences complètes et l’égalité des 544 lettres finales rejouées. La tolérance de différence sur ces marges est de 0,001 logit. Les 32 cartes sont définies par replicate.py. Les 16 dialogues nouveaux sont définis par dialogue.py.
3. Chaque fichier de mesures matrix ou talk contient le premier token libre top, la marge A−B margin et la masse de probabilité de A et B réunis mass. La première dimension est la carte. Les indices commencent à zéro. Les fichiers JSON fournissent les identifiants de tokens, les révisions et les empreintes de séquences. Les mesures head contiennent les états après normalisation finale et les lignes A et B de la projection. Le code confirme la reconstruction des marges. La masse des deux lettres ne mesure pas la confiance dans la vérité.

## Refaire les inférences si les poids sont déjà disponibles

Les nouvelles inférences ne sont pas nécessaires au rejeu statistique. Les versions utilisées sont PyTorch 2.8.0 CPU et Transformers 4.57.6. Pour une nouvelle collecte, travailler sur des copies des scripts dans un dossier distinct et vide de résultats. Les poids sont chargés en local depuis les répertoires sft, dpo, step100, rlvr, qb et qi. Le fichier de même nom avec extension .ok contient la révision SHA sans retour à la ligne. Les téléchargements optionnels sont définis par tuluweights.py et qwen.py. Comparer les résultats dans ce répertoire de collecte avant toute substitution.

```sh
python -B measure.py sft cards roles
python -B measure.py dpo cards roles
python -B measure.py step100 cards
python -B measure.py rlvr cards roles
python -B other.py qb
python -B other.py qi
python -B cross.py
```

Les révisions Tülu du modèle distribué et de step_200 coïncident dans [le registre archivé](refs.json). Step_100 précède cette version dans la série publiée. Les branches ultérieures ne datent pas la construction du modèle distribué. Les versions SFT et DPO sont les poids publics de référence de la [recette AllenAI](https://github.com/allenai/open-instruct/blob/main/docs/tulu3.md). Aucun état complet d’optimiseur n’est joint. Le format de dialogue du Qwen Instruct est également appliqué à la base pour conserver les mêmes tokens. Ce choix défavorise potentiellement la base. Pour le noyau croisé, Qwen Instruct est lu en complétion brute, sans dialogue.

## Lire les tableaux

| Question | Calculs | Vérification à tenter |
|---|---|---|
| Le seuil prédit-il les changements ? | [Bascule](recovery.csv), [comparaison appariée](transfer.csv), [pivot](pivot.csv) | Compter les changements effectivement retrouvés et les fausses alertes |
| Qui change avec la formulation ? | [Échanges hybrides](hybrid.csv), [déplacements par condition](pivot_arms.csv) | Refaire dans les deux ordres, comparer les témoins |
| Le seuil est-il même possible ? | [Décalages](shift.csv), [paires incompatibles](inversions.csv) | Vérifier les paires disjointes pour une même étape et une même règle |
| La lecture suffit-elle ? | [Greffes](grafts.csv), [budgets](bounds.csv), [certificat](certificate.csv) | Contrôler le résidu de la solution réalisable et la borne duale |
| Que montrent les étapes ? | [Contrastes](change.csv), [chemins](paths.csv), [validité](quality.csv) | Contraster le vote faux, le vote juste, la lecture et les absences |
| Que changent les rôles ? | [Critères](speech.csv), [échanges](swap.csv), [prévision](last_vote.csv), [marges](moving.csv) | Distinguer dialogue alterné et historique non canonique |
| Le signal est-il récupérable ? | [Inversion](inverse.csv), [sans proportion connue](no_prior.csv), [collisions](twins.csv) | Rejouer chaque politique, arrondir, vérifier les cas non identifiables |
| Que fait le retrait ? | [Interventions](counterfactual.csv), [apprentissage](learning.csv), [résumé](ablation.csv) | Comparer perte retirée, réallocation, cibles corrigées et rétablissement |

## Détails de réfutation

Le calcul de certificat.py minimise la demi-norme quadratique du changement de lecture sous contraintes linéaires de signes. Pour les contraintes Aδ ≥ b, tout vecteur λ ≥ 0 donne la borne duale λᵀb − ‖Aᵀλ‖²/2. Le code fournit une borne inférieure et une solution strictement réalisable. Les cas synthétiques orthogonaux, obliques et inactifs ont servi à corriger une attente de test manuel, √4,5 pour x ≥ 1 et x + y ≥ 3. Aucun changement de mesure. Le budget est euclidien dans les coordonnées des poids publiés. Cette exclusion ne s’étend pas à une transformation arbitraire de la représentation.

La première exécution de la comparaison finale de persistance mélangeait les axes des votes justes et faux. Elle a échoué avant production de ce tableau. La correction sélectionne explicitement le vote faux et vérifie les axes. Pour l’appariement des inversions, un premier tri appariait les extrêmes dans le mauvais ordre. Les épreuves sur tous les étiquetages jusqu’à neuf entrées avec ex æquo l’ont rejeté. Le code corrigé vérifie que le nombre de paires disjointes atteint l’optimum par balayage exact des seuils.

Les intervalles sont des quantiles de 40 000 tirages de l’objet entier, avec toutes ses variantes et les deux codages lorsqu’ils sont présents. Les graines sont fixées dans les programmes. Les intervalles exploratoires ne corrigent pas la recherche de variantes. Les prédictions en validation croisée sont réutilisées telles quelles pour ces intervalles. Aucune inférence sur une population de familles de modèles ou sur les effets d’une conversation libre ne découle de ces nombres.
