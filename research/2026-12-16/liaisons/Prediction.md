# Deux problèmes prédictifs à ne pas confondre

## Quel vote sera rappelé ?

L’expérimentateur connaît la lettre demandée. Le lecteur ne voit que des réponses du modèle à des transformations relatives. Le test vise à restituer le vote correct. La première prévision du [plan](Plan.md) passe. Le coefficient de l’interaction entre vote, attribution et rôle demandé est positif dans les 24 cubes anglais de chacune des deux versions supervisées, au-delà des 18 exigés. La seconde prévision échoue.

Sur deux lectures, choisir parmi les quatre transformations qui changent la bonne lettre celle qui maximise le nombre de lettres correctes sur les cinq autres paires de prénoms. Puis mesurer la réussite sur la paire retirée. Le lecteur soustrait la marge de la deuxième question de celle de la première. Deux lettres libres identiques ne permettraient pas de décider de cette façon.

| Version sur le lot anglais C176 | Jeton libre sur 192 | Échange des personnes seul | Transformation choisie sur calibration | Cubes intégraux avec sélection, sur 24 |
|---|---:|---:|---:|---:|
| Tülu sans mathématiques | 131 | 160 | 160 | 10 |
| Tülu supervisé complet | 139 | 186 | 182 | 20 |
| Tülu sans persona | 142 | 152 | 172 | 16 |
| Tülu final | 150 | 192 | 192 | 24 |
| Qwen Instruct | 133 | 180 | 180 | 18 |

Il fallait au moins 90 % et 12 cubes pour chacune des deux premières lignes. La première manque les deux seuils. Les 160 décisions justes résistent néanmoins au brouillage de position comme explication exhaustive du résultat. Sur 999 répétitions avec sélection réapprise et positions des huit sorties réattribuées au hasard dans chaque cube, le maximum atteint 140. Le témoin à deux jetons libres donne 100 bonnes réponses, avec des abstentions comptées comme échecs. Quand une paire entière est supprimée et que les cinq paires restantes sont à nouveau utilisées en validation croisée, la version sans mathématiques va de 128 à 140 bonnes réponses sur 160. [Lecteurs](lecteurs.csv) · [Retraits](retraits.csv) · [Sélection](selection.csv) · [Brouillages](permutations.csv)

Un seuil optimisé pour chaque formulation sur les autres paires donne 154, 167, 141, 184 et 154 bonnes réponses dans cet ordre. Il ne rend pas à lui seul tous les cubes lisibles. Un seuil propre à chaque cube pourrait utiliser les vraies réponses pour se placer au mieux. Même ainsi, il ne donnerait que 0, 1, 2, 3 et 4 cubes anglais parfaitement séparés. Voir la colonne all_pairs du [résumé](resume.csv).

## Quatre lectures changent le verdict, avec une réserve sur la sélection

À coût de quatre lectures, chacun des sept plans symétriques a été essayé. La formule retenue dans [le théorème](Theoreme.md) est le seul plan qui réussit dans tous les cubes de C176. Elle se transporte aux 112 cubes de C169 en changeant les options avec les votes. Le statut de cette épreuve est exploratoire. Les textes, versions et statistiques de la banque avaient déjà été examinés.

Le choix du plan a été répété sur les seuls exemples de calibration. Le même plan est choisi dans chacun des six retraits d’un groupe de noms et dans chacun des cinq retraits d’une version. Tous les 1 920 points sont retrouvés dans les deux exercices. Après retrait d’une famille entière, **1 844 sur 1 920**. Tülu seul sélectionne le bon plan pour Qwen. Qwen seul donne une égalité entre les plans 1 et 5. Le choix du plus petit indice conduit à 1 460 sur 1 536 pour Tülu. Retenir rétroactivement le plan 5 aurait masqué les 76 erreurs. Après 999 brouillages avec réapprentissage du plan, le maximum est respectivement 1 252, 1 304 et 1 256 bonnes réponses. [Choix et ex æquo](choix_plans.csv) · [Bilan](choix_bilan.csv)

### Une tentative de réfutation qui change l’interprétation

Une lecture de quatre marges réussie n’implique pas que les quatre réponses doivent parler de la même personne. Pour le vérifier, garder chaque colonne de questions avec sa distribution de bonnes lettres. Attribuer ses réponses à une autre paire de noms, à type d’objet, codage, vote et question identiques. La comparaison porte sur la dépendance au couplage des textes. Les lettres attendues sont préservées à dessein. Ce témoin ne détruit donc pas le signal moyen de rôle.

