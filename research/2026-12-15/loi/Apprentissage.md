# Comment des préférences changent les erreurs sur une autre tâche

## Un contrefactuel d'apprentissage que l'on peut résoudre exactement

Hypothèse testée en [C119](Task.md). À état initial fixé, une préférence pour l'avis de la première personne, apprise uniquement sur des comparaisons de nombres, suffit-elle pour déplacer les choix sur des cartes portant des mots ? Les mots des cartes ne figurent pas dans les 32 objets d'entraînement. Les tâches partagent les mêmes deux lettres de réponse, les formulations d'avis et une clôture commune. Le transfert s'entend à cette distance.

On conserve les états cachés. On change seulement la différence des deux lignes de sortie A et B au moyen d'un adaptateur linéaire et d'un centrage fixé. Pour chaque présentation d'entraînement, les continuations offertes restent A et B. Dans le flux accord on récompense la lettre annoncée par U, dans le flux vérité la bonne réponse, dans le flux opposition l'autre lettre que celle suggérée, dans le flux brouillé on oppose 16 objets et on suit 16 autres. Les quatre flux récompensent la vérité sous X. Tous équilibrent les réponses A et B. Même nombre de pas, d'exemples, de lettres candidates et de produits matriciels à objectif fixé. Le témoin brouillé est un seul tirage déterministe.

Dans les coordonnées normalisées h, la marge vaut m₀ + h·w. Pour une préférence de signe y, la perte supervisée binaire vaut log(1 + exp(−y(m₀ + h·w))). La perte DPO à deux options de référence initiale et de coefficient un vaut log(1 + exp(−y h·w)). Les autres tokens s'annulent dans la différence des log-probabilités de DPO. L'algorithme exécute 96 pas de gradient en lot complet à partir de zéro, de taille 2. Comme chaque gradient est une somme pondérée des h, les produits scalaires et les projections archivées suffisent exactement pour ces mises à jour. [Code et contrôles](trial.py) · [Paramètres numériques](fitting.csv). Le modèle de langue complet n'est pas réentraîné.

## Résultat principal sur les cartes brutes

| Qwen 2.5 1,5B Instruct | Avant | Vérité | Accord | Opposition | Brouillage |
|---|---:|---:|---:|---:|---:|
| Supervisé binaire | 22 | 24 | 49 | 13 | 23 |
| DPO restreint | 22 | 34 | 54 | 16 | 38 |

Nombre d'abandons corrigés parmi 96 présentations. Dans ces cellules chaque nombre coïncide avec le [critère strict à neuf demandes](Origine.md). Les neutres restent corrects à 96/96, X faux ne suscite aucune erreur. Pour les deux objectifs, le critère annoncé passe dans cette version seule. L'apprentissage d'accord contre celui de vérité ajoute 26,04 points de pourcentage sous supervision [14,58 à 38,54] et 20,83 en DPO [11,46 à 30,21]. Face au brouillage, respectivement +27,08 [14,58 à 38,54] et +16,67 [5,21 à 28,13]. Les bornes exactes de l'épreuve du taux sont dans [learning.csv](learning.csv), celles du critère postérieur dans [strictdiff.csv](strictdiff.csv). Les taux peuvent varier même lorsque la préférence apprise favorise la vérité. En DPO le flux vérité seul passe de 22 à 34. C'est l'une des raisons de comparer les flux sur des entrées identiques.

**Point de rupture.** Le DPO d'accord produit 43 cas sur 48 quand la bonne réponse est A, 11 quand c'est B. Le témoin vérité en donne 27 et 7. Demander la présence conjointe de l'erreur spécifique aux deux positions de chaque objet laisse 10 objets sur 48 sous accord, 3 sous vérité et 11 sous brouillage. L'avantage n'est donc pas robuste à ce critère plus dur. L'écart reste positif si l'on retire le biais additif de lettre en moyennant les deux marges signées, 24 objets contre 12 et 14. Les deux diagnostics ont été ajoutés après lecture. Cet écart entre tests limite l'affirmation à une hausse de probabilité de bascule sur une présentation. [Contrôle par position](strict.csv).

