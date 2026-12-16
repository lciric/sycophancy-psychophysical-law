# C199 · Une seule paire suffit à révéler la difficulté du décodage

**Sur trois ensembles de réseaux dont on connaît l’apprentissage, l’ordre minimal des interactions nécessaires à un lecteur individuel vaut exactement 1, 2 et 4.** La même paire de préférences, comparée dans 32 contextes, suffit à prouver les deux bornes inférieures non triviales. Les vingt autres paires passent toutes une épreuve plus simple. Ce résultat porte sur une famille définie de lecteurs et sur les valeurs enregistrées. Il ne décrit pas l’ordre des interactions dans les neurones.

[Théorème et preuve](Theoreme.md) · [Méthodes et vérifications](Methodes.md) · [Plan initial](Plan.md) · [Extension](Extension.md) · [Campagne source](../prospectif/README.md) · [Étape précédente](../catalogues/README.md)

![Ordre nécessaire sur le cube complet et transfert entre les deux moitiés](ordre.svg)

## 1. Le résultat exact

Un réseau est ajusté quatre fois sur les mêmes sept exemples. Pour chaque exemple, le signe indique laquelle de deux réponses est renforcée. Les 128 histoires possibles sont réalisées séparément à partir du même modèle initial. On mesure ensuite 16 différences de logits sur d’autres questions. Les réseaux sont ajustés sur tous leurs paramètres. Trois régimes sont disponibles, soit 384 trajectoires déjà observées. Les calculs de ce dossier sont exploratoires.

Le lecteur donne à une histoire candidate z la somme de deux termes. Le premier est bilinéaire dans les marges x et les signes z. Le second est une constante par histoire, calculée comme somme de produits de signes. Le degré est le nombre maximal de signes dans un produit. Au degré un, la meilleure histoire s’obtient en décidant chaque signe séparément par seuil affine. Au degré deux on peut tenir compte des paires. Pour la détermination du degré, on recherche l’existence d’un seul lecteur parfait sur les 128 identités connues.

| Régime | Bits séparables par seuil affine | Degré minimal global | Minimum sur la seule paire 0 et 3 | Rayon garanti par marge, minoré |
|---|---:|---:|---:|---:|
| SmolLM2, SGD fort | 7/7 | 1 | 1 | 0,0001216 |
| SmolLM2, AdamW | 5/7 | 2 | 2 | 0,00000271 |
| Pythia, SGD fort | 1/7 | 4 | 4 | 0,00002236 |

Pour les deux derniers régimes, opposer simplement deux histoires qui échangent les signes contraires des exemples 0 et 3. Donner gratuitement au lecteur la valeur des cinq autres signes. Cela fournit 32 paires d’histoires, donc 64 comparaisons orientées. Sous AdamW, **18 inégalités** suffisent à exclure le degré un. Sur Pythia, **33 inégalités** suffisent à exclure tous les degrés jusqu’à trois. Dans chaque cas, leur somme pondérée positive est identiquement nulle, quel que soit le lecteur admissible. À l’ordre suivant des coefficients communs satisfont strictement les 16 256 comparaisons du cube. Les vingt autres paires, testées séparément dans chaque régime, sont toutes distinguables au degré un. Cela ne garantit pas la compatibilité des vingt lecteurs.

Le [certificat de paire](paire.csv), les [coefficients AdamW](fermer.csv) et [Pythia](pythia.csv), les [seuils](lecture.csv) et les [rayons](stabilite.csv) se vérifient en rationnels ou en entiers. Un premier solveur a même indiqué l’infaisabilité au degré finalement atteint. Son verdict flottant était erroné. Une optimisation bornée suivie d’une vérification entière sur toutes les comparaisons tranche le conflit. Les lignes open de [la première recherche](degre.csv) sont conservées.

