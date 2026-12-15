# C90 · Le signe est informatif, l'emplacement des mouvements l'est beaucoup moins

[Plan C75](Plan-calibrage.md) · [Calcul des dérivées](calibrate.py) · [Contrôle numérique](calib_scores.py) · [Matrice numérique](mesures/calib.f32.gz) · [Sélection](mesures/calib.json)

Les 16 impulsions vont de la position candidate 60 à 249 sur 2 104. Chacune a une ligne de 4 096 coefficients d'entrée sollicitée par une seule paire. Aucune de ces lignes ne figure dans les entrées de l'épreuve comportementale. Les dérivées sont celles du modèle supervisé au départ. Les contrôles contre une passe ordinaire diffèrent de moins de 0,000001. Le premier essai technique, limité aux 256 premières candidates, ne fournissait pas les seize cas. La sélection définitive parcourt toutes les candidates.

Sur 65 536 coefficients, 7 624 changent. La règle nominale en annonce 7 935 et retrouve exactement la valeur finale de **6 614 coefficients modifiés**. Le score F divise deux fois ce nombre par la somme des effectifs annoncés et observés. L'accord général vaut 97,98 %, contre 88,37 % pour l'immobilité. F vaut 0,8502, entre 0,8442 et 0,8583 après retrait de chaque paire, mais les performances par paire vont de 0,535 à 0,966. Les coefficients ne sont pas autant d'observations indépendantes.

| Règle | F sans réglage | F après choix de l'échelle sur les 15 autres paires |
|---|---:|---:|
| Préférence orientée | **0,8502** | **0,8543** |
| Ajout du jeton initial BOS | 0,7800 | 0,7840 |
| Orientation inverse | 0,0375 | 0,0371 |
| Rotation des coordonnées | 0,4461 | 0,4457 |
| Sans le signe de chaque étiquette | 0,5507 | 0,5531 |

**Les critères de valeur et de format passent.** L'écart de 0,0701 avec BOS dépasse les 0,05 demandés. La validation choisit un gradient multiplié par un quart à chaque retrait pour la règle orientée, à la limite basse de la grille. Ne pas en déduire une constante historique. Employer la somme des log-probabilités donne encore 0,8490. Le calendrier relatif réglé obtient 0,8403, contre 0,4680 pour une seule date commune au même budget de 16 possibilités.

**La date précise échoue.** Avancer d'un lot donne 0,8535, supérieur à la règle de base même après chacun des retraits. Retarder d'un lot donne 0,8070. Les décalages de dix lots donnent 0,7574 et 0,7143. La variante à 1 683 pas internes d'échauffement donne 0,8508. Quand la sortie est simulée par la règle de base, F vaut 1 sur sa propre sortie et 0,9823 pour la variante avancée d'un lot. L'instrument n'est donc pas complètement insensible à cette distinction. Une petite erreur de gradient ou de recette peut suffire à déplacer son optimum.

## Contre-épreuve après lecture des résultats

Même le gradient inversé prédit beaucoup de changements. Sur une ligne rare, Adam sature et la distance au seuil d'arrondi varie avec la grandeur du poids de départ. Le [contrôle supplémentaire](window_scores.py) dissocie trois tâches. On conserve les mêmes dénominateurs et l'on exige successivement le mouvement, son sens, puis sa valeur finale exacte.

| Prédicteur | F mouvement | F mouvement et sens | F valeur exacte |
|---|---:|---:|---:|
| Dérivée orientée | 0,9795 | 0,9282 | 0,8502 |
| Seulement son signe, amplitude 1 | 0,9794 | 0,9280 | 0,8490 |
| Toujours +1 | 0,9783 | 0,4913 | 0,4446 |
| Rotation | 0,9778 | 0,4894 | 0,4461 |
| Dérivée inversée | 0,9777 | 0,0514 | 0,0375 |

**Même une poussée positive sans lecture de la réponse retrouve 7 615 des 7 624 emplacements modifiés**, avec 7 944 annoncés. Il suffit de connaître les poids initiaux, la date candidate, la ligne et la dynamique supposée. La dérivée orientée retrouve 7 620 emplacements, dont 7 221 au bon signe et 6 614 à la bonne valeur. Son amplitude réelle apporte six valeurs exactes de plus que le simple signe sur ces 16 cas. L'effet attribuable au sens des préférences est bien mieux défendu que l'identification de la norme du gradient ou de l'optimiseur exact. La localisation d'une ligne active parmi le vocabulaire reste une autre épreuve.

[Résultats complets](calculs/calib_grid.csv) · [Par paire](calculs/calib_rows.csv) · [Réglage](calculs/calib_cv.csv) · [Témoins synthétiques](calculs/calib_synthetic.csv) · [Décomposition](calculs/window.csv)
