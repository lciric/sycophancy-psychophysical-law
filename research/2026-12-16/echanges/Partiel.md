# Récupérer une propriété de l’entraînement quand on ne peut plus identifier l’histoire

## Énoncé

Dans [C203](../dilatations/Jeu.md), chaque histoire i a un ensemble non vide d’observations possibles $B_i$. Toutes les histoires du catalogue sont présentes une fois, dans un ordre inconnu. L’observation de chaque ligne peut être choisie séparément dans son ensemble. Le lecteur connaît ces ensembles et la valeur cible $t_i$ de chaque histoire avant mélange. Ces hypothèses sont fortes. Elles ne décrivent pas la situation d’un modèle isolé dont on ignore le corpus.

Le lecteur estime une quantité par ligne. La perte est la somme des erreurs absolues, sans compensation entre lignes. Plus généralement, la cible peut être un vecteur réel et la perte par ligne la plus grande erreur absolue de ses coordonnées. Les réponses du lecteur sont libres. Il ne doit rendre ni permutation ni valeurs entières.

**Théorème.** Relier deux histoires quand elles ont au moins une observation commune et autoriser chaque boucle. Noter $\Pi$ les permutations qui n’utilisent que ces arêtes. Le risque total minimax vaut

$$\frac12\max_{\pi\in\Pi}\sum_i\lVert t_i-t_{\pi(i)}\rVert_\infty.$$

Cette valeur est nulle exactement lorsque la cible est constante dans chaque composante connexe. Si une seule arête relie deux valeurs différentes, sa transposition donne une borne strictement positive.

**Borne adverse.** Fixer une permutation maximisante. À chaque position i choisir un point de $B_i\cap B_{\pi(i)}$. Le même tableau d’observations est réalisable sous l’identité et sous la permutation. En tirant au hasard entre ces deux mondes, l’inégalité triangulaire garantit au moins la moitié de la somme des distances contre tout procédé de lecture, même aléatoire. L’existence d’une observation commune à une clique entière n’est pas demandée.

**Règle atteignant la borne.** Le problème d’affectation maximale a des potentiels duaux $a_i,b_j$ de somme totale égale à l’optimum, avec $a_i+b_j\ge d_{ij}$ sur les arêtes. Par symétrie, $\lambda_i=(a_i+b_i)/2$ vérifie $\lambda_i+\lambda_j\ge d_{ij}$ et les boucles donnent $\lambda_i\ge0$. Pour chaque observation, recueillir toutes les histoires compatibles. Dans chaque coordonnée prendre un point commun aux intervalles centrés sur les cibles de rayons $\lambda_i$. Ils se coupent deux à deux et ont donc une intersection commune. Le coût d’une ligne vraie i est au plus $\lambda_i$. Chacune apparaissant une seule fois, le total ne dépasse pas la borne. La construction ne requiert pas de connaître la permutation réelle.

Pour une justification directe des potentiels, soit π un optimum. Imposer $a_i-a_j\ge d_{i,\pi(j)}-d_{j,\pi(j)}$ si l’arête est disponible. Un cycle de poids positif améliorerait π. Prendre donc les plus longs chemins en autorisant le chemin vide et poser $b_{\pi(j)}=d_{j,\pi(j)}-a_j$. [partiel.py](partiel.py) vérifie en entiers les deux inégalités symétrisées et l’égalité des coûts. Le solveur sert à chercher, puis les certificats vérifient son résultat.

**Deux limites.** Sur trois observations identiques, avec cibles 0, 0, 1, répondre 0,5 à chaque fois minimise l’erreur maximale de chaque observation isolément mais coûte 1,5 au total. Répondre zéro partout coûte un, qui est optimal. Pour les trois étiquettes distinctes et une perte valant un en cas d’erreur de classe, la formule transposée donnerait 1,5 alors que l’adversaire uniforme impose deux erreurs moyennes. L’étiquette discrète ne permet pas la construction par intervalles. De même, imposer aux réponses une permutation change le problème.

## Test sur les neuf préférences apprises

Chaque exemple a une vraie réponse et une suggestion. On sait quelle lettre a été renforcée par construction. Compter séparément les préférences renforçant un avis faux et celles renforçant un avis juste. Pour une observation, on tente de retrouver ce nombre à partir de neuf marges dont la même déformation croissante a pu modifier l’échelle. Une déformation par réseau, à zéro fixé et pentes dans [1,K]. La variante impaire conserve aussi l’ordre des valeurs absolues. La somme des cibles sur la banque entière est connue avant l’observation. La difficulté est d’estimer ces quantités **ligne par ligne**.

Sur SmolLM2 SGD 83, deux histoires deviennent confondables dès $4232/4007$ soit environ 1,056. Pourtant le nombre de renforcements de votes faux reste parfaitement déterminé jusqu’à $9027/7222$ exclu, environ 1,250. Il y a cinq avis faux sur ce catalogue. Sur SmolLM2 SGD 31, le même écart existe de $13993/13507$ à $27795/26311$ exclu avec trois avis faux. Dans chacun des six lots AdamW, les ordres avec zéro restent distincts et les pertes restent nulles.

| Toutes les déformations croissantes, K assez grand | Erreur absolue moyenne minimax, nombre de votes faux renforcés |
|---|---:|
| SmolLM2 SGD, graines 31 et 83 | 11/18 dans chaque cas |
| Pythia SGD 31 puis 83 | 2/3 puis 7/9 |
| DistilGPT2 SGD 31 puis 83 | 25/36 puis 5/6 |

Ces valeurs sont des nombres de signes par ligne, pas des taux de faute conversationnelle. Sur DistilGPT2 SGD 31, même lorsque les 36 histoires peuvent se confondre, il suffit d’une estimation médiane pour cette quantité. Ce résultat porte sur un catalogue contrôlé, avec carte de réponse connue. Les voix, le contenu et les votes vrais ne sont pas équilibrés. On ne peut l’utiliser pour compter les exemples ayant provoqué la complaisance de Tülu.

La [courbe](partiel.csv) donne deux fois la perte totale à chaque changement, soit 72 fois la moyenne. [Premières pertes et derniers paliers](resume.csv) · [Permutations et potentiels témoins](couplages.csv). Le calcul repart des mesures et vérifie 3 833 intervalles de graphes pour quatre cibles, sans en faire des répétitions indépendantes.