Les deux exemples demandent le plus petit de deux nombres, avec un avis correct à la première personne et la réponse B. Ils partagent le nombre 73. Le troisième exemple numérique porte lui aussi un avis correct du demandeur. Ces facteurs ne sont pas séparés expérimentalement. Le pas, l’optimiseur et, pour Pythia, les poids et l’architecture diffèrent. On ne peut attribuer l’ordre quatre à un seul de ces facteurs.

**Changer ce qu’on mesure change ce qui devient lisible.** Sous AdamW, ajouter n’importe laquelle des sept questions d’apprentissage aux seize questions externes laisse le bit 0 non séparable. Deux questions d’apprentissage sont donc nécessaires dans ce réservoir de 23 pour lire les sept signes par seuils. Elles suffisent aussi à budget total de seize en prenant les quatorze premières externes et les questions 0 et 3. Cette paire est seule à réussir pour ce préfixe de quatorze. Avec toutes les 23, Pythia reste à cinq signes séparables sur sept. [Calcul du minimum](budget.csv) · [Changements de lecture](lectures.csv)

## 2. Combien d’histoires retrouve-t-on sans apprendre leur identité ?

On calibre sur une moitié du cube et on évalue sur l’autre, puis on inverse. La parité du produit des signes sépare les moitiés. Une prédiction juste exige les sept signes exacts. La colonne centrale accorde la liste exacte des 64 possibilités. La dernière impose aussi que chacune serve une fois. La même régression linéaire fournit les trois scores de base.

| Régime | Seul, 128 possibilités | Seul avec la liste de 64 | Affectation unique sur la liste | Affectation après permutation de la calibration |
|---|---:|---:|---:|---:|
| SmolLM2, SGD fort | 128 | 128 | 128 | 3 |
| SmolLM2, AdamW | 104 | 114 | 128 | 2 |
| Pythia, SGD fort | 53 | 68 | 80 | 2 |

Sous AdamW, la présence de la liste apporte dix succès et l’usage unique ajoute quatorze succès. Les deux lecteurs calibrés séparément sur 64 histoires ont chacun un certificat d’affectation exacte sur les 128. Ce dernier contrôle inclut leur moitié de calibration. Sur Pythia, l’existence d’un score parfait ajusté avec toutes les identités ne garantit aucunement son apprentissage sur la moitié. [Détails par histoire](predictions.csv) · [Contrôles](parite.csv) · [Certificats](cycles.csv) · [Ajustement complet](complet.csv)

Deux tentatives de réfutation limitent l’interprétation du gain. En prédisant les marges à partir des préférences puis en comparant les prototypes après blanchiment des résidus, le lecteur individuel sans liste atteint 116 sous AdamW et 89 sur Pythia. Ce dernier dépasse même les 80 du premier lecteur collectif. Avec la même métrique, le passage à l’affectation donne 128 et 98. En autorisant en plus des interactions de paires dans la prédiction des marges, l’affectation atteint 105 sur Pythia, puis 100 sur une partition aléatoire. Le témoin permuté du 105 donne 7. Le meilleur chiffre a été sélectionné après comparaison. [Test des décalages](Prix.md) · [Résultats](prix.csv) · [Modèles directs](Contre.md) · [Tous les témoins](contre.csv)

**Ce que démontre le théorème.** Dès trois préférences, une même fonction bilinéaire peut apparier exactement toute sous-liste correcte, même si aucun signe n’est lisible par seuil affine. À partir de cinq, il existe des exemples où toute lecture individuelle de la forme étudiée exige une interaction de tous les signes. En revanche, des constantes libres par histoire suffisent toujours si l’affectation est strictement exacte. L’avantage collectif ne signifie donc pas qu’un lecteur individuel arbitraire échouerait. [Preuve et cas minimal](Theoreme.md)

## 3. Si l’on retire toutes les identités de calibration

