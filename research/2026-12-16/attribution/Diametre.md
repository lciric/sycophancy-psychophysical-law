# Le coût d’une règle qui tient en une inégalité

[Retour au bilan](README.md) · [Autre expérience avec catalogue](Reconstruction.md) · [C209](../persistance/README.md)

Sur une sous-banque, mesurer pour chaque arête la somme d des différences de marges au carré sur trois questions. Noter D le plus grand d parmi les réseaux visibles. L’échelle peut varier d’un lot à l’autre, avec un gain commun aux trois lectures. Accepter une paire si d/D est strictement inférieur à r. On cherche la paire sans l’orienter. La règle peut ne rien déclarer quand il ne reste aucune cible. Le seul plus grand saut des distances pouvait forcer une déclaration erronée sur ces lots.

## La meilleure taille garantie

Pour chaque choix des trois questions parmi les seize et chaque banque complète b, noter G le minimum chez les rivales, T le maximum chez les cibles et D le diamètre quadratique. Une même coupure doit être au plus égale au plus petit des rapports G/D sur les deux banques. Prendre ce maximum admissible réduit les omissions. Si un T/D l’atteint ou le dépasse, aucune coupure ne convient aux deux banques complètes. Dans les autres cas, l’absence de faux positifs se conserve sous tout retrait car le diamètre ne peut qu’abaisser le seuil absolu. La borne reste optimale même pour une taille exacte supérieure ou égale à quatre. Il suffit de conserver les extrémités d’une rivale minimale et d’un diamètre pour empêcher toute hausse du seuil. Une banque complète en échec élimine déjà les règles recherchées pour toutes les tailles au-dessus d’un minimum.

Pour chaque cible de distance t, construire le graphe des paires de distance au plus t/r. La cible est omise exactement lorsque l’ensemble conservé contient ses deux extrémités et forme une clique de ce graphe. Le maximum de taille d’une telle clique sur les 64 cibles donne donc la plus grande taille en échec. La recherche exacte développe les sommets communs aux deux extrémités. Une coloration gloutonne borne le nombre de nouveaux sommets compatibles. Chaque témoin d’échec est vérifié sur ses distances entières.

**Sur les 560 triplets, 78 seulement conviennent aux deux banques complètes**. Le seul optimum a pour indices 3, 8 et 13 et pour coupure 194137931/6744461821346. La plus grande taille en échec est 34 en SGD et 108 en AdamW. On a donc la garantie à partir de **109 sur 128**. Le calcul du vainqueur est repris avec une seconde construction des graphes qui réemploie le même moteur de recherche. Les masques de sommets sont en hexadécimal. Sur Pythia complète, zéro fausse déclaration et zéro des 32 cibles détectées. Le choix du triplet et de la coupure a utilisé les deux banques SmolLM2.

[Calcul exhaustif](optimum.py) · [560 triplets](triplets.csv) · [Témoins des 78 admissibles](certificats.csv) · [Test hors famille](gagnants.csv)

L’ellipse à deux questions de C208, avec normalisation par diamètre et une coupure commune, a un échec jusqu’à 109, soit une garantie à partir de 110. Les triplets ajustés sur un seul régime, 0–11–13 et 3–4–8, sont en échec jusqu’à 119 avec une coupure commune. Les coupures propres à une banque ne se transportent pas toujours sur l’autre, même sans retrait. [Calcul](diametre.py) · [Échelles](echelles.csv) · [Sous-banques](diametres.csv). Une variante explorée en mémoire, avec un diamètre limité aux arêtes adjacentes, n’a pas reçu le même contrôle exact et n’entre pas dans les garanties.

## Trois réseaux, trois questions par réseau

Pour le triplet de questions vainqueur, tout triangle qui contient une cible la place sur sa plus petite arête. Il reste à déterminer si une cible existe. Le rapport du plus petit au plus grand carré de distance donne une valeur par triangle. Sur 682 752 trios, les valeurs ne se répètent pas. En imposant uniquement des intervalles positifs sur cet axe, il faut et il suffit de 1 177 intervalles, le nombre de plages positives séparées par au moins un négatif. Les milieux des derniers et premiers points de classe opposée définissent les frontières retenues.

En apprenant ces intervalles sur SGD puis en passant à AdamW, on retrouve 2 887 des 4 032 cibles avec 10 faux positifs. Dans l’autre sens, on en retrouve 3 951 avec 7 352 faux positifs. Le triplet choisi a déjà bénéficié des deux régimes. Sur Pythia, la règle apprise sur les deux en trouve 47 avec 68 faux positifs. [Calcul du triangle](triangle.py) · [Complexité et séparation](triangle.csv) · [Transfert des intervalles](transport.csv).

Le résultat à 109 limite la règle à une coupure commune sur trois carrés additionnés sans pondération. La règle du triangle accepte de payer en complexité et en précision. La table à un scalaire de [l’autre expérience](Reconstruction.md) utilise beaucoup d’information supervisée. Une comparaison en nombre de textes seuls confondrait trois budgets différents.
