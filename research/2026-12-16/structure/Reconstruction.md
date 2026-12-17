# Retrouver la géométrie des apprentissages sans réseau source

[Retour](README.md) · [Données et optimisation](../prospectif/bank.py) · [Lecture des archives](../transport/registre.py) · [Expérience précédente](../ancrage/Cube.md) · [Décisions de méthode](Orientation.md)

## Le contrat de mesure

Une banque comprend 128 réseaux issus d’un même état initial, chacun entraîné quatre fois sur le même lot de sept choix binaires avec mise à jour de tous les paramètres. Les 128 orientations des choix sont représentées une fois chacune. Un bit vaut un si la lettre renforcée coïncide avec le vote dans le texte d’entraînement. Les trois banques sont SmolLM2 135M Instruct avec SGD au pas fort, le même réseau avec AdamW, et Pythia 14M avec SGD au pas fort. Les textes sont communs. Les réseaux, leur mise en forme d’entrée et leur optimisation ne sont pas tous identiques.

Dans chaque banque on isole tour à tour 64 réseaux dont un bit commun est fixé. Il existe quatorze listes de cette forme. Chaque réseau figure dans sept listes. La sélection est faite avec les vraies clés par le banc d’essai. Le lecteur sait qu’il voit une face entière, ignore quelle face, et reçoit uniquement **64 lignes de seize marges externes A moins B**. Les seize colonnes sont huit objets présentés sous deux codages. Il ne reçoit ni les réponses antérieures à l’entraînement, ni une source de référence, ni les sept mesures d’apprentissage, ni les autres listes. La fonction predict du [contrôle](aveugles.py) prend seulement ce tableau.

La tâche initiale est de rendre pour chaque paire de lignes le nombre de choix renforcés sur lesquels les deux réseaux diffèrent. On exige les **2 016 distances de Hamming exactes** pour déclarer une liste réussie. La position et le sens des axes peuvent encore être arbitraires. La tâche d’identification des noms demande une information supplémentaire, chiffrée [dans la preuve](Cout.md).

## Pourquoi une direction perdue peut aider

Les essais précédents ont montré que les choix 0 et 3 sont difficiles à distinguer chez Smol. Cette connaissance a guidé la conception sur ces mêmes données. Si les deux axes sont libres et produisent des déplacements quasi parallèles, leur somme prend trois niveaux, −2, 0, +2, de multiplicités 1, 2 et 1. Les quatre signes ordinaires restants créent seize groupes de quatre. Les deux réseaux du milieu renseignent sur la petite différence entre les axes difficiles. L’hypothèse risquée est qu’on peut utiliser cette différence de façon cohérente dans les seize groupes.

1. Centrer les marges et égaliser les cinq premières valeurs singulières. Retenir successivement les seize paires les plus proches sans réutiliser de ligne. Sur les dix listes concernées par banque, ce procédé retrouve 160 paires sur 160 dans chacun des deux régimes Smol et 43 sur 160 chez Pythia. Les marges brutes seules retrouvent aussi les 160 paires chez Smol. Le gain recherché est de retrouver les groupes complets et leur orientation.
2. Prendre les seize centres des paires et leurs quatre premières directions. Parmi les 6 435 colonnes binaires équilibrées possibles à complément près, privilégier les plus proches du sous-espace engendré. Chaque nouvelle colonne doit partager exactement en deux chacune des classes que les précédentes ont créées. Garder quatre colonnes.
3. Projeter les 32 lignes restantes sur la direction orthogonale aux quatre premières des centres dans l’espace à cinq dimensions. Scinder en deux moitiés de seize, puis affecter séparément chacune aux seize centres en maximisant l’accord avec leurs quatre signes appris. Un premier témoin artificiel avait échoué faute d’orientation des deux extrémités. Le [journal](Orientation.md) conserve la correction. L’appariement simple à distance minimale sur la projection initiale donne 158 groupes sur 160 sous AdamW. L’affectation orientée avec les signes donne 160. D’autres variantes atteignent le même résultat.
4. Mettre (−,−) et (+,+) aux extrémités. Pour les deux réseaux centraux, ordonner (+,−) et (−,+) grâce aux signes du premier vecteur singulier gauche du tableau des seize différences de marges internes aux paires. Le sens global reste libre.

Voir [paires](quotient.py), [variantes de rang](bilan_cube.csv), [signes](binaire.py), [groupes](groupes.csv) et [résultats intermédiaires](resultat.csv). Les numéros 0, 1, 2 désignent les banques dans l’ordre indiqué plus haut.

## Les quatre autres listes et le choix automatique

Si l’un des deux axes difficiles est fixé, on cherche directement six directions. Projeter les 2 016 différences de lignes dans les six premières directions normalisées, séparer les 32 projections hautes des 32 basses, puis alterner reprojection et binarisation équilibrée jusqu’à dix fois. Dédupliquer à complément près. Retenir les colonnes les plus proches du sous-espace, en exigeant encore le partage exact de chaque classe.

Les deux lecteurs sont ajustés sur chaque tableau. Pour une matrice Z de six signes orthogonaux et les mesures centrées W, choisir la plus faible valeur de ‖W − Z Zᵀ W / 64‖ / ‖W‖ en norme de Frobenius. Une sortie à moins de six colonnes reçoit un coût de 2. C’est une règle interne de choix, sans garantie de validité sur une banque inconnue. Voir [lecteurs](complet.py), [résultats par liste](complet.csv) et [sélection](formes.csv).

| Listes exactes sur 14 | Smol SGD | Smol AdamW | Pythia SGD |
|---|---:|---:|---:|
| Paires et orientation | 10 | 10 | 0 |
| Six directions directes | 4 | 4 | 0 |
| Choix interne, 16 colonnes | 14 | 14 | 0 |
| Nouvelle permutation commune des lignes | 14 | 14 | 0 |
| Permutation indépendante de chaque colonne et réajustement | 0 | 0 | 0 |
| Huit premières colonnes et réajustement | 12 | 4 | 0 |
| Huit dernières colonnes et réajustement | 14 | 14 | 0 |

Le [contrôle](controle.csv) conserve les erreurs, les [variantes détaillées](permuter.csv) et les [codes simulés face aux clés](sommets.csv). Dans le contrôle à seize colonnes, Pythia donne entre 1 377 et 1 472 distances erronées selon la liste. Une simple permutation séparée des colonnes détruit l’identité des lignes et donne zéro réussite sur 42. La permutation commune ne change pas le bilan. Les huit dernières colonnes sont un sous-ensemble repéré après examen. Leur succès ne garantit ni un optimum de huit ni une réplication sur de nouveaux objets.

## Portée

Les quatorze listes se recouvrent, les deux optimiseurs Smol partagent leur point initial et ces données ont guidé la recherche. Le nom de fichier aveugles.py décrit le masquage de l’entrée de calcul. Aucune analyse humaine en aveugle ni validation indépendante n’a eu lieu. Le résultat est une démonstration de possibilité sur deux banques. Pythia réfute le transfert systématique de ce lecteur. Un test prospectif doit retenir le lecteur complet, les deux demi-panneaux et les abstentions, puis changer le réseau, les textes et le pas par interventions séparées. La réussite sur une collection organisée de modèles ne révèle aucune préférence industrielle de Tülu.
