# Combien de questions d’apprentissage sont nécessaires ?

[Retour](README.md) · [Expérience C213](../compose/Faces.md) · [Choix successifs](Projection.md)

## 1. Un succès à deux questions résiste à une tentative de réduction

Une banque contient les 128 réseaux issus de tous les choix de sept signes d’apprentissage. Dans la cible, seules les 64 politiques portant une valeur commune à un axe apparaissent. La promesse qu’une telle face entière est observée est connue. Il reste à identifier l’axe, le signe et la politique de chaque réseau. Il y a quatorze faces, chacune réutilisant des réseaux présents dans les autres. Comme en C213 la banque source complète est étalonnée sur les sept textes d’apprentissage, et l’on connaît les réponses initiales des deux régimes. Sur la cible on lit seize marges par réseau, toutes externes, ou en remplaçant les dernières par une ou deux marges d’apprentissage.

Première étape, choisir la face qui minimise la distance entre tableaux normalisés après soustraction des points de départ et affectation optimale. Seconde étape, si la position fixée estimée est 0 ou 3, comparer les deux hypothèses d’axe à signe inchangé. Estimer les 32 lignes où les deux signes diffèrent avec la première des deux hypothèses. Projeter la moyenne de ces lignes depuis le point initial sur la différence moyenne apprise à la source entre les profils (+,−) et (−,+). Évaluer aussi la seule dernière coordonnée et la projection après retrait des six axes principaux de la source.

| Mesures de la cible | Règle | SGD vers AdamW, sur 14 | AdamW vers SGD, sur 14 |
|---|---|---:|---:|
| 16 externes | Distance depuis l’origine | 12 | 9 |
| 16 externes | Projection du contraste | 12 | 10 |
| 15 externes et question 0 ou 3 | Distance depuis l’origine | 12 | 12 |
| 15 externes et question 0 ou 3 | Projection du contraste | 12 | 14 |
| 15 externes et question 5 | Seule dernière coordonnée orientée à la source | 14 | 8 |
| 14 externes et questions 0 et 3 | Contraste direct de C213 | 14 | 14 |
| 14 externes et questions 0 et 3 | Projection après retrait des six axes principaux | 14 | 14 |

Le choix opportuniste de la question 5 dans un sens et de la question 0 dans l’autre masquerait la difficulté. Aucune des sept questions individuelles n’obtient 28 listes parfaites avec une même règle parmi les lectures testées sur les sept. Les suppressions de directions ont ensuite été essayées pour les questions 0 et 3, les deux ensemble et les seize externes. Le témoin inversant le dernier contraste après retrait des six axes passe de 14 à 10 dans chaque sens avec deux questions. Le transfert de cette méthode à Pythia échoue sur les 56 listes, en conservant la calibration imparfaite de la source Pythia. Il n’existe ici aucune preuve que deux questions soient nécessaires. [Questions](lecture.csv), [retrait d’axes](projection.csv), [algorithme](projection.py).

## 2. Une géométrie sans étiquette n’identifie pas la préférence

Retirer maintenant la source, le point de départ et les textes d’apprentissage. Ne conserver que les seize marges externes sur 64 lignes permutées. Soit S le tableau des six signes libres de la face. Si les observations sont une fonction affine de rang six de ces signes, les colonnes du tableau centré engendrent le même sous-espace que celles de S. Comme SᵀS = 64 I, toute base orthonormée U de ce sous-espace vérifie UUᵀ = SSᵀ/64. Donc 16 fois la distance euclidienne au carré entre deux lignes de U est leur distance de Hamming. Les six plus proches voisins doivent être les six directions du cube. Depuis un sommet de référence et chacun de ses six voisins, décider pour chaque ligne de quel côté elle se situe par la plus petite des deux distances. On retrouve les coordonnées à permutation et renversements de signes près.

Sur les tableaux réels, prendre les six premiers vecteurs singuliers gauches après centrage. Dans le régime SGD de Smol, les **quatre faces où la position fixée est 0 ou 3** rendent les 1 536 voisinages orientés corrects sur 1 536 et les quatre tableaux complets de distances de Hamming sont récupérés par le code binaire. Les distances projetées directement puis arrondies sont pourtant imparfaites. Après rotation factice des étiquettes d’une ligne, seules 176 arêtes orientées sont communes. Sur les dix autres faces SGD, aucune géométrie exacte. Aucune non plus sur les quatorze faces AdamW ni les quatorze Pythia. [Données](cube.csv), [bilan](graphes.csv) et [calcul](cube214.py).

L’algorithme peut donc retrouver les relations entre des réseaux sur certaines listes sans savoir ce que signifient les axes. Pour un modèle affine inconnu, une permutation signée des axes peut toujours être compensée dans la matrice. Une telle lecture ne peut à elle seule nommer une préférence historique. Le problème est plus contraint si l’on connaît certains textes. Aucun de ces jeux entièrement expérimentaux ne constitue une banque historique de Tülu.