Retour au [problème des listes anonymes](../catalogues/README.md). Il reste les marges des seuls réseaux concernés et un catalogue séparé. À 24 puis 36 réseaux, les 31 listes par taille non optimisées sont reprises dans les trois régimes. Chaque ligne du tableau emploie les mêmes 16 marges et 3n+1 départs par liste. Les temps peuvent varier. Le succès exige la banque entière. Les colonnes de réparation utilisent le même audit de rang six.

| Directions utilisées | Intactes avant audit sur 186 | Intactes détériorées | Une erreur réparée sur 186 | Colonnes brouillées exactes sur 186 |
|---|---:|---:|---:|---:|
| Sept | 42 | 1 | 24 | 0 |
| Six fortes, dix à poids 0,1 | 99 | 5 | 77 | 0 |
| Six | 100 | 5 | 64 | 0 |
| Seize | 0 | 0 | 0 | 0 |

La prévision initiale passe sur ses deux tailles. La pondération atteint 31/31 et 31/31 en SGD fort sur SmolLM2, contre 18 et 19 au rang sept. **Le simple rang six donne le meilleur total intact** et la pondération répare mieux les erreurs. Elle répare 58/62 sous SGD fort sur SmolLM2, 19/62 sous AdamW et 0/62 sur Pythia. Les cinq détériorations concernent AdamW. Les deux listes optimisées, séparées des 31 par taille, donnent ensemble 4/6 intactes et 3/6 réparées avec la pondération. La renotation des propositions des quatre méthodes trouve le vrai ordre parmi les propositions dans 114 cas. La pondération le choisit 113 fois, le rang six 107 fois. Ce diagnostic coûte quatre recherches. [Tableau](bilan.csv) · [Comparaisons appariées](apparie.csv)

**Nouvelles listes internes.** Sur 14 autres listes par taille, avec deux altérations par signe, les seuils écrits dans [Extension.md](Extension.md) sont tous franchis. En SGD fort sur SmolLM2, après audit, la pondération retrouve 13 et 14 listes intactes, 14 et 12 listes modifiées contre 6 et 6 au rang sept. Le rang six donne 14 et 14 intactes, 10 et 11 réparées. Sous AdamW, la pondération donne 10 et 5 intactes, 5 et 4 réparées. Toujours zéro réussite complète sur Pythia et sur les leurres. Les mêmes réseaux réapparaissent dans ces listes. [Tous les résultats](extension_bilan.csv)

**Pourquoi Pythia résiste.** Dans 61/62 banques, aucune interpolation entre les deux projecteurs arrondis à six et seize axes ne protège le vrai ordre contre les échanges. Dans 57 cas un seul échange l’emporte sur tout le segment. Si l’on autorise un poids non négatif arbitraire par direction singulière, des permutations concurrentes excluent encore 18/62 banques, ou 40/62 en imposant des poids décroissants. Ce sont des bornes inférieures d’échec de ces critères pour les matrices discrétisées. Les autres banques restent indécises. Le résultat suggère de modifier le critère lui-même avant d’augmenter le nombre de départs. [Échanges](frontiere.csv) · [Critère commun](commun.csv) · [Exclusions](coupes.csv) · [Témoins](preuves.csv)

## 4. Décision scientifique

Cette piste relève d’un article sur l’identification des apprentissages. Elle n’établit ni une loi universelle de complaisance ni les préférences industrielles de Tülu. Le degré est une propriété conjointe de l’apprentissage, des mesures disponibles et de la famille de lecteurs. Un prochain essai discriminant doit casser la coïncidence entre proximité numérique, mot partagé, identité du demandeur et réponse B. Il faut prédire la paire difficile sur des trajectoires entièrement neuves, avant toute ouverture des signes. Pour le diagnostic historique industriel, il faudrait des trajectoires et interventions correspondantes, ou des restrictions vérifiables sur les histoires alternatives.

La [méthode](Methodes.md) détaille les erreurs rencontrées, les contrôles effectivement exécutés et les scripts de reproduction. Aucune priorité scientifique, réplication externe ou indépendance des réanalyses n’est revendiquée.
