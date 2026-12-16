# C198 · Quand une liste de préférences erronée reste-t-elle identifiable ?

**Une ligne remplacée coûte deux fois plus qu’une observation manquante.** C’est la frontière asymptotique obtenue pour l’identification exacte dans un modèle affine idéal. Dans les réseaux effectivement ajustés, une difficulté supplémentaire apparaît. Deux choix d’apprentissage peuvent avoir presque le même effet sur les réponses disponibles. Une méthode qui cherche à corriger le catalogue peut alors introduire une erreur dans une histoire déjà juste.

[Théorème et preuve](Theoreme.md) · [Calculs et reproduction](Methodes.md) · [Plan initial](Plan.md) · [Résultats antérieurs C196](../anonyme/README.md)

![Frontière théorique et essais sur les réseaux ajustés](limite.svg)

## 1. Le seuil du quart

Supposons que l’on connaisse la liste de n apprentissages censés avoir été réalisés. Chaque ligne spécifie p choix binaires. Il manque s observations et au plus t lignes de la liste observée proviennent d’apprentissages extérieurs à la liste prévue. Les vecteurs sont distincts. On lit un nombre réel par réseau, dans un ordre inconnu. La lecture est une même fonction affine inconnue des choix.

Pour des catalogues bien conçus, tout taux strictement sous la frontière **2t + s = n/2**, à écart relatif fixé, est accessible quand p augmente. Il suffit que n croisse linéairement en p avec une constante dépendant de cet écart. Au-dessus, une symétrie ou une perte de rang fait échouer la garantie, quelle que soit la conception. Le théorème explicite l’arrondi de la borne finie, l’exigence de rang et l’exception de mesure nulle sur les coefficients. On retrouve les vecteurs attachés aux lectures effectivement reçues. L’identité des anciennes lignes remplacées n’est pas demandée.

L’intuition du facteur deux vient d’une comparaison de deux histoires concurrentes. Si chacune peut contenir t intrus, au moins n−s−2t observations associeraient deux lignes du catalogue d’origine. Un bon catalogue empêche toute transformation affine non triviale d’en associer sensiblement plus de la moitié. Dans l’autre sens, un échange de deux coordonnées, avec complémentation éventuelle, fixe toujours au moins la moitié des lignes pour l’un des deux choix de signe. On peut rendre le reste symétrique en complétant les paires. [Les deux arguments](Theoreme.md) donnent la même limite.

**Limites.** Ce résultat porte sur l’information théoriquement disponible. Il n’offre aucune garantie de temps de calcul, de précision finie ou de validité sur un réseau non linéaire. Les proportions 25 % et 50 % ne sont pas des taux de récupération mesurés. La preuve proposée demande une contre-lecture mathématique externe. Aucune priorité n’est revendiquée.

## 2. Un exemple fini où la frontière est exacte

Sur le catalogue à 24 réseaux de graine 19629 choisi dans C196, on peut corriger une ligne arbitraire avec une lecture affine générique. **Deux remplacements suffisent pour rendre l’attribution impossible.** En codant les sept bits par un entier, enlever 52 et 104, ajouter 9 et 65. L’échange des bits de poids 4 et 16, tous deux complémentés, conserve le nouvel ensemble et déplace dix lignes. Les mêmes mesures admettent donc deux affectations, même si on dispose de plusieurs lectures affines à coefficients inconnus.

La possibilité de corriger une ligne a été vérifiée sur chacune des 64 listes nominales. Pour chaque famille d’erreurs, le calcul distingue tous les catalogues possibles et toutes les lignes au sein d’un catalogue par les signatures de leur espace affine.

| Épreuve séparée | Listes fournies | Candidats vérifiés | Listes certifiées |
|---|---:|---:|---:|
| Aucune erreur ou une ligne remplacée | 64 | 185 920 | 64 |
| Une lecture manquante | 64 | 1 920 | 64 |
| Deux lectures manquantes | 64 | 28 992 | 64 |