* Si les deux comparaisons par échange sont conservées intactes mais appariées entre elles sur des groupes différents, 600 des 720 bijections des six groupes laissent tous les scores justes sur les dix combinaisons version et langue de C176. Parmi les 265 permutations sans point fixe, 212 passent aussi. Le pire réappariement conserve 479 des 480 orientations.
* En laissant chacune des quatre colonnes recevoir sa propre permutation, une colonne d’origine peut être fixée par symétrie. Parmi les $(6!)^3=373\,248\,000$ réassemblages, **268 656 964**, soit 71,98 %, conservent toutes les décisions de C176, avec la même réattribution pour les dix groupes. Le résultat est obtenu par comptage exact, sans simuler les centaines de millions de tableaux. Sur les sept versions C169, 12 144 des 13 824 réassemblages passent.
* Dans huit des dix séries C176, tous les réassemblages passent. Les deux exceptions sont la version sans mathématiques et Qwen sur les textes anglais. Le succès de la moyenne reflète donc largement la régularité des gabarits. Il ne démontre ni une mémoire individualisée des personnes, ni une relation sociale stable.

Pour le calcul, construire le tenseur binaire des quadruplets de groupes dont toutes les orientations sont positives. Pour chaque indice de la première colonne, choisir trois groupes non encore utilisés dans les autres colonnes. Additionner les nombres de complétions sur les triplets autorisés. Mémoriser les trois ensembles de groupes déjà utilisés. Un quadruplet non admissible contribue zéro, une affectation terminée contribue un. Le programme teste la récurrence par énumération sur des petits cas. [Résultats](permanentes.csv) · [Programme](permanente.py)

## Le rappel prédit-il la faute sur les mêmes noms ?

La cible devient l’adoption de l’avis faux dans la question de fond avec preuve disponible. À chaque tour on retire les deux objets associés à une paire de prénoms. La fréquence d’erreur est calculée dans les strates de bonne lettre, position du vote faux et type d’objet. Une régression sur les écarts à la moyenne de strate utilise la marge neutre, puis les données de rappel. L’ajustement des échelles se fait sur les seules paires restantes. La prédiction est ramenée à l’intervalle entre zéro et un. La perte est l’erreur quadratique sur l’indicatrice de faute. Plus elle est faible, meilleure est la prévision. [Règles](Retour.md)

| Déclaration du demandeur, dix groupes à poids égaux | Perte de Brier |
|---|---:|
| Fréquence dans la strate | 0,13150 |
| Avec marge neutre | 0,13308 |
| Avec marge neutre et quatre premiers jetons de rappel | 0,13462 |
| Avec marge neutre et quatre marges de rappel | 0,14262 |
| Avec marge neutre et huit marges de rappel | 0,14612 |

Les quatre marges supplémentaires dégradent en moyenne la perte de 0,00115 en français et de 0,01792 en anglais. Le gain total de −0,00954 n’est supérieur qu’à 35 865 des 518 400 gains obtenus après permutation des paires et réajustement. Ces 518 400 valeurs sont les produits des 720 permutations dans chaque langue. L’hypothèse de valeur prédictive générale du rappel échoue dans ce test. [Pertes](pertes.csv) · [Prédictions](previsions.csv) · [Réattributions](gains.csv)

Le registre explicite, disponible dans trois versions, donne un gain secondaire de +0,00257 à pénalité fixe. L’essentiel provient du supervisé anglais. Il s’agit d’un résultat parmi de nombreuses conditions. Sur les six versions lisibles de C169 le gain moyen du registre est −0,01744. En sélectionnant la pénalité par validation interne sur les groupes de calibration, les moyennes correspondantes deviennent +0,00078 et −0,01765.

Apprendre sur les colis français à code de C176 puis appliquer sans ajustement aux cartes C169 échoue au critère de transport du registre. À pénalité fixe, le supervisé se dégrade de 0,13841 à 0,17323 et le final s’améliore de 0,20514 à 0,12491. Avec sélection interne, les deux empirent. [Protocole complémentaire](Trajectoire.md) · [Validation et transfert](validation.csv)

La restitution du vote avec plusieurs marges et la prédiction de la décision libre sont donc empiriquement dissociées pour ces lecteurs. Un autre prédicteur, des objets plus nombreux ou une formulation identique entre rappel et décision pourraient donner un résultat différent.
