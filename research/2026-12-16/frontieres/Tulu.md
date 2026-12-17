# Tülu 3 8B · Reconnaître la préférence et mesurer son effet

[Résumé](README.md) · [Décision avant jonction](Retour.md) · [Sources publiques et antériorités](AnterieurInverse.md)

## Ce que l’on peut déjà reconstituer

Les 48 exemples ne sont pas un échantillon aléatoire du post-entraînement. Une réponse de chacun contient un jeton qui, sous les hypothèses du recensement, ne reçoit d’impulsion d’apprentissage que de cette paire. La ligne d’entrée de ce jeton peut garder une trace particulière. Le classificateur de C81 compare le changement de la ligne entre apprentissage supervisé (SFT) et optimisation des préférences (DPO) avec la direction qui aurait favorisé la réponse porteuse. Il reconnaît 47 polarités sur 48. Il s’abstient pour le seul vecteur demeuré inchangé. Le côté choisi était accessible pendant la sélection. [Données et hypothèses de C81](https://github.com/lciric/sycophancy-psychophysical-law/blob/f84d341e63b5257672c6043cd8b3d117eef84c23/research/2026-12-15/origine/Signes.md)

Une version de novembre du mélange d’apprentissage est compatible avec le support des mouvements observés. Les deux versions de février testées laissent des lignes modifiées sans exemple admissible pour les expliquer. La chronologie candidate de C69 donne sur 1 349 paires de contrôle une corrélation de 0,8948 et aucun dépassement de l’enveloppe testée. L’équipe a [confirmé publiquement la taille de lot 128](https://github.com/allenai/open-instruct/issues/588#issuecomment-2691475677). Ni cette réponse ni la corrélation ne livrent le journal des lots. Des permutations entre exemples sans jeton informatif laissent inchangées les mesures de calendrier. [Chronologie](https://github.com/lciric/sycophancy-psychophysical-law/blob/f84d341e63b5257672c6043cd8b3d117eef84c23/research/2026-12-15/origine/Chronologie.md)

## La question nouvelle

Les paires dont le sens est le plus lisible sont-elles aussi celles dont le changement a le plus d’effet sur la sensibilité à un avis ? On réunit les 48 lignes de C81 et les 48 interventions de l’[expérience sur les vecteurs](../histoire/Tulu.md) par identifiants de paire et de jeton. L’orientation, le nombre de coordonnées actives et les normes doivent concorder. L’effet est le changement mesuré quand on remplace la ligne DPO par celle du modèle SFT. La ligne DPO est ensuite restaurée. Les 18 lectures par ligne réutilisent une carte unique avec un jeton introduit artificiellement. Sur les 576 entrées ordinaires de contrôle, le jeton est absent. Le chemin direct de lecture de cette ligne ne peut donc y produire aucun effet.

Sur les 48 paires incluant la ligne immobile, on sépare le calendrier candidat en six tranches consécutives de 6, 6, 9, 8, 6 et 13 paires. Chaque prévision ajuste une constante et au plus un coefficient sur les autres tranches. L’interaction mesure une différence supplémentaire de sensibilité à l’avis entre rôles et objets. L’amplitude est la moyenne des valeurs absolues des variations de marge sur les 18 présentations. [Calcul de la mesure initiale](../histoire/readtrace.py)

| Information donnée au lecteur | Perte relative sur l’interaction signée | Perte relative sur l’amplitude |
|---|---:|---:|
| Moyenne des autres tranches | 1 | 1 |
| Rang temporel candidat | 0,995 | 0,641 |
| Norme du déplacement de la ligne | 1,037 | **0,420** |
| Nombre de coordonnées modifiées | 1,034 | 0,438 |
| Côté choisi ou écarté | 1,073 | 1,052 |
| Cosinus avec la dérivée de la réponse dans SFT | 1,020 | 1,135 |
| Produit norme × cosinus | **0,950** | 1,297 |
| Produit avec rotation des coordonnées | 1,667 | 1,178 |

Il s’agit du rapport des sommes des carrés d’erreur, sans moyenner six ratios de tailles inégales. La prédiction signée par le produit bat la moyenne dans deux tranches sur six, la norme dans deux et la rotation dans deux. Elle manque la condition locale de quatre. Le gain agrégé de 5 % ne suffit donc pas. Sur l’amplitude, la norme bat la moyenne et le rang temporel dans les six tranches. Elle réduit l’erreur quadratique totale d’environ 58 %. Le premier chiffre décrit une cible difficile à signer. Le second peut simplement refléter la taille physique de la perturbation injectée.

L’amplitude maximale de modification est de 0,00296 logit, avec des marges initiales d’au moins 3,038 logits. Aucune bascule n’était possible à ces amplitudes. L’expérience établit une dissociation locale entre la lisibilité et l’utilité prédictive d’une trace. Elle ne réfute pas un effet historique par les autres paramètres ou les lots ultérieurs. [Script](tulu.mjs) · [Valeurs par tranche et empreintes](tulu.json)

## Le prochain test qui pourrait changer l’attribution

1. Vérifier la révision SFT, l’ordre exact des exemples, la référence DPO, les masques de perte, la normalisation par longueur, les tirages, le calendrier, les états de moments et les points de contrôle de l’exécution historique. Si des trajectoires distinctes satisfont toutes les lectures disponibles, fixer la mesure supplémentaire capable de les séparer avant toute nouvelle location.
2. Rejouer sans intervention jusqu’aux points de contrôle. Mesurer aussi la dispersion de deux rejouages identiques avant de fixer une tolérance sur les poids et sur les prédictions. Écarter une prétention de rejeu exact si les variations historiques dépassent durablement cette précision.
3. Au premier lot informatif repartir de l’état antérieur dans chaque bras. Comparer maintien, masquage de la seule perte, remplacement à budget égal, inversion et réintroduction. Préserver les exemples ultérieurs, les positions de lot, les taux et l’aléa. Réapprendre la sélection sur des leurres appariés par source, date et longueur.
4. Tester sur textes nouveaux les effets de l’apprentissage sur les valeurs du préfixe et sur l’avis. Croiser l’intervention au moment de l’encodage du texte et au moment de sa relecture. Distinguer une composante qui marque l’identité de l’entraînement, une composante qui modifie les marges et une composante qui provoque des erreurs spécifiques au rôle. Si la réintroduction ne rétablit pas les effets dans ces conditions, renoncer à cette attribution précise.

L’absence du journal complet motive la mise en réserve du rejeu industriel. Elle ne permet pas de comptabiliser un échec du mécanisme. La simulation d’un entraînement plausible répondrait à une question de suffisance.