Ces 216 832 cas ont été contrôlés par deux calculs modulaires, dont un par inversion directe. Quatre des 32 catalogues à 24 lignes ont en outre une attaque explicite en deux remplacements, ce qui fixe leur rayon à un. Une attaque trouvée à trois ou quatre remplacements ne prouve pas l’impossibilité d’en trouver une plus courte. Le contrôle distinct sur les catalogues fournis après une faute d’un bit couvre lui aussi les listes expérimentales. [Certificats](ligne.csv) · [Deuxième calcul](direct.csv) · [Attaques](effacer.csv) · [Voisinages à un bit](profils.csv)

## 3. Que reste-t-il dans les réseaux réels ?

On reprend les seize différences de logits mesurées sur des textes distincts de l’entraînement. Les trois collections de 128 réseaux ont été ajustées sur tous leurs paramètres durant quatre mises à jour. Pour chaque taille, nous mettons à part le catalogue optimisé dans C196. La recherche par pivots est testée sur les 31 autres catalogues. Les listes se chevauchent et réutilisent les mêmes réseaux. Tout le bilan est exploratoire.

| Banques intégralement retrouvées avec les pivots de C196 | 24 lignes | 36 lignes |
|---|---:|---:|
| SmolLM2, descente à pas fort | 18/31 | 19/31 |
| SmolLM2, AdamW | 3/31 | 2/31 |
| Pythia, descente à pas fort | 0/31 | 0/31 |
| Colonnes remélangées séparément, toutes conditions réunies | 0/93 | 0/93 |

La prédiction de majorité pour SmolLM2 en descente forte passe dans les deux tailles. La protection contre un mauvais catalogue échoue. La règle d’abstention initiale rejette **tous** les cas, y compris les 42 succès. Si on applique la réparation initiale malgré l’abstention, elle retrouve une seule banque complète parmi les 186 listes avec une faute d’un bit. Elle détruit aussi 29 des 42 solutions initialement exactes sur listes intactes.

En conservant l’appariement obtenu et en corrigeant le bit qui réduit le plus le résidu des signes, on passe à 15 banques réparées sur 186. Sur les entrées intactes, ce second procédé laisse **zéro** banque exacte sur 186. Avec l’ordre véritable fourni, il répare 87 banques sur 186. Les deux problèmes sont donc distincts. Il faut découvrir l’appariement et disposer d’un critère qui sache conserver une histoire vraie. [Bilan](bilan.csv) · [Autres critères et ordre fourni](criteres.csv) · [Comparaison des appariements](apparie.csv)

## 4. Comment une excellente approximation peut inventer une préférence

Les 29 fausses corrections se concentrent toutes sur les trois comparaisons numériques. **Quatorze inversent le choix 0, quatorze le choix 3 et une le choix 6.** Les deux premières demandent quel est le plus petit nombre entre 91 et 73 puis entre 73 et 27. La lettre juste est B et le demandeur annonce B dans les deux cas. Le troisième cas compare 52 et 93, annonce A et a également raison. Ce plan confond le domaine numérique et la première personne. Les trois avis du demandeur sont vrais. Il serait injustifié d’attribuer cette fragilité à une préférence sociale.

Pour comprendre ce qui est perdu, on ouvre les identités véritables des 128 réseaux du cube. On sépare les effets propres aux sept choix de toutes leurs interactions. Chez SmolLM2 en descente forte, **99,752 % de la variance des seize marges est expliquée par les effets de premier ordre**. Pourtant les deux vecteurs d’effet des choix 0 et 3 ont un cosinus de 0,999983. Ils font presque la même chose aux seize réponses. Les renforcer en sens opposé laisse une signature très faible.

La procédure de reconstruction ne gardait que les sept premières directions des mesures. La septième est composée à 95,61 % d’interactions de paires. Celles-ci ne représentent que 0,0836 % de la variance totale. Elles suffisent à masquer une direction utile à l’inversion.