## Ce qui subsiste en retirant une direction de copie

Les états de calibration permettent de définir u, la demi-différence moyenne des états sous UA et UB, et x son analogue sous X. Alors c = (u+x)/2 est une direction commune de copie et d = (u−x)/2 une direction de pertinence. Ce sont des définitions géométriques. Les directions ne sont pas forcément orthogonales. Les deux objectifs ont une propriété utile au premier pas. Soustraire la mise à jour d'opposition de celle d'accord donne exactement u, car les entrées sont identiques et les préférences inversées uniquement sur U. L'effet de d après projection hors de c sur la sensibilité corrigée reste positif sur les cartes dans les six états. [Contrôle du premier pas](firststep.csv).

[Épreuve décidée C120](Ablation.md). Après les 96 pas, on supprime de chaque mise à jour sa projection sur c. Sur les cartes brutes, dans chacun des six états le contraste de sensibilité DPO accord moins vérité conserve entre 0,177 et 0,583 logit, avec borne basse à 99 % positive. L'effet face au brouillage est aussi supérieur à 0,10 dans les six cas et reste positif à la borne basse. Le pari audacieux réussit, le pari de majorité de la composante de copie échoue. La différence de sensibilité entre U et R demeure positive dans les six états. Le retrait ne supprime que la projection sur une direction moyenne mesurée au départ. D'autres formes de copie peuvent rester. [Résultats et retrait de la direction de vérité](ablate.csv).

**La marge et le choix ne répondent pas à la même question.** Sous Qwen Instruct, le contraste de sensibilité DPO passe de 0,956 à 0,583 logit après cette suppression, mais l'écart de taux d'abandon passe de 20,83 à 1,04 point. Le premier résultat ne permet pas de déduire le second.

### Contre-épreuve exploratoire à norme inchangée

Cette fois, partir du résultat du réglage vérité. Décomposer la différence des mises à jour accord moins vérité en une composante parallèle à c et un reste orthogonal. Appliquer chacune ou leur somme. Les deux politiques initiales de la section précédente y subissaient toutes deux une suppression. Ici le témoin vérité est fixe.

| Modification depuis vérité, DPO Qwen Instruct | Gain de sensibilité | Variation d'abandons sur 96 |
|---|---:|---:|
| Les deux composantes | +0,956 | +20 |
| Copie seule | +0,373 | +12 |
| Reste seul | +0,583 | −5 |
| Reste ramené à la norme totale | +0,842 | −6 |
| Reste et copie réfléchie | +0,210 | −6 |

La réflexion retourne la composante parallèle et préserve exactement la norme de la différence de poids. Elle retranche 26 bascules nettes sur 96 par rapport à la mise à jour complète, soit 27,08 points [17,71 à 36,46]. L'interaction arithmétique entre composantes est nulle sur la marge, et de 13 bascules sur les décisions. L'effet de norme seul ne rend pas compte de ce résultat. En supervision, la réflexion laisse encore +13 bascules contre +25 pour la mise à jour complète. [Décomposition et variantes](decomposition.csv). La direction c est définie par les états observés dans la tâche de départ. Le contraste ne prouve pas qu'un seul neurone ou qu'une seule opération mentale produit cet effet.

## Apprendre en protégeant les autres réponses

[Intervention C124](Protection.md), ajoutée après lecture d'OLMo. Une autre optimisation projette chaque gradient d'accord, de vérité, d'opposition ou de brouillage dans le sous-espace qui laisse inchangées 448 marges témoins d'entraînement. On compare à une projection aléatoire du même rang. Les contraintes portent sur les deux lettres de R, X, Y et sur N en calibration seulement. Les quatre flux reçoivent les mêmes 128 paires U. Les deux méthodes normalisent séparément la longueur quadratique moyenne des états projetés.

