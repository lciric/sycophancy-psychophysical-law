# Lire les décisions faciles avant les décisions difficiles

## Un test exact de fermeture

On cherche à lire les signes d’une histoire un à un. Une fois lus les signes d’un ensemble S, on autorise pour le prochain signe j une fonction affine des mesures x, plus un polynôme de degré au plus k des signes de S. La pente devant x reste la même dans tous les cas. La décision doit être strictement correcte pour toutes les histoires, y compris les décisions intermédiaires.

La propriété de lisibilité est croissante en S. Il suffit donc de prendre simultanément tous les signes lisibles, puis de recommencer. Si la procédure se bloque, tout autre ordre du même type se bloque aussi. En effet, son premier signe appartient à la fermeture. Si tous ses signes précédents y sont, le suivant y est également. Le contrôle successif utilise les vraies étiquettes précédentes pour vérifier cette condition d’existence. À l’exécution sur une trajectoire individuelle, seules les prédictions déjà obtenues seraient requises.

**Du lecteur successif au lecteur global.** Un seuil $w_j^\top x+b_j(y_S)$ fournit un terme de score $z_j(w_j^\top x+b_j(z_S))$, de degré au plus k+1 en z. Pour un concurrent z, la première erreur crée un avantage strict en faveur de la vérité. Comme le cube est fini, choisir des multiplicateurs positifs assez grands en remontant de la dernière étape à la première rend cet avantage supérieur aux éventuels gains futurs. L’ordre minimal du lecteur global est donc au plus k+1 dès que la procédure termine.

**Réduction exacte lorsque la procédure se bloque.** Si un préfixe de signes peut être lu, il suffit de rechercher un lecteur global sur les alternatives qui gardent ces signes. Leurs valeurs restent admises dans les produits du biais. La nécessité suit de la restriction de tout score global. La suffisance suit en donnant au préfixe un poids prépondérant, comme ci-dessus. Il faut conserver l’ensemble des quatre alternatives si deux signes restent à lire. Comparer les seules oppositions ne suffirait pas.

## Ce qui se passe sur les trois cubes

Le degré des biais globaux est d, le degré autorisé des corrections successives est d−1. Les parenthèses regroupent les décisions simultanées.

| Régime | d sur marges | Ordre possible à d−1 | Lecture à pente variable par branche |
|---|---:|---|---|
| SmolLM2, SGD fort | 1 | (0 1 2 3 4 5 6) | Même premier tour |
| SmolLM2, AdamW | 2 | (1 2 4 5 6) → 3 → 0 | (1 2 4 5 6) → (0 3) |
| Pythia, SGD fort | 4 | 4 → 5 → (2 6) → 1 → 3 → 0 | 4 → (2 5 6) → (0 1 3) |

Sur les marges, le lecteur successif atteint donc la borne inférieure établie sur la paire 0 et 3. Après passage aux probabilités binaires, les cinq premiers signes de SmolLM2 sous AdamW restent lisibles. Un biais linéaire en ces signes ne suffit ni à lire 0 ni à lire 3. Les quatre alternatives finales ont pourtant un lecteur conjoint de degré deux. Sur Pythia en probabilités, aucun signe ne peut ouvrir la chaîne, alors que le lecteur conjoint est strictement exact. [Étapes](etapes.csv) · [Blocs résiduels](residu.csv) · [Résultats complets](decisions.csv)

La fusion 0 et 3 en une somme à trois valeurs permet de lire cette somme et les cinq autres signes par seuils affines sous AdamW. Les vingt autres fusions échouent à ce critère complet. Chez Pythia, aucune fusion ne suffit. Cela réfute une explication où seule la permutation de deux exemples indiscernables poserait problème pour tous les lecteurs.

## Pourquoi une lecture successive peut améliorer la prédiction

Calibrer sur 64 histoires, puis retirer toutes les identités des 64 autres. Pour le transfert, on utilise des moindres carrés avec une correction linéaire par les signes déjà prédits. Si $\widehat y(x)$ est la prédiction directe, E la matrice des résidus sur la calibration et $R=E^\top E$, la prédiction du signe j après S, avant seuillage, est

$$\widehat y_j(x)+(z_S-\widehat y_S(x))R_{SS}^{-1}R_{Sj}.$$

Pour le voir, retrancher aux colonnes des signes précédents leur projection sur les mesures et la constante. Il reste les colonnes $E_S$ orthogonales à cette base. La régression supplémentaire vaut donc $R_{SS}^{-1}R_{Sj}$. Aucun nouveau signal n’a été mesuré. Les erreurs corrélées du lecteur direct permettent de corriger les estimations ultérieures, avec un risque de propager une première faute.

Cette règle décide gloutonnement. On peut aussi minimiser directement $(z-\widehat y)^\top R^{-1}(z-\widehat y)$ parmi les 128 possibilités, sans connaître la liste exacte des 64 histoires d’épreuve. Dans les 99 partitions équilibrées de l’étude, les signes de calibration sont centrés et $Y^\top Y=64I$. Écrire X pour les mesures centrées. La forme quadratique du vecteur concaténé $(x,z)$ dans l’inverse du Gram de $[X,Y]$ se décompose de deux façons par complément de Schur. On obtient d’une part la distance résiduelle en z plus $x^\top(X^\top X)^{-1}x$. On obtient d’autre part la distance aux marges prédites à partir de z, blanchie par les résidus de la régression inverse, plus $z^\top(Y^\top Y)^{-1}z$. Les deux termes ajoutés sont constants quand z varie dans le cube. Les deux minimisations donnent donc la même prédiction. Cette équivalence requiert les rangs utiles et la constance du second terme. Elle ne s’étend pas automatiquement aux coupures aléatoires.

Les contrôles numériques de [equilibre.py](equilibre.py) comparent la formule de correction à la régression réajustée et les deux directions de la minimisation conjointe. La suite gloutonne et la décision conjointe diffèrent effectivement. Sur les 98 coupures supplémentaires, sous AdamW, elles diffèrent sur 885 des 12 544 décisions répétées. Sur Pythia elles diffèrent sur 2 951. Ces effectifs réemploient les 128 mêmes réseaux.

## Une lecture parfaite sur le cube peut échouer complètement en transfert

La version à un seuil par branche ajusté par moindres carrés retrouve zéro histoire complète sur les deux premières partitions, dans les trois régimes. Sur la parité, une branche après six signes n’a qu’une seule ligne connue. La ligne à prédire possède le septième signe opposé. Sur une partition aléatoire, la branche peut aussi être vide. Cet ajustement à sept étapes est un témoin de saturation du jeu de calibration. Il ne teste pas toutes les profondeurs ou toutes les stratégies de partage des paramètres.

Pour un ordre fixé, une histoire entière est retrouvée si et seulement si chaque décision serait correcte avec les vrais signes du préfixe. Cette équivalence permet de noter les 5 040 ordres avec des intersections de masques après ajustement. Les lecteurs effectivement utilisés pour prédire n’ont accès qu’à leurs propres décisions. La comparaison de l’ordre appris à ces masques est vérifiée dans [transfert.py](transfert.py).