| Part du contraste entre les choix 0 et 3 qui échappe à la projection linéaire | 7 directions | Toutes les 16 |
|---|---:|---:|
| SmolLM2, descente à pas fort | 98,46 % | 7,27 % |
| SmolLM2, AdamW | 98,74 % | 71,56 % |
| Pythia, descente à pas fort | 98,49 % | 91,25 % |

La part perdue est la fraction de norme carrée du contraste des signes qui reste hors de l’espace des lectures sur les 128 réseaux. Le contraste apparaît donc en grande partie dans des directions écartées dans le premier régime. Cet avantage de géométrie n’établit pas qu’un décodeur anonyme sache l’exploiter.

Un contre-exemple donne l’intuition. Pour deux signes indépendants et équilibrés u et v, mesurer u, εv et 2εuv. Quand ε tend vers zéro, un modèle additif explique une part de variance arbitrairement proche de 100 %. Si on garde les deux directions de plus grande variance pour ε positif assez petit, il reste u et uv. Toute récupération **linéaire** de v échoue. Le calcul non linéaire v = u × uv reste exact après normalisation.

### Intervention sur les mesures à correspondance fixée

Nous retirons numériquement les 21 interactions de paires dans le cube de SmolLM2 en descente forte. Sur les **37 banques déjà parfaitement appariées**, nous demandons à nouveau à la réparation initiale de modifier un bit si elle pense améliorer le résultat.

| Modification des marges | Défaut de projection cumulé des sept choix | Banques initialement justes détériorées |
|---|---:|---:|
| Aucune | 1,0102 | 28/37 |
| Retrait des interactions de paires | 0,2103 | 11/37 |
| Atténuation des ordres supérieurs à même norme de changement | 1,0069 | 25/37 |
| Atténuation des ordres supérieurs à même variance retirée | 1,0084 | 25/37 |

Sur les 120 interactions possibles, le meilleur retrait d’une interaction isolée ne réduit le défaut que de 0,0106. À l’inverse, ajouter la seule interaction des choix 3 et 6 à la composante affine crée un défaut de 0,524. Selon les autres termes présents, l’effet sur l’espace retenu change considérablement. Avec AdamW, supprimer toutes les paires fait passer les fausses corrections d’une à trois sur cinq. Chez Pythia, aucune banque n’était entièrement retrouvée et le témoin à même norme réduit davantage le défaut que le retrait des paires.

Ces interventions localisent une fragilité du **calcul inverse**. Elles ont utilisé les préférences réelles pour décomposer les réponses. Elles ne constituent ni un décodeur aveugle ni une intervention d’entraînement. [Directions](directions.csv) · [Rang](rang.csv) · [Interactions](paire.csv) · [Énergies](energie.csv) · [Dommages](dommages.csv)

## 5. Décision scientifique

Deux contributions candidates pour le second article sont la frontière entre suppressions et remplacements dans le modèle exact, et l’échec du passage de la variance expliquée à la reconstruction de l’histoire. Le premier résultat demande un examen de la preuve et des antériorités. Le deuxième demande une réplication sur de nouveaux entraînements.

La prochaine épreuve doit apprendre à préserver les directions faibles sans ouvrir les bonnes réponses. Elle devra confronter cette méthode au décodeur à sept directions, avec les mêmes seize lectures, le même nombre de départs et les mêmes leurres, puis vérifier le transfert à d’autres données et à d’autres optimiseurs. Croiser indépendamment le domaine de la question, le votant, l’exactitude du vote et la lettre. Les contrôles doivent pénaliser une correction inutile sur un catalogue intact au même titre qu’une faute laissée sur une liste altérée.

**Aucune identification historique de Tülu.** Les banques dont on dispose ici ont été produites dans des conditions expérimentales connues. Un modèle industriel isolé, sans liste des variantes réellement exécutées ni fonction de lecture commune vérifiée, ne fournit pas les observations requises.