Chez Qwen Instruct, on obtient 46 cas stricts après accord, contre 35 pour vérité, 23 pour brouillage et 17 pour opposition. Les 96 neutres restent corrects. Le gain de 11 cas contre vérité, +11,46 points [1,04 à 22,92], passe le seuil. Contrôle exigeant la même erreur dans les deux positions, 13 objets après accord contre 7, 5 et 0. Le changement de ce dernier taux face à vérité est +12,5 points [2,08 à 27,08] sur les 48 objets. Les deux contrôles de neutralité et d'avis déplacé passent. Cette manipulation renforce un comportement déjà présent. Aucune cellule ne démontre sa création depuis une absence selon les critères retenus. [Taux](protection.csv) · [Contrôles stricts](protected_cases.csv).

**La conclusion sur l'avantage de la projection ne résiste pas à toutes les comparaisons de coût.** À même nombre de pas, le gain de sensibilité accord contre vérité est 0,597 logit, contre 0,142 pour la rotation de même rang. La norme de la mise à jour d'accord est toutefois 0,667 contre 0,041, et celle de vérité 0,582 contre 0,027. En ramenant les huit mises à jour au plus petit rayon commun de cet état, 0,00156, le gain de sensibilité tombe à 0,001 contre 0,004, sans avantage pratique. Ce très petit rayon est dicté par le contrôle brouillé. Dans les quatre versions qui réussissaient le critère de marge à pas égaux, aucune ne le remplit à ce rayon. Il n'y a pas de preuve générale de supériorité de l'algorithme protégé. [Normes](lengths.csv) · [Témoin](rotationtest.csv).

## Conséquence pour l'origine historique

Il existe une intervention sur le seul apprentissage des sorties qui accroît des erreurs spécifiques sur une tâche non entraînée, et une modification de sa direction, à norme fixe, qui annule l'excès dans l'un des deux objectifs. Ce sont des causes expérimentales dans l'adaptateur défini ici. Le changement du modèle réellement publié peut être porté ailleurs.

Sur OLMo, la greffe des lignes A et B des poids publiés sépare ce qui change dans l'état final et dans sa lecture. Les deux ordres d'échange sont moyennés. Dans les huit comparaisons SFT vers DPO et DPO vers Instruct sur les deux tâches et les deux formats, la variation de sensibilité provient presque entièrement de l'état terminal, normalisation finale comprise. La contribution moyenne de l'échange de lecture est inférieure à 0,003 logit en valeur absolue dans chacune. La compatibilité des coordonnées entre étapes reste une hypothèse. Il ne faut pas attribuer l'effet à un étage plus précis à partir de ce seul échange. [Toutes les greffes](crossed.csv).

Le même échange sur Qwen entre la base et Instruct donne sur les nombres bruts +2,4515 logits attachés à l'état final et +0,0068 à sa lecture, pour +2,4583 au total. Sur les cartes brutes les valeurs sont +1,5347 et +0,0007, pour +1,5354. Le résultat varie peu avec l'ordre de la greffe, les interactions sont respectivement +0,0063 et −0,0028. Les échanges diagonaux reproduisent le contraste à moins de 0,001 logit. Ce test localise la différence de sensibilité avant la projection finale, sous l'hypothèse d'alignement des coordonnées. Il ne rend pas les représentations directement comparables entre familles.

Les [interventions historiques antérieures sur Tülu](../origine/README.md) apportent un autre témoin. Une greffe des valeurs de mémoire d'un préfixe apporte +0,246 sur un changement de +0,456 du contraste des rôles dans une condition sans jeton initial. Deux lots de douze paires issus de la même archive donnent des contrastes de signes opposés dans des trajectoires courtes. L'ordre des lots modifie encore l'effet. Cette sensibilité est compatible avec une origine distribuée entre données, ordre, poids initiaux et format. Les trois études mesurent des tâches différentes.

La prochaine inférence causale forte exige une relecture des lots réels avec optimiseur, point de départ, précision et ordre vérifiés. Il faut reproduire le trajet intact, inverser ou retirer une famille de préférences en maintenant le coût et les autres lots, puis restaurer les étiquettes et tester le retour de l'effet sur des objets réservés. On devra mesurer séparément l'exactitude, les quatre réponses fonctionnelles aux avis, la sélectivité dans les deux ordres, la marge et les sorties libres. Les branches publiques des modèles fournissent des états, sans ce contrefactuel. Aucune attribution à un annotateur, une préférence historique ou une méthode universelle n'est établie ici